"""PT11BQ. Run from repository root with PYTHONPATH=src:scripts."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import process_time_ns, perf_counter

import numpy as np

from siblings11bo import PARTS, bn, founder, measure, reserve_threshold, samples, shifted
from vibeweights.capsule11bo import export_head, import_head
from vibeweights.crossmodal11bm import instructed
from vibeweights.expert11bn import Specialist, boundary
from vibeweights.lineage11bq import align, reorder
from vibeweights.population11bn import Population

ARMS = ("frozen", "local30", "local200", "matched", "ridge", "swapped")
DISTANCES = (0, 6, 60)
SPLITS = tuple(combinations(range(6), 3))


def timed(row, name, func, *args):
    start = process_time_ns()
    result = func(*args)
    row["cpu_us"][name] = (process_time_ns() - start) / 1000
    return result


def drift(parent, training, steps, seed):
    if not steps:
        return parent, 0.
    model = bn.Learner(480, 10, seed, 80)
    model.w = [p.astype(float) for p in parent.weights]
    x, y = training
    rng = np.random.default_rng(seed)
    for _ in range(steps):
        index = rng.choice(len(x), 64, replace=False)
        model.learn(x[index], y[index])
    result = bn.unpack(bn.assimilate(model.w))
    a = parent.weights[0]
    distance = float(np.linalg.norm(result.weights[0] - a) / np.linalg.norm(a))
    if not distance > 0:
        raise AssertionError("no inner drift")
    return result, distance


def adapt_record(base, record, anchors, method):
    source = Population.decode(record)
    key, = source.keys
    return align(base, source._heads[key], anchors, method)


def train(row, parent, x, anchors, gate, lesson):
    steps, seed, old = row["steps"], row["seed"], row["old"]
    left, dl = timed(row, "drift_receiver", drift, parent, samples(x, old, 0, 15), steps, seed+100)
    right, dr = timed(row, "drift_sender", drift, parent, samples(x, old, 15, 30), steps, seed+200)
    row.update(relative_receiver=dl, relative_sender=dr,
               relative_between=float(np.linalg.norm(left.weights[0] - right.weights[0])
                                      / np.linalg.norm(parent.weights[0])))
    if steps and row["relative_between"] <= 0:
        raise AssertionError("branches did not diverge")
    rng = np.random.default_rng(seed+300)
    p, signs = rng.permutation(80), rng.choice([-1, 1], 80)
    sender = Population(reorder(right, p, signs))
    np.testing.assert_allclose(right.scores(anchors), sender.base.scores(anchors), atol=2e-6)
    receiver = Population(left)
    root = receiver.encode()
    audio, labels = lesson
    expert, _ = timed(row, "sender", instructed, sender.base, audio, labels)
    key = sender.add(Specialist(sender.base, expert, gate))
    try:
        import_head(receiver, export_head(sender, key))
    except ValueError as exc:
        if str(exc) != "different base":
            raise
    else:
        raise AssertionError("foreign capsule accepted")
    wire = sender.encode()
    row.update(direct_rejected=True, wire_bytes=len(wire), sender_sha256=sha256(wire).hexdigest())
    models = {"frozen": (root, None)}
    for arm in ARMS[1:]:
        trial = Population.decode(root)
        if arm.startswith("local"):
            n = int(arm[5:])
            model, _ = timed(row, arm, instructed, trial.base, audio[:n], labels[:n])
            head = Specialist(trial.base, model, gate)
        else:
            head, mapping = timed(row, arm, adapt_record, trial.base, wire, anchors, arm)
            if arm == "matched":
                row["recovered"] = int((mapping[p, np.arange(80)] == signs).sum())
        trial_key = trial.add(head)
        models[arm] = trial.encode(), trial_key
        trial.forget(trial_key)
        if trial.encode() != root:
            raise AssertionError("base modified")
    if receiver.encode() != root:
        raise AssertionError("receiver mutated")
    return models


def evaluate(row, models, test, gold, order):
    row["arms"] = {}
    for arm in ARMS:
        blob, key = models[arm]
        scores, owners = timed(row, "predict_"+arm, Population.decode(blob).predict, test)
        start = perf_counter()
        restarted = bn.restart(blob, test)
        seconds = perf_counter() - start
        if not np.array_equal(restarted, scores):
            raise AssertionError("isolated inference drift")
        correct = restarted.argmax(1) == gold
        if arm == "frozen":
            before = correct
        activated = np.array([owner is not None and owner == key for owner in owners])
        counts = measure(before, correct, order)
        for part, mask in zip(PARTS, (order < 300, (order >= 300) & (order < 700), order >= 700),
                              strict=True):
            counts[part]["active"] = int((activated & mask).sum())
        row["arms"][arm] = dict(counts=counts, bytes=len(blob), restart_s=seconds,
                                sha256=sha256(blob).hexdigest())


def line(x, old, seed):
    rng = np.random.default_rng(seed)
    new = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    bank = rng.permutation(samples(x, old, 30, 40)[0])
    reserve, anchors = bank[:250], bank[250:298]
    parent = Population.decode(founder(samples(x, old, 0, 30), seed, rng)).base
    audio, labels = samples(x, [new[2]], 0, 20)
    # Interleave digits so the first 30 labels span three recordings per class.
    index = np.arange(200).reshape(10, 20).T.ravel()
    lesson = audio[index], labels[index]
    start = process_time_ns()
    head = Specialist(parent, parent, boundary(audio, reserve[:200]))
    gate = shifted(head, reserve_threshold(audio, reserve)).gate
    gate_us = (process_time_ns()-start)/1000
    rows = []
    order = rng.permutation(900)
    for steps in DISTANCES:
        row = dict(seed=seed, old=old, voices=new, steps=steps, cpu_us=dict(shared_gate=gate_us),
                   parent_sha256=sha256(Population(parent).encode()).hexdigest(),
                   anchor_bytes=anchors.nbytes, reserve_bytes=reserve.nbytes)
        models = train(row, parent, x, anchors, gate, lesson)
        a, b = samples(x, old, 40, 50), samples(x, new, 30, 50)
        evaluate(row, models, np.vstack((a[0], b[0]))[order], np.r_[a[1], b[1]][order], order)
        rows.append(row)
    return rows


def summarize(rows):
    if sorted((r["steps"], tuple(r["old"])) for r in rows) != [
            (d, old) for d in DISTANCES for old in SPLITS]:
        raise ValueError("incomplete partitions")
    result = {}
    for d in DISTANCES:
        subset = [r for r in rows if r["steps"] == d]
        totals = {arm: {part: {field: sum(r["arms"][arm]["counts"][part][field] for r in subset)
                              for field in ("correct", "gained", "lost", "active")}
                        for part in PARTS} for arm in ARMS}
        cpu = {k: float(np.median([r["cpu_us"][k] for r in subset])) for k in subset[0]["cpu_us"]}
        candidate = totals["matched"]
        sides = sum(candidate[p]["lost"] for p in PARTS[:2])
        criteria = dict(target=all(candidate["third"]["correct"] > totals[a]["third"]["correct"]
                                   for a in ARMS if a != "matched"),
                        sides=candidate["old"]["lost"] <= 15 and candidate["prior"]["lost"] <= 40
                        and sides <= sum(totals["local200"][p]["lost"] for p in PARTS[:2]),
                        cpu=cpu["matched"] < cpu["local200"])
        result[str(d)] = dict(totals=totals, median_cpu_us=cpu, criteria=criteria,
                              recovered=sum(r["recovered"] for r in subset))
    return dict(passed=all(all(result[str(d)]["criteria"].values()) for d in DISTANCES if d),
                distances=result, rows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bq/lineage.json"))
    args = parser.parse_args()
    start = perf_counter()
    x, _ = bn.material(args.data)
    rows = [r for i, old in enumerate(SPLITS) for r in line(x, old, 27780+i)]
    report = summarize(rows)
    report.update(seconds=perf_counter()-start, python=sys.version.split()[0], numpy=np.__version__,
                  features_sha256=sha256(x.tobytes()).hexdigest())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as out:
        json.dump(report, out, separators=(",", ":"), allow_nan=False)
        out.write("\n")
    print(report["passed"], report["seconds"])
