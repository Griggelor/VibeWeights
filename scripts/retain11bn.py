"""Measure protection of old sounds against an equal-cost half step."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from inquiry11bn import observations, exchange, restart, summary
from voices11bm import material, split, train
from vibeweights import crossmodal11bm as cm
from vibeweights.inquiry11bn import learn
from vibeweights.pairguard11bm import guarded
from vibeweights.pocket11bm import Pocket
from vibeweights.retain11bn import retain
from vibeweights.sensor11bm import unpack


def compare(pocket, audio, images, reserve, y):
    ear = pocket._sensors["speech"]
    guard, info = guarded(pocket, audio, images, reserve)
    yield guard, [info["quarters"], 0, 0, 0]
    calls = []

    def ask(i):
        if i in calls or len(calls) >= 12 or not 0 <= i < len(audio):
            raise RuntimeError("invalid query")
        calls.append(i)
        return int(y[i])

    full, step, ids = learn(pocket, audio, images, reserve, ask)
    eyes = pocket._sensors["digits"].scores(images).argmax(1)
    count = int((eyes != ear.scores(audio).argmax(1)).sum())
    if tuple(calls) != ids or len(ids) != (0 if info["flags"] else min(12, count)):
        raise RuntimeError("query mismatch")
    cost = [step, len(ids), sum(i >= 200 for i in ids), sum(int(eyes[i] != y[i]) for i in ids)]
    yield full, cost
    yield cm.damped(ear, full) if step else ear, cost
    yield retain(ear, full, reserve), cost


def divergence(p, q):
    p, q = (np.maximum(v.astype(float), 1e-30) for v in (p, q))
    p /= p.sum(1, keepdims=True)
    q /= q.sum(1, keepdims=True)
    return float((p * np.log(p/q)).sum(1).mean())


def run(x, bank, digits, ref):
    seed = ref["seed"]
    training, reserve, old, target, new = split(x, seed-1)
    init = np.random.default_rng(np.random.SeedSequence(seed).spawn(1)[0])
    source = train(*training, seed, init)
    if sha256(source).hexdigest() != ref["source_sha256"]:
        raise RuntimeError("different source")
    ear = unpack(source)
    pocket = SimpleNamespace(_sensors={"digits": digits, "speech": ear})
    audio, y, clean = observations(target, bank, seed+100)
    test, gold = np.vstack((new[0], old[0])), np.r_[new[1], old[1]]
    records, scores, rows = [cm.encode(ear)], [ear.scores(test)], []
    original = ear.scores(reserve)
    kl = []

    def trial(i, j, dose):
        swap = np.random.default_rng(np.random.SeedSequence([11, seed+100, 2, i+1, j+1, dose]).spawn(1)[0])
        take = exchange(y, i, j, dose, swap) if dose else np.arange(300)
        changed = y[take] != y
        for arm, (model, cost) in enumerate(compare(pocket, audio, clean[take], reserve, y)):
            rows.append([seed, dose, i, j, int(changed[:200].sum()), int(changed[200:].sum()),
                         arm, *cost])
            records.append(cm.encode(model))
            scores.append(model.scores(test))
            kl.append(divergence(original, model.scores(reserve)))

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
    return rows, kl, sha256(b"".join(records)).hexdigest()


def decision(totals):
    def net(dose, arm):
        won, lost = totals[dose][arm]["new"]
        return won - lost

    def protected(arm):
        return (10*net(0, arm) >= 9*net(0, 1)
                and all(group[arm]["old"][1] <= group[0]["old"][1] for group in totals.values())
                and all(net(d, arm) > 0 and totals[d][arm]["old"][1] < totals[d][1]["old"][1]
                        for d in (20, 40)))

    prefer = (protected(3) and net(0, 3) > net(0, 2)
              and all(group[3]["old"][1] <= group[2]["old"][1] for group in totals.values()))
    return dict(half=protected(2), projection=protected(3), prefer_projection=prefer)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--model", type=Path, default=Path("tmp/bm/pocket/model.vwp"))
    parser.add_argument("--voices", type=Path, default=Path("tmp/bm/voices.json"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bn/retain.json"))
    args = parser.parse_args()
    ref = json.loads(args.voices.read_bytes())
    files = {f: sha256((args.data/f).read_bytes()).hexdigest() for f in ("digits.npz", "speech.npz")}
    if files != ref["files"] or [r["seed"] for r in ref["runs"]] != list(range(1, 7)):
        raise RuntimeError("unmatched reference")
    x, bank = material(args.data)
    digits = Pocket.load(args.model)._sensors["digits"]
    rows, kl, digests = [], [], []
    for r in ref["runs"]:
        trials, drift, digest = run(x, bank, digits, r)
        rows.extend(trials)
        kl.extend(drift)
        digests.append(digest)
        print(r["seed"], digest, flush=True)
    result = summary(rows)
    totals = result["totals"]
    for dose, group in totals.items():
        for arm, item in enumerate(group):
            item["reserve_kl"] = float(np.mean([k for k, row in zip(kl, rows)
                                                if row[1] == dose and row[6] == arm]))
    outcome = decision(totals)
    result.update(files=files, model=sha256(args.model.read_bytes()).hexdigest(),
                  batch_sha256=digests, processes=len(digests), reloads=len(rows)+len(digests),
                  reserve_kl=kl, arms=["guard", "inquiry", "half", "projection"],
                  columns=result["columns"].replace("quarters", "source_quarters"),
                  passed=outcome["projection"], decision=outcome)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf8") as out:
        json.dump(result, out, allow_nan=False, separators=(",", ":"))
        out.write("\n")
    print(outcome, totals)


if __name__ == "__main__":
    main()
