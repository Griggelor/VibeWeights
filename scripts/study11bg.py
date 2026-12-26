"""Reproduce the fixed BG1 start, evolve on development, then open a separate exam."""
import hashlib
import json
import time

import numpy as np

import study11be as be
from vibeweights.evolution11bg import (
    N_BANK, N_CANDIDATES, N_TOTAL, SEARCH, candidates, select, teach,
)
from vibeweights.learning11be import SIGNALS, STEPS, fit, predict

TRAIN = ("linear", "product", "quadratic")
EXAM = ("majority", "radius", "deviation")
LINES = 4
SIMPLE = ("wake", "cycle", "error")
NAMES = ("bg1", *SIMPLE, *(f"{name}_{g}" for g in range(1, 4) for name in SEARCH))
WIDTH = 10


def ancestor():
    # Deliberately reconstruct the rule using only the original development courses.
    bb = be.sensors()
    rows = [r for i, d in enumerate(be.DISTANCE.values())
            for r in be.cohort(bb, be.DEV, 61000 + 100*i, d, None)]
    x, y = map(np.stack, zip(*rows))
    return np.r_[fit(x.reshape(-1, x.shape[-1]), y.ravel()), np.zeros(N_BANK)]


def criterion(family, u, v):
    if family == "linear":
        return u + .45*v > 0
    if family == "product":
        return u*v > .04
    if family == "quadratic":
        return u**2 - .6*v**2 > .08
    if family == "majority":
        return ((u > .15).astype(int) + (v > -.25) + (u - .5*v > -.1)) >= 2
    if family == "radius":
        return (u-.24)**2 + (v+.18)**2 < .56
    if family == "deviation":
        return np.abs(u+.15) < np.abs(v-.22)
    raise ValueError("family")


def encoding(a, b, symbol):
    tags = np.zeros((len(a), 4))
    tags[:, symbol] = .65
    return np.column_stack((np.full_like(a, .45), a, b, a*b, .6*(a*a-b*b),
                            .6*(a*a+b*b-2/3), tags))


def block(rng, family, symbol):
    a, b = rng.uniform(-1, 1, (2, 80))
    theta = rng.uniform(-np.pi, np.pi)
    c, s = np.cos(theta), np.sin(theta)
    flip = bool(rng.integers(2))
    labels = (criterion(family, c*a-s*b, s*a+c*b) ^ flip).astype(float)
    inputs = encoding(a, b, symbol)
    # Private probes are unlabelled reflections of the current sensor coordinates.
    questions = np.stack((encoding(-a[:16], b[:16], symbol),
                          encoding(a[:16], -b[:16], symbol)), axis=1)
    return (inputs[:16], labels[:16], questions), (inputs[16:], labels[16:])


def evolve(root, seed):
    rng = np.random.default_rng(seed)
    parents = np.tile(root, (len(SEARCH), 1))
    generations, winners, internal = [], [], []
    for family in TRAIN:
        draws = rng.normal(size=(N_CANDIDATES-1, N_TOTAL))
        pool = candidates(parents, root, draws)
        rules = pool.reshape(-1, N_TOTAL)
        score = np.zeros(len(rules))
        for _ in range(4):
            w = np.tile(rng.normal(0, .1, WIDTH), (len(rules), 1))
            training, (probe, target) = block(rng, family, rng.integers(4))
            snapshots, _, _ = teach(w, rules, *training)
            score += np.mean((predict(snapshots[-1], probe) - target)**2, axis=1) / 4
        losses = score.reshape(pool.shape[:2])
        parents, best = select(pool, losses)
        generations.append(parents)
        winners.append(best)
        internal.append(losses.min(axis=1))
    rules = np.concatenate((np.tile(root, (1+len(SIMPLE), 1)), *generations))
    rules.setflags(write=False)
    return rules, np.stack(winners), np.stack(internal)


def evaluate(rules, seed, first):
    """Only invoked after the full search has been frozen. No mutation or selection."""
    if rules.flags.writeable or rules.shape != (len(NAMES), N_TOTAL):
        raise ValueError("unfrozen or incomplete strategies")
    rng = np.random.default_rng(seed)
    symbols = rng.permutation(4)
    initial = rng.normal(0, .1, (1, WIDTH))
    warmup, _ = block(rng, TRAIN[0], symbols[0])
    trained = teach(initial, rules[:1], *warmup)[0][-1]
    n = len(rules)
    weights = np.repeat(np.vstack((initial, trained)), n, axis=0)
    forced = np.full(n, -1)
    forced[1:1+len(SIMPLE)] = [SIGNALS.index(name) for name in SIMPLE]
    forced = np.tile(forced, 2)
    both = np.tile(rules, (2, 1))
    old = []
    for i in range(3):
        data, (probe, target) = block(rng, EXAM[(first+i) % 3], symbols[1+i])
        snapshots, picks, counts = teach(weights, both, *data, forced)
        weights = snapshots[-1]
        if i == 0:
            anchor, desired = probe, target
            predictions = predict(snapshots, anchor)
            brier = ((predictions - desired)**2).mean(axis=2)
            hit = ((predictions >= .5) == desired).mean(axis=2)
            before = (predictions[-1] >= .5) == desired
            supply = counts.sum(axis=0)
            changes = (picks != picks[:, [0, n]].repeat(n, axis=1)).sum(axis=0)
        else:
            old.append(((predict(weights, anchor)-desired)**2).mean(axis=1))
    after = (predict(weights, anchor) >= .5) == desired
    reached = hit >= .75
    cost = np.where(reached.any(axis=0), np.array(STEPS)[reached.argmax(axis=0)], np.nan)
    return dict(brier=brier.T, hit=hit.T, after_switches=np.stack(old, axis=1),
                retained_hit=after.mean(axis=1),
                lost=(before & ~after).sum(axis=1), repaired=(~before & after).sum(axis=1),
                available=supply, changed=changes, cost=cost)


def summarize(rows):
    # Axes are independent search line, ordered field sequence, start state, rule, [step].
    data = {}
    for key in rows[0]:
        arr = np.stack([r[key] for r in rows])
        data[key] = arr.reshape(LINES, -1, 2, len(NAMES), *arr.shape[2:])
    output = {}
    final = data["brier"][..., -1]
    mean = final.mean(axis=(0, 1))
    for j, state in enumerate(("fresh", "continued")):
        row = {}
        for key, values in data.items():
            if key != "cost":
                row[key] = values[:, :, j].mean(axis=(0, 1)).round(6).tolist()
        cost = data["cost"][:, :, j]
        counts = np.isfinite(cost).sum(axis=(0, 1))
        row["attained"] = counts.tolist()
        row["steps_if_attained"] = [
            round(float(np.nansum(cost[:, :, i]) / count), 3) if count else None
            for i, count in enumerate(counts)]
        row["gain"] = (data["brier"][:, :, j, :, 0] - final[:, :, j]).mean(axis=(0, 1)).round(6).tolist()
        row["sd16"] = final[:, :, j].std(axis=(0, 1), ddof=1).round(6).tolist()
        controls = [NAMES.index(k) for k in ("bg1", *SIMPLE, "bank_3", "selection_3", "restart_3")]
        best = min(controls, key=lambda k: mean[j, k])
        joint = NAMES.index("joint_3")
        row["best_control"] = NAMES[best]
        row["delta"] = round(float(mean[j, best]-mean[j, joint]), 6)
        gap = np.stack([final[:, :, j, NAMES.index(f"restart_{g}")] -
                        final[:, :, j, NAMES.index(f"joint_{g}")] for g in range(1, 4)], axis=2)
        trend = gap.mean(axis=1)
        row["advantage_per_line"] = trend.round(6).tolist()
        row["rising"] = int((np.diff(trend, axis=1) > 0).all(axis=1).sum())
        output[state] = row
    return output


def run():
    start = time.process_time()
    root = ancestor()
    root.setflags(write=False)
    prepared = time.process_time()
    lines = [evolve(root, 81000+i) for i in range(LINES)]
    frozen = time.process_time()
    revisions = [hashlib.sha256(rules.round(10).astype("<f8").tobytes()).hexdigest() for rules, _, _ in lines]
    rows = [evaluate(rules, 91000 + 100*i + 4*first + j, first)
            for i, (rules, _, _) in enumerate(lines) for first in range(3) for j in range(4)]
    results = summarize(rows)
    end = time.process_time()
    joint = NAMES.index("joint_3")
    success = (end-start <= 90 and results["fresh"]["rising"] >= 3 and
               all(row["delta"] >= .005 and row["lost"][joint] <= row["lost"][0]
                   for row in results.values()))
    return dict(names=NAMES, search=SEARCH, steps=STEPS, lines=LINES, courses=len(rows),
                candidates_per_search=LINES*3*N_CANDIDATES, dev_courses_per_candidate=4,
                rounded_revision_sha256=revisions, winners=[w.tolist() for _, w, _ in lines],
                internal=np.mean([v for _, _, v in lines], axis=0).round(6).tolist(),
                results=results, meets=success, adopted=False,
                cpu_s=dict(ancestor=round(prepared-start, 3), search=round(frozen-prepared, 3),
                           exam=round(end-frozen, 3)), within_budget=end-start <= 90)


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, indent=2))
