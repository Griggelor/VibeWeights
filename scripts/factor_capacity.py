"""Retrospective capacity comparison on fixed tasks; no held-based tuning."""
from math import exp
import random
from bilinear_trial import SIZE, SEEDS, TRAIN, HELD, task


def fit(rows, seed, rank, steps):
    rng = random.Random(seed)
    # First factor exactly matches the earlier initialization.
    u = [[rng.uniform(-0.1, 0.1) for _ in range(SIZE * 2)] for _ in range(rank)]
    for _ in range(steps):
        g = [[0.0] * (SIZE*2) for _ in u]
        for i, j, y in rows:
            v = SIZE + j
            z = y * sum(a[i] * a[v] for a in u)
            q = exp(-abs(z))
            grad = -y * ((q if z >= 0 else 1.0)/(1.0+q))
            for a, b in zip(u, g):
                b[i] += grad * a[v]
                b[v] += grad * a[i]
        for a, b in zip(u, g):
            for i in range(len(a)):
                a[i] -= (0.5/len(rows))*b[i]
    return u


def predict(u, i, j):
    s = sum(a[i]*a[SIZE+j] for a in u)
    return 0 if abs(s) < 1 else (1 if s > 0 else -1)


def experiment():
    report = []
    for family in ("one", "two", "exception"):
        truth = task(family)
        examples = [(i, j, truth[i, j]) for i, j in TRAIN]
        for seed in SEEDS:
            for rank in (1, 2):
                u = fit(examples, seed, rank, 240)
                for split, cells in (("train", TRAIN), ("unseen", HELD)):
                    predicted = [predict(u, *p) for p in cells]
                    report.append(dict(family=family, seed=seed, rank=rank, split=split,
                                       hits=sum(y == truth[p] for y, p in zip(predicted, cells)),
                                       abstentions=predicted.count(0), predictions=predicted))
    return report


if __name__ == "__main__":
    import json
    print(json.dumps(experiment(), sort_keys=True))
