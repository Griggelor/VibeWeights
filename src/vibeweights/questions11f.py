"""PT11F. Exchange question coordinates only. Each head ranks with its own scores."""
from math import dist

from .school10 import require

POLICIES = ("uncertain", "confident", "random", "diverse")
SIZE = 32
BUDGET = 8


def _validate(pool, probabilities, sizes):
    require(type(pool) is list and len(pool) in sizes, "wrong menu size")
    require(all(type(x) is tuple and len(x) == 4 and
                all(type(v) in (float, int) and -1 <= v <= 1 for v in x) and
                x[3] == 1 for x in pool), "expected bare switch coordinates")
    require(len(set(pool)) == len(pool), "duplicate question")
    require(type(probabilities) is list and len(probabilities) == len(pool) and
            all(type(p) in (float, int) and 0 <= p <= 1 for p in probabilities),
            "expected one probability per question")


def _rank(probabilities, confident=False):
    sign = -1 if confident else 1
    return sorted(range(len(probabilities)),
                  key=lambda i: (sign * round(abs(probabilities[i] - .5), 12), i))


def offer(policy, pool, probabilities):
    """Select eight indices in original order. Random uses an iid pool's prefix."""
    require(type(policy) is str and policy in POLICIES, "unknown question policy")
    _validate(pool, probabilities, (SIZE,))
    if policy == "random":
        return list(range(BUDGET))
    ranked = _rank(probabilities, policy == "confident")
    if policy != "diverse":
        return sorted(ranked[:BUDGET])

    # Among the 16 least certain points, cover the gaps between previous picks.
    chosen = [ranked[0]]
    nearest = dict.fromkeys(ranked[1:2*BUDGET], float("inf"))
    while len(chosen) < BUDGET:
        x = pool[chosen[-1]]
        for j in nearest:
            nearest[j] = min(nearest[j], dist(x, pool[j]))
        index = min(nearest, key=lambda j: (-round(nearest[j], 12), j))
        chosen.append(index)
        del nearest[index]
    return sorted(chosen)


def accept(own, own_probs, incoming, incoming_probs):
    """Return indices in own + incoming. Both prediction lists are the receiver's."""
    _validate(own, own_probs, (SIZE,))
    _validate(incoming, incoming_probs, (0, BUDGET, SIZE))
    require(set(own).isdisjoint(incoming), "shared question")
    return sorted(_rank(own_probs + incoming_probs)[:BUDGET])
