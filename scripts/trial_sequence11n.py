"""Prospective test of a fitted one-step model on linked decisions."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import random

from trial_transfer11n import (advance, digest, encode, evidence_error, grounding, items, materials,
                               parent, preserve, probes, require, verify_old, words)
from vibeweights.sequence11n import Sequence, event

SEEDS = range(1741, 1757)
MODES = ("carry", "cut", "binding")


def stress(seed, depth, dynamics):
    stream = random.Random(f"stress/{seed}/{depth}")
    hits, abstain = [0, 0], 0
    for _ in range(128):
        signal = value = stream.randint(2, 23)
        steps = []
        for i in range(depth):
            threshold = stream.randint(2, 23)
            sign = stream.choice((-1, 1))
            amount = stream.randint(2, 23)
            start = stream.randint(2, 23) if i == depth-1 else None
            steps.append((threshold, sign, amount, start))
            triggered = value >= threshold
            if i == 0:
                first = int(triggered)
            if start is not None:
                value = start
            if triggered:
                value += sign*amount
        goal = stream.randint(2, 23)
        for i in range(2):
            pred = dynamics.predict((signal, steps, goal), carry=i == 0) if dynamics.enabled else None
            hits[i] += pred == (int(value >= goal), first)
            abstain += int(i == 0 and pred is None)
    return dict(carry=hits[0], cut=hits[1], abstain=abstain)


def evaluate(live, seed):
    scores = {k: dict(joint=0, threshold=0, cause=0) for k in MODES}
    delegated = 0
    for text, y, z in items(seed, 4, "exam", 128):
        predictions = live.alternatives(text)
        delegated += live.dynamics.enabled and live.dynamics.predict(event(text, live.meanings)) is not None
        for k in MODES:
            scores[k]["joint"] += predictions[k] == (y, z)
    for name, panel in zip(("threshold", "cause"), probes(seed), strict=True):
        for (x, y), (a, b) in panel:
            first, second = live.alternatives(x), live.alternatives(a)
            for k in MODES:
                scores[k][name] += first[k][0] == y and second[k][0] == b
    return scores, delegated


def run(seed, cache=None):
    base, ancestor = parent(seed-100, cache)
    before = preserve(base, seed-100)
    plan = materials(seed)[0]["linked"]
    groups = [plan[i:i+25] for i in range(0, 100, 25)]
    identity = digest(["sequence11n", seed, plan])
    live = Sequence(ancestor, identity, "linked", grounding(seed))
    receipts = []
    for group in groups:
        prior = live.save()
        advance(live, group, evidence_error(group, live.meanings))
        live = Sequence.restore(ancestor, identity, "linked", *live.save())
        require(verify_old(ancestor, base, seed-100, before) == 1024, "regression")
        receipts.append(live.save()[1])
    index = next(j*10+i for j, (core, _) in enumerate(groups[-1]) for i, row in enumerate(core[:9])
                 if row[0].startswith("Ein Sensor meldet"))
    revised = Sequence.restore(ancestor, identity, "linked", *prior)
    advance(revised, groups[-1], evidence_error(groups[-1], revised.meanings), omit=index)
    fresh = Sequence(ancestor, identity, "linked", grounding(seed))
    for j, group in enumerate(groups):
        advance(fresh, group, evidence_error(group, fresh.meanings), omit=index if j == 3 else None)
    require(fresh.save() == revised.save() and fresh.dynamics.seen+1 == live.dynamics.seen,
            "stale effect after withdrawal")
    scores, delegated = evaluate(live, seed)
    extra = {str(d): stress(seed, d, live.dynamics) for d in (3, 6)}
    require(live.save()[1] == receipts[-1] and digest(base) == ancestor.pupil.base, "changed model")
    return dict(seed=seed, parent=ancestor.receipt, receipts=receipts, revision=fresh.save()[1],
                dynamics=live.dynamics.state(), scores=scores, delegated=delegated, stress=extra)


def report(rows):
    require([r["seed"] for r in rows] == list(SEEDS), "incomplete trial")
    comparisons = {}
    for mode in ("binding", "cut"):
        ds = [r["scores"]["carry"]["joint"]-r["scores"][mode]["joint"] for r in rows]
        wins = sum(d > 0 for d in ds)
        comparisons[mode] = dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9)
    return dict(protocol="pt11n-sequence-v1", rows=rows, comparisons=comparisons,
                grade_one=False, autonomous_release=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--parents", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(encode(report(list(pool.map(partial(run, cache=args.parents), SEEDS)))))
