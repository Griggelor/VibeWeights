"""PT11BT. Calibrate only on target training features, evaluate after isolation."""
import argparse
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter, process_time_ns

import numpy as np

import lineage11bq as lab
from vibeweights import routing11bt as rt

ARMS = ("frozen", "bo", *rt.MODES)
SEEDS = (27780, 47780)
STEPS = (6, 60)


def restart(records, test):
    code = """
import sys
sys.path.insert(0, ".")
from pathlib import Path
import numpy as np
from routing11bt import Router, MODES
x = np.frombuffer(sys.stdin.buffer.read(), "<f8").reshape(-1, 480)
for name in ("frozen", "bo", *MODES):
    model = Path("frozen" if name == "frozen" else "bo").read_bytes()
    detector = Path(name).read_bytes() if name in MODES else None
    scores, active = Router(model, detector).predict(x)
    sys.stdout.buffer.write(np.column_stack((scores, active)).astype("<f4").tobytes())
"""
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)
        for name in ("routing11bt", "population11bn", "sensor11bm", "expert11bn", "crossmodal11bm"):
            shutil.copyfile(Path(rt.__file__).with_name(name+".py"), folder/(name+".py"))
        for name in ARMS:
            (folder/name).write_bytes(records[name])
        run = subprocess.run([sys.executable, "-IB", "-c", code], cwd=td, capture_output=True,
                             input=test.astype("<f8").tobytes(), check=True, timeout=30)
        return np.frombuffer(run.stdout, "<f4").reshape(len(ARMS), len(test), 11)


def evaluate(records, test, gold, order):
    start = perf_counter()
    isolated = restart(records, test)
    restart_s = perf_counter() - start
    metrics = {}
    for name, result in zip(ARMS, isolated, strict=True):
        model = records["frozen" if name == "frozen" else "bo"]
        detector = records[name] if name in rt.MODES else None
        router = rt.Router(model, detector)
        start = process_time_ns()
        scores, active = router.predict(test)
        cpu = (process_time_ns() - start)/1000
        if not np.isfinite(scores).all() or not np.array_equal(np.column_stack((scores, active)), result):
            raise AssertionError("isolated inference mismatch")
        correct = result[:, :10].argmax(1) == gold
        if name == "frozen":
            before, base = correct, scores
        elif name == "bo":
            access, original = active, scores
        else:
            if np.any(active & ~access) or not np.array_equal(
                    scores, np.where(active[:, None], original, base)):
                raise AssertionError("routing not a pure veto")
        counts = lab.measure(before, correct, order)
        for part, mask in zip(lab.PARTS, (order < 300, (order >= 300) & (order < 700), order >= 700),
                              strict=True):
            counts[part]["active"] = int((active & mask).sum())
        metrics[name] = dict(counts=counts, cpu_us=cpu, bytes=len(model) + len(detector or b""),
                             sha256=sha256(model + (detector or b"")).hexdigest())
    return metrics, restart_s


def line(x, old, seed, reference, *, shrink=False, separate=False):
    rng = np.random.default_rng(seed)
    new = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    bank = rng.permutation(lab.samples(x, old, 30, 40)[0])
    reserve, anchors = bank[:250], bank[250:298]
    parent = lab.Population.decode(lab.founder(lab.samples(x, old, 0, 30), seed, rng)).base
    audio, labels = lab.samples(x, [new[2]], 0, 20)
    index = np.arange(200).reshape(10, 20).T.ravel()
    lesson = audio[index], labels[index]
    head = lab.Specialist(parent, parent, lab.boundary(audio, reserve[:200]))
    gate = lab.shifted(head, lab.reserve_threshold(audio, reserve)).gate
    training, calibration = lesson[0][:160], lesson[0][160:]
    if separate:
        # BV uses a separate calibration block after the 200 BO observations.
        calibration = x[new[2]][:, [20, 23, 26, 29]].reshape(40, 480)
    fit_time = dict(cpu_us={})
    fit = partial(rt.fit, shrink=True) if shrink else rt.fit
    params = {name: lab.timed(fit_time, name, fit, name, training, calibration, gate)
              for name in rt.MODES}
    order = rng.permutation(900)
    rows = []
    for steps in STEPS:
        plan = dict(seed=seed, old=old, steps=steps, cpu_us={})
        models = lab.train(plan, parent, x, anchors, gate, lesson)
        records = {"frozen": models["frozen"][0], "bo": models["matched"][0]}
        for name, payload in params.items():
            records[name] = rt.bind(name, records["bo"], payload)
        a, b = lab.samples(x, old, 40, 50), lab.samples(x, new, 30, 50)
        arms, seconds = evaluate(records, np.vstack((a[0], b[0]))[order], np.r_[a[1], b[1]][order], order)
        if reference is not None:
            row = reference[seed, steps]
            for name, original in (("frozen", "frozen"), ("bo", "matched")):
                if any(arms[name][k] != row["arms"][original][k] for k in ("sha256", "counts")):
                    raise AssertionError("BQ reference drift")
        rows.append(dict(seed=seed, old=old, voices=new, steps=steps, arms=arms, restart_s=seconds,
                         fit_cpu_us=fit_time["cpu_us"],
                         calibration_active=int((rt._margin(calibration, gate) > 0).sum())))
    return rows


def net(t):
    return t["third"]["gained"] - t["third"]["lost"]


def criteria(totals):
    gain = net(totals["bo"])
    passed = {name: bool(gain > 0 and 5*net(t) >= 4*gain and t["old"]["lost"] <= 15
                         and t["prior"]["lost"] <= 40) for name, t in totals.items()}
    full, bias = totals["full"], totals["bias"]
    better = passed["full"] and (not passed["bias"] or (
        full["prior"]["lost"] < bias["prior"]["lost"] and net(full) >= net(bias)))
    return dict(passed=passed, better_than_bias=better)


def summarize(rows, seeds=SEEDS):
    if sorted((r["seed"], r["steps"], tuple(r["old"])) for r in rows) != [
            (base+i, d, old) for base in seeds for i, old in enumerate(lab.SPLITS) for d in STEPS]:
        raise ValueError("incomplete partitions")
    groups = []
    for base in seeds:
        for d in STEPS:
            subset = [r for r in rows if r["steps"] == d and base <= r["seed"] < base+20]
            totals = {a: {p: {k: sum(r["arms"][a]["counts"][p][k] for r in subset)
                              for k in ("correct", "gained", "lost", "active")}
                          for p in lab.PARTS} for a in ARMS}
            groups.append(dict(base=base, steps=d, totals=totals, **criteria(totals)))
    return dict(groups=groups, passed=all(g["passed"]["full"] for g in groups),
                better_than_bias=all(g["better_than_bias"] for g in groups), rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--reference", type=Path,
                        default=Path("docs/evidence/pt11/lineage11bq/lineage.json"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bt/routing.json"))
    args = parser.parse_args()
    start = perf_counter()
    x, _ = lab.bn.material(args.data)
    source = json.loads(args.reference.read_text())
    if source["features_sha256"] != sha256(x.tobytes()).hexdigest():
        raise ValueError("wrong AY material")
    reference = {(r["seed"], r["steps"]): r for r in source["rows"]}
    report = summarize([r for base in SEEDS for i, old in enumerate(lab.SPLITS)
                        for r in line(x, old, base+i, reference if base == SEEDS[0] else None)])
    report.update(seconds=perf_counter()-start, python=sys.version.split()[0], numpy=np.__version__,
                  features_sha256=source["features_sha256"])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as out:
        json.dump(report, out, separators=(",", ":"), allow_nan=False)
        out.write("\n")
    print(report["passed"], report["better_than_bias"], report["seconds"])
