"""Numerical BE1/BG1 trial. Run with PYTHONPATH=src:scripts and one BLAS thread."""
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from quantum11ba import simulator
from vibeweights.child11ba import Child
from vibeweights.compiler11bb import point, verify_child
from vibeweights.learning11be import ARMS, SIGNALS, STEPS, course, fit, predict

ROOT = Path(__file__).resolve().parents[1] / "docs/evidence/pt11"
DEV = ((38, 39), (44, 45))
TEST = ((40, 41), (46, 47), (48, 49))
DISTANCE = {"near": .03, "far": .64}
# Center and scale near the middle of the typical sensor range.
SCALES = ((.5, .5), (.5, .5), (.5, .5), (.5, .5), (0., 1.), (.5, .5),
          (.875, .375), (0., 2.83), (.15, .85), (.8, .8), (.5, .5), (.25, .25))


def sensors():
    raw = (ROOT / "assimilation11ba/protected.json").read_bytes()
    ext = (ROOT / "compiler11bb/extension.json").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(ext).hexdigest() != "1a242fbe849179f945c1697fcdaafa618a35f15ffe98e59f70a91958fa98e065":
        raise ValueError("BB extension")
    child = Child(json.loads(raw))
    return verify_child(json.loads(ext), child, raw), child


def shift(points, amount):
    out = points.copy()
    out[:, 0] = (points[:, 0] + amount + 1) % 2 - 1
    return out


def readings(bb, pair, points, subjects):
    lesson, child = bb
    result = np.zeros((len(points), 2, 6))
    for j, ((a, b), subject) in enumerate(zip(points, subjects, strict=True)):
        slot = pair[subject]
        center, scale = SCALES[slot-38]
        now = point(lesson, slot, a, b, child)
        past = point(lesson, slot, (a-.12+1) % 2 - 1, b, child)
        result[j, subject] = (.6, (now-center)/scale, (now-past)/scale, .5*b,
                              .5*np.cos(np.pi*a), .5*np.sin(np.pi*a))
    return result.reshape(len(points), -1)


def truth(pair, points, subjects, angle):
    columns = np.array(pair)[subjects] - 38
    values = simulator(shift(points, angle))[np.arange(len(points)), columns]
    return (values > np.array(SCALES)[columns, 0]).astype(float)


def trial(bb, pair, seed, angle, strategy):
    rng = np.random.default_rng(seed)
    train = rng.uniform(-1, 1, (16, 2))
    subjects = np.arange(16) % 2
    x = readings(bb, pair, train, subjects)
    y = truth(pair, train, subjects, angle)
    questions = np.stack([readings(bb, pair, shift(train, d), subjects)
                          for d in (-.23, .23)], axis=1)
    initial = rng.normal(0., .12, x.shape[1])
    initial[1::6] += 2  # explicit persistence prior, no knowledge of the rotation
    history = course(initial, x, y, questions, seed + 100000, strategy)

    # No evaluation data exists until every decision for this course is fixed.
    test = rng.uniform(-1, 1, (128, 2))
    subjects = np.arange(128) % 2
    probe = readings(bb, pair, test, subjects)
    target = truth(pair, test, subjects, angle)
    base = np.stack([r.awake for r in history])
    changes = np.stack([r.changes for r in history])
    options = predict(base[:, :, None] + changes, probe)
    losses = ((options - target)**2).mean(axis=-1)
    gains = losses[:, :, :1] - losses
    features = np.stack([r.features for r in history])
    if strategy is None:
        cut = ARMS.index("learned")
        return features[:, :cut, 1:], gains[:, :cut, 1:]

    picks = np.stack([r.picks for r in history])
    reached = options[np.arange(len(history))[:, None], np.arange(len(ARMS)), picks]
    zero = np.tile(predict(initial, probe), (1, len(ARMS), 1))
    checkpoints = np.concatenate((zero, reached))[list(STEPS)]
    # Only the pure wake arm supplies the common frozen contexts for depth comparisons.
    quick = options[:, 0, 0]
    once = predict(np.stack([r.once[0] for r in history]), probe)
    deep = predict(np.stack([r.deep[0] for r in history]), probe)
    depth = np.stack((quick, once, deep))
    good = (depth >= .5) == target
    same = good[0] == good[2]
    learner = ARMS.index("learned")
    selected = picks[:, learner]
    measured = gains[np.arange(16), learner, selected]
    forecast = np.array([r.guesses[learner, j] for r, j in zip(history, selected, strict=True)])
    # Audit hypothetical labels after the fact. No observations flow back to the course.
    hypothetical = [truth(pair, shift(train, d), np.arange(16) % 2, angle) for d in (-.23, .23)]
    imagined = np.stack([r.question[learner] for r in history])
    correct = np.array(hypothetical)[imagined, np.arange(16)]
    guesses = predict(np.stack([r.deep[learner] for r in history]),
                      questions[np.arange(16), imagined]).diagonal()
    return dict(simulated_hit=((guesses >= .5) == correct).mean(),
                brier=((checkpoints-target)**2).mean(axis=-1),
                hit=((checkpoints >= .5) == target).mean(axis=-1),
                depth_brier=((depth-target)**2).mean(axis=(1, 2)),
                depth_hit=good.mean(axis=(1, 2)),
                corrected=(~good[0] & good[2]).sum(), harmed=(good[0] & ~good[2]).sum(),
                confidence_only=(same & (np.abs(quick-deep) > 1e-12)).sum(),
                unchanged=(same & (np.abs(quick-deep) <= 1e-12)).sum(),
                predicted=forecast.mean(), observed=measured.mean(),
                mse=((forecast-measured)**2).mean(), zero_mse=(measured**2).mean(),
                picks=np.bincount(selected, minlength=len(SIGNALS)),
                question=np.bincount([r.question[learner] for r in history], minlength=2))


def cohort(bb, pairs, start, distance, strategy):
    return [trial(bb, pair, start + 8*j + k, distance * (-1 if k % 2 else 1), strategy)
            for j, pair in enumerate(pairs) for k in range(8)]


def summarize(rows):
    results = {key: np.stack([r[key] for r in rows]) for key in rows[0]}
    detail = {}
    for key, values in results.items():
        if key in ("corrected", "harmed", "confidence_only", "unchanged", "picks", "question"):
            detail[key] = values.sum(axis=0).tolist()
        else:
            detail[key] = values.mean(axis=0).round(8).tolist()
    losses = results["brier"][:, -1]
    detail["sd16"] = losses.std(axis=0, ddof=1).round(8).tolist()
    detail["depth_wins"] = int((results["depth_brier"][:, 2] < results["depth_brier"][:, 0]).sum())
    detail["depth_hit_wins"] = int((results["depth_hit"][:, 2] > results["depth_hit"][:, 0]).sum())
    for arm, controls in (("dream", ("wake", "repeat", "swapped")), ("learned", ARMS[:ARMS.index("learned")])):
        idx = ARMS.index(arm)
        others = [ARMS.index(c) for c in controls]
        best = min(others, key=lambda j: losses[:, j].mean())
        hits = results["hit"][:, -1].mean(axis=0)
        wins = int((losses[:, idx] < losses[:, best]).sum())
        delta = (losses[:, best] - losses[:, idx]).mean()
        detail[arm] = dict(best=ARMS[best], wins=wins, delta=round(float(delta), 8),
                           meets=bool(delta >= .005 and wins >= 18 and hits[idx] >= max(hits[others])
                                      and (arm != "learned" or results["mse"].mean() < results["zero_mse"].mean())))
    return detail


def run():
    start = time.process_time()
    bb = sensors()
    development = [r for i, d in enumerate(DISTANCE.values())
                   for r in cohort(bb, DEV, 61000 + 100*i, d, None)]
    x, y = map(np.stack, zip(*development))
    strategy = fit(x.reshape(-1, x.shape[-1]), y.ravel())
    strategy.setflags(write=False)
    trained = time.process_time()
    report = {name: summarize(cohort(bb, TEST, 71000 + 100*i, d, strategy))
              for i, (name, d) in enumerate(DISTANCE.items())}
    end = time.process_time()
    return dict(arms=ARMS, checkpoints=STEPS, development=32, lines_per_distance=24,
                observations_per_line=16, checks_per_subject=64, report=report,
                development_cpu_s=round(trained-start, 3), confirmation_cpu_s=round(end-trained, 3),
                within_budget=end-start <= 90, adopted=False)


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, indent=2))
