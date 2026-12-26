"""Partial image/sound mismatches with simulated, metered requests."""
import argparse
from hashlib import sha256
import io
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import numpy as np

from partial11bm import variant
from voices11bm import material, split, train
from vibeweights import crossmodal11bm as cm
from vibeweights.inquiry11bn import learn
from vibeweights.pairguard11bm import guarded
from vibeweights.pocket11bm import Pocket
from vibeweights.sensor11bm import unpack


def observations(target, bank, seed):
    audio, labels = target
    order, pairing = map(np.random.default_rng, np.random.SeedSequence([11, seed, 1]).spawn(2))
    index = order.permutation(300)
    y = labels[index]
    images = np.empty((300, 196), dtype=np.uint8)
    for k in range(10):
        images[y == k] = pairing.choice(bank[k], 30, replace=False)
    if len({r.tobytes() for r in images}) != 300:
        raise RuntimeError("repeated picture")
    return audio[index], y, images/255.


def exchange(labels, i, j, percent, rng):
    if not 0 <= i < j < 10 or percent not in (20, 40) or labels.shape != (300,):
        raise ValueError("invalid intervention")
    take = np.arange(300)
    for part in (take[:200], take[200:]):
        groups = [part[labels[part] == digit] for digit in (i, j)]
        size = min(map(len, groups))
        if not size:
            raise ValueError("missing class")
        n = max(1, (size*percent+50)//100)
        a, b = [rng.choice(g, n, replace=False) for g in groups]
        take[a], take[b] = b, a
    if (not np.array_equal(take[take], np.arange(300)) or np.any(take[:200] >= 200)
            or not np.array_equal(labels != labels[take], take != np.arange(300))):
        raise RuntimeError("unmatched swap")
    return take


def restart(records, test):
    """One clean interpreter per held-out speaker. No training code or labels as input."""
    worker = """
import io, sys
sys.path.insert(0, '.')
from crossmodal11bm import decode
import numpy as np
x = np.load(io.BytesIO(sys.stdin.buffer.read()), allow_pickle=False)
with open('models','rb') as f:
    while record := f.read(23116):
        sys.stdout.buffer.write(decode(record).scores(x).astype('<f4').tobytes())
"""
    with tempfile.TemporaryDirectory() as root:
        folder = Path(root)
        for name in ("sensor11bm.py", "crossmodal11bm.py"):
            shutil.copyfile(Path(cm.__file__).with_name(name), folder/name)
        (folder/"models").write_bytes(b"".join(records))
        buf = io.BytesIO()
        np.save(buf, test, allow_pickle=False)
        result = subprocess.run([sys.executable, "-IB", "-c", worker], cwd=folder,
                                input=buf.getvalue(), capture_output=True, timeout=60, check=True)
        return np.frombuffer(result.stdout, "<f4").reshape(len(records), len(test), 10)


def compare(pocket, audio, images, reserve, y, rng):
    model, decision = guarded(pocket, audio, images, reserve)
    yield model, [decision["quarters"], 0, 0, 0]
    model, step, _ = variant(pocket, audio, images, reserve)
    yield model, [step, 0, 0, 0]
    image_labels = pocket._sensors["digits"].scores(images).argmax(1)
    heard = pocket._sensors["speech"].scores(audio).argmax(1)
    budget = 0 if decision["flags"] else min(12, int((heard != image_labels).sum()))
    for random in (rng, None):
        calls = []

        def ask(index):
            if index in calls or len(calls) >= budget or not 0 <= index < 300:
                raise RuntimeError("invalid query")
            calls.append(index)
            return int(y[index])

        model, step, ids = learn(pocket, audio, images, reserve, ask, random=random)
        if tuple(calls) != ids or len(ids) != budget:
            raise RuntimeError("unmatched help")
        yield model, [step, len(ids), sum(i >= 200 for i in ids),
                      sum(int(image_labels[i] != y[i]) for i in ids)]


def run(x, bank, digits, ref):
    seed = ref["seed"]
    training, reserve, old, target, new = split(x, seed-1)
    init = np.random.default_rng(np.random.SeedSequence(seed).spawn(1)[0])
    source = train(*training, seed, init)
    if sha256(source).hexdigest() != ref["source_sha256"]:
        raise RuntimeError("different source")
    ear = unpack(source)
    pocket = SimpleNamespace(_sensors={"digits": digits, "speech": ear})
    audio, y, clean = observations(target, bank, seed)
    test, gold = np.vstack((new[0], old[0])), np.r_[new[1], old[1]]
    records, scores, rows = [cm.encode(ear)], [ear.scores(test)], []

    def trial(i, j, dose):
        swap, control = map(np.random.default_rng,
                            np.random.SeedSequence([11, seed, 2, i+1, j+1, dose]).spawn(2))
        take = exchange(y, i, j, dose, swap) if dose else np.arange(300)
        changed = y[take] != y
        for arm, (model, cost) in enumerate(compare(pocket, audio, clean[take], reserve, y, control)):
            rows.append([seed, dose, i, j, int(changed[:200].sum()), int(changed[200:].sum()),
                         arm, *cost])
            records.append(cm.encode(model))
            scores.append(model.scores(test))

    trial(-1, -1, 0)
    for i, j in combinations(range(10), 2):
        for dose in (20, 40):
            trial(i, j, dose)
    pred = restart(records, test)
    if records[0] != cm.encode(ear) or not np.array_equal(pred, scores):
        raise RuntimeError("restart or source drift")
    right = pred.argmax(2) == gold
    for row, hit, votes in zip(rows, right[1:], pred[1:]):
        gained, lost = hit & ~right[0], ~hit & right[0]
        for sl in (slice(200), slice(200, None)):
            for digit in (None, row[2], row[3]):
                mask = True if digit is None else gold[sl] == digit
                row.extend([int((gained[sl] & mask).sum()), int((lost[sl] & mask).sum())])
        row.extend(lost[200:].reshape(5, 100).sum(1).tolist())
        row.extend([int((~hit & (votes.max(1) >= .9)).sum()), int((votes.max(1) < .9).sum())])
    return rows, sha256(b"".join(records)).hexdigest()


def summary(rows):
    expected = {(seed, dose, i, j, arm)
                for seed in range(1, 7) for arm in range(4) for dose in (0, 20, 40)
                for i, j in (combinations(range(10), 2) if dose else [(-1, -1)])}
    a = np.asarray(rows)
    if (a.shape != (len(expected), 30)
            or set(map(tuple, a[:, [0, 1, 2, 3, 6]])) != expected):
        raise RuntimeError("missing or duplicate trial")
    totals = {}
    for dose in (0, 20, 40):
        stats = []
        for arm in range(4):
            b = a[(a[:, 1] == dose) & (a[:, 6] == arm)]
            if len(b) != (270 if dose else 6):
                raise RuntimeError("incomplete study")
            counts = b.sum(0).tolist()
            stats.append(dict(steps=int((b[:, 7] > 0).sum()), asked=counts[8],
                              check=counts[9], corrected=counts[10], new=counts[11:13],
                              old=counts[17:19], old_max=int(b[:, 18].max()),
                              hurt=int((b[:, [13, 15]] < b[:, [14, 16]]).sum()),
                              old_hurt=int((b[:, [19, 21]] < b[:, [20, 22]]).sum()),
                              confident_errors=counts[28], uncertain=counts[29]))
        totals[dose] = stats
    def clean(arm):
        won, lost = totals[0][arm]["new"]
        return won - lost
    passed = (10*clean(3) >= 9*clean(0)
              and all(t[3]["old"][1] <= t[0]["old"][1] for t in totals.values())
              and all(totals[d][3]["hurt"] < totals[d][a]["hurt"]
                      for d in (20, 40) for a in range(3)))
    return dict(passed=passed, totals=totals, arms=["guard", "suppress", "random", "inquiry"],
                columns=("seed percent i j swaps_train swaps_check arm quarters asked asked_check "
                         "corrected new+ new- newI+ newI- newJ+ newJ- old+ old- oldI+ oldI- "
                         "oldJ+ oldJ- old1- old2- old3- old4- old5- confident_errors uncertain"),
                rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--voices", type=Path, default=Path("tmp/bm/voices.json"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bn/inquiry.json"))
    args = parser.parse_args()
    ref = json.loads(args.voices.read_bytes())
    files = {f: sha256((args.data/f).read_bytes()).hexdigest() for f in ("digits.npz", "speech.npz")}
    if files != ref["files"] or [r["seed"] for r in ref["runs"]] != list(range(1, 7)):
        raise RuntimeError("unmatched reference")
    x, bank = material(args.data)
    digits = Pocket.load(args.model)._sensors["digits"]
    rows, digests = [], []
    for r in ref["runs"]:
        trials, digest = run(x, bank, digits, r)
        rows.extend(trials)
        digests.append(digest)
        print(r["seed"], digest, flush=True)
    result = summary(rows)
    result.update(files=files, model=sha256(args.model.read_bytes()).hexdigest(),
                  batch_sha256=digests, processes=len(digests), reloads=len(rows)+len(digests))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf8") as out:
        json.dump(result, out, allow_nan=False, separators=(",", ":"))
        out.write("\n")
    print(result["passed"], result["totals"])


if __name__ == "__main__":
    main()
