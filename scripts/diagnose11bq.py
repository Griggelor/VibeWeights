"""Exploratory oracle checks after PT11BQ. True speaker identity is exam metadata."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import lineage11bq as lab
from vibeweights.expert11bn import Specialist, boundary
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor


def known_map(seed, base, sender):
    rng = np.random.default_rng(seed+300)
    p, signs = rng.permutation(80), rng.choice([-1, 1], 80)
    key, = sender.keys
    head = sender._heads[key]
    w, b = base.weights[2:]
    u, v = sender.base.weights[2:]
    trained, bias = head.expert.weights[2:]
    delta = np.empty_like(w)
    delta[p] = (trained - u) * signs[:, None]
    return Specialist(base, Sensor((*base.weights[:2], w+delta, b+(bias-v))), head.gate)


def rebuild(x, row):
    seed, old, steps = row["seed"], row["old"], row["steps"]
    rng = np.random.default_rng(seed)
    new = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    bank = rng.permutation(lab.samples(x, old, 30, 40)[0])
    reserve, anchors = bank[:250], bank[250:298]
    parent = Population.decode(lab.founder(lab.samples(x, old, 0, 30), seed, rng)).base
    audio, labels = lab.samples(x, [new[2]], 0, 20)
    index = np.arange(200).reshape(10, 20).T.ravel()
    gate = lab.shifted(Specialist(parent, parent, boundary(audio, reserve[:200])),
                       lab.reserve_threshold(audio, reserve)).gate
    left, _ = lab.drift(parent, lab.samples(x, old, 0, 15), steps, seed+100)
    right, _ = lab.drift(parent, lab.samples(x, old, 15, 30), steps, seed+200)
    perm = np.random.default_rng(seed+300)
    sender = Population(lab.reorder(right, perm.permutation(80), perm.choice([-1, 1], 80)))
    expert, _ = lab.instructed(sender.base, audio[index], labels[index])
    sender.add(Specialist(sender.base, expert, gate))
    if sha256(sender.encode()).hexdigest() != row["sender_sha256"] or row["voices"] != new:
        raise AssertionError("different source")
    matched, _ = lab.adapt_record(left, sender.encode(), anchors, "matched")
    local, _ = lab.instructed(left, audio[index], labels[index])
    return (left, dict(matched=matched, known=known_map(seed, left, sender),
                       local200=Specialist(left, local, gate)), rng.permutation(900))


def probe(x, row):
    base, heads, order = rebuild(x, row)
    a, b = lab.samples(x, row["old"], 40, 50), lab.samples(x, row["voices"], 30, 50)
    test, gold = np.vstack((a[0], b[0]))[order], np.r_[a[1], b[1]][order]
    target = order >= 700
    results = {}
    for arm, head in [("frozen", None), *heads.items()]:
        pop = Population(base)
        if head is not None:
            pop.add(head)
        if arm != "known" and sha256(pop.encode()).hexdigest() != row["arms"][arm]["sha256"]:
            raise AssertionError("different receiver")
        if head is None:
            before = lab.bn.restart(pop.encode(), test)
            np.testing.assert_array_equal(before, pop.predict(test)[0])
            baseline = before.argmax(1) == gold
            continue
        # Always evaluate the head in a clean process, then mask only at scoring.
        gate = np.zeros(481, dtype=np.float32)
        gate[-1] = 1
        forced = Population(base)
        forced.add(Specialist(base, head.expert, gate))
        scores = lab.bn.restart(forced.encode(), test)
        np.testing.assert_array_equal(scores, forced.predict(test)[0])
        active = head.choose(test)
        correct = scores.argmax(1) == gold
        conditions = {"native": active, "shield": active & target, "oracle": target}
        results[arm] = {k: lab.measure(baseline, np.where(mask, correct, baseline), order)
                        for k, mask in conditions.items()}
        np.testing.assert_array_equal(pop.predict(test)[0].argmax(1),
                                      np.where(active, scores.argmax(1), before.argmax(1)))
        if arm != "known":
            for part, fields in results[arm]["native"].items():
                if any(row["arms"][arm]["counts"][part][k] != v for k, v in fields.items()):
                    raise AssertionError("different primary scores")
    return dict(seed=row["seed"], steps=row["steps"], results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--source", type=Path, default=Path("tmp/bq/lineage.json"))
    parser.add_argument("--out", type=Path, default=Path("tmp/bq/diagnosis.json"))
    args = parser.parse_args()
    x, _ = lab.bn.material(args.data)
    report = json.loads(args.source.read_text())
    if (sha256(x.tobytes()).hexdigest() != report["features_sha256"]
            or lab.summarize(report["rows"])["distances"] != report["distances"]):
        raise AssertionError("inconsistent primary data")
    rows = [probe(x, r) for r in report["rows"] if r["steps"]]
    with args.out.open("x") as out:
        json.dump(dict(exploratory=True, rows=rows), out, separators=(",", ":"), allow_nan=False)
        out.write("\n")
    print(len(rows))
