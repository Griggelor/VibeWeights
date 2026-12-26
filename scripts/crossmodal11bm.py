"""Offline case study. Targets for pairing and evaluation stay outside adapt()."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
from vibeweights import crossmodal11bm as cm
from vibeweights.pocket11bm import Pocket


def material(data):
    with np.load(data/"speech.npz", allow_pickle=False) as d:
        s, x, y = d["s"], d["x"], d["y"]
        index = np.array([int(k.rsplit("_", 1)[-1]) for k in d["keys"]])
        if (len(set(d["keys"])) != len(x) or np.sum(s == 1) != 250 or
                sorted(zip(y[s == 2], index[s == 2])) != [(j, k) for j in range(10) for k in range(50)]):
            raise ValueError("unexpected speech split")
    train = (s == 2) & (index < 30)
    test = np.r_[np.flatnonzero((s == 2) & (index >= 30)), np.flatnonzero(s == 1)]
    if {r.tobytes() for r in x[train]} & {r.tobytes() for r in x[test]}:
        raise ValueError("duplicate observation")
    with np.load(data/"digits.npz", allow_pickle=False) as d:
        bank = [d["trainx"][d["trainy"] == j] for j in range(10)]
    return x[train], y[train], x[test], y[test], bank


def pairs(x, y, bank, seed):
    rng = np.random.default_rng(seed)
    images = np.empty((len(x), 196))
    rotated = np.empty_like(images)
    for digit in range(10):
        chosen = rng.choice(bank[digit], size=int(np.sum(y == digit)), replace=False)
        pixels = chosen.reshape(len(chosen), -1)/255.
        images[y == digit] = pixels
        rotated[y == (digit+9) % 10] = pixels
    order = rng.permutation(len(x))
    return x[order], y[order], images[order], images[rng.permutation(len(x))], rotated[order]


def restart(blob, x):
    worker = """
import io, sys
sys.path.insert(0, '.')
from crossmodal11bm import decode
import numpy as np
with open('ear.vwc','rb') as f:
    model = decode(f.read())
inputs = np.load(io.BytesIO(sys.stdin.buffer.read()), allow_pickle=False)
sys.stdout.buffer.write(model.scores(inputs).astype('<f4').tobytes())
"""
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        for name in ("sensor11bm.py", "crossmodal11bm.py"):
            shutil.copyfile(Path(cm.__file__).with_name(name), folder/name)
        (folder/"ear.vwc").write_bytes(blob)
        buf = io.BytesIO()
        np.save(buf, x, allow_pickle=False)
        result = subprocess.run([sys.executable, "-IB", "-c", worker], cwd=work,
                                input=buf.getvalue(), capture_output=True, timeout=30, check=True)
        return np.frombuffer(result.stdout, "<f4").reshape(len(x), 10)


def score(p, labels, before):
    correct = p.argmax(1) == labels
    confident = p.max(1) >= .9
    return dict(correct=int(correct.sum()), gained=int((correct & ~before).sum()),
                lost=int((~correct & before).sum()), confident=int(confident.sum()),
                confident_errors=int((confident & ~correct).sum()))


def evaluate(model, info, ear, test, gold):
    blob = cm.encode(model)
    p = restart(blob, test)
    if not np.array_equal(model.scores(test), p):
        raise RuntimeError("restart drift")
    before = ear.scores(test).argmax(1) == gold
    return dict(**info, restart=len(p), bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest(),
                delta_l2=float(np.sqrt(sum(np.sum((w-v)**2) for w,v in zip(model.weights, ear.weights)))),
                new=score(p[:200], gold[:200], before[:200]), old=score(p[200:], gold[200:], before[200:]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bm/crossmodal.json"))
    args = parser.parse_args()
    start = time.perf_counter()
    pocket = Pocket.load(args.model)
    ear = pocket._sensors["speech"]
    original = cm.encode(ear)
    x, y, test, gold, bank = material(args.data)
    rows = []
    baseline = evaluate(ear, {}, ear, test, gold)
    for seed in range(1101, 1109):
        audio, labels, images, shuffled, rotated = pairs(x, y, bank, seed)
        row = dict(seed=seed)
        for key, update in [
            ("paired", lambda: cm.adapt(pocket, audio, images)),
            ("audio", lambda: cm.audio_only(ear, audio)),
            ("shuffle", lambda: cm.adapt(pocket, audio, shuffled, guard=False)),
            ("shift", lambda: cm.adapt(pocket, audio, rotated, guard=False)),
            ("safe_shuffle", lambda: cm.adapt(pocket, audio, shuffled)),
            ("safe_shift", lambda: cm.adapt(pocket, audio, rotated)),
            ("direct", lambda: cm.instructed(ear, audio, labels)),
        ]:
            begin = time.perf_counter()
            model, info = update()
            info["update_ms"] = 1000*(time.perf_counter()-begin)
            row[key] = evaluate(model, info, ear, test, gold)
            if key == "paired":
                # Post-hoc diagnostic. Never consulted by the primary test.
                half = cm.damped(ear, model)
                row["half"] = evaluate(half, {"exploratory": True}, ear, test, gold)
        if cm.encode(ear) != original:
            raise RuntimeError("baseline changed")
        matched = row["paired"]["new"]["correct"]
        row["signal"] = (matched >= baseline["new"]["correct"] + 4
                         and matched > max(row[k]["new"]["correct"] for k in ("audio", "shuffle"))
                         and row["paired"]["old"]["lost"] <= 2)
        rows.append(row)
    rollback = evaluate(cm.decode(original), {}, ear, test, gold)
    if rollback != baseline:
        raise RuntimeError("rollback drift")
    blocked = all(r[k]["blocked"] and r[k]["sha256"] == baseline["sha256"]
                  for r in rows for k in ("safe_shift", "safe_shuffle"))
    wins = sum(r["signal"] for r in rows)
    report = dict(passed=wins >= 6 and blocked, wins=wins, rejected_all=blocked,
                  train=300, test=200, retention=250, baseline=baseline, rollback=rollback,
                  runs=rows, seconds=time.perf_counter()-start)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    print({k:v for k,v in report.items() if k not in ("runs", "rollback")})


if __name__ == "__main__":
    main()
