"""PT11E5. Select 40 of 64 peer offers before querying the receiver's teacher."""
from .school10 import require

SIZE = 64
BUDGET = 40
DISTANCES = 8*SIZE + sum(SIZE-i for i in range(1, BUDGET))


def _point(x):
    return (type(x) is tuple and len(x) == 4 and
            all(type(v) in (float, int) and -1 <= v <= 1 for v in x) and x[3] == 1)


def _check(offers, initial):
    require(type(offers) is list and len(offers) == SIZE and
            all(type(row) in (tuple, list) and len(row) == 2 and _point(row[0])
                and type(row[1]) is int and row[1] in (0, 1) for row in offers),
            "expected 64 labeled switch offers")
    points = [x for x, _ in offers] + initial
    require(len(set(points)) == len(points), "repeated point")
    require(any(all(x[j] == 0 for x in points) for j in range(3)), "mixed planes")


def surprise(offers, probabilities):
    """The host has already converted each offered label to receiver polarity."""
    _check(offers, [])
    require(type(probabilities) is list and len(probabilities) == SIZE and
            all(type(p) in (int, float) and 0 <= p <= 1 for p in probabilities),
            "expected 64 probabilities")
    scores = [abs(p-y) for (_, y), p in zip(offers, probabilities, strict=True)]
    return sorted(range(SIZE), key=lambda i: (-round(scores[i], 12), i))[:BUDGET]


def _squared(x, y):
    return sum((x[j]-y[j])**2 for j in range(3))


def coverage(offers, initial):
    """Greedy farthest-point sampling. Cache minima, rounding only for ranking."""
    require(type(initial) is list and len(initial) == 8 and all(map(_point, initial)),
            "expected eight calibration points")
    _check(offers, initial)
    return _extend(offers, initial, [])


def mixed(offers, initial, probabilities):
    """Prioritize 16 surprising messages, then fill the remaining spatial gaps."""
    chosen = surprise(offers, probabilities)[:16]
    require(type(initial) is list and len(initial)==8 and all(map(_point, initial)),
            "expected eight calibration points")
    _check(offers, initial)
    return _extend(offers, initial, chosen)


def _extend(offers, initial, chosen):
    known = initial + [offers[i][0] for i in chosen]
    nearest = {i:min(_squared(x, y) for y in known)
               for i, (x, _) in enumerate(offers) if i not in chosen}
    while len(chosen)<BUDGET:
        i = min(nearest, key=lambda j: (-round(nearest[j], 12), j))
        chosen.append(i)
        del nearest[i]
        if len(chosen) < BUDGET:
            for j in nearest:
                nearest[j] = min(nearest[j], _squared(offers[i][0], offers[j][0]))
    return chosen
