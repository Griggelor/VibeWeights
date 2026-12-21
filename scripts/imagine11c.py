"""PT11C. Design questions near the estimated boundary and ask for real labels."""
from copy import deepcopy
import json
import math

import core11c
from inquiry11c import validate
from preschool_course11 import check
import trial_rates07
from vibeweights.school10 import digest, encode, require


def propose(model, pool):
    """Interpolate endpoint logits once. No label, verifier or extra forward."""
    validate(model, pool)
    logits = []
    head = model["heads"]["switch"]
    for x in pool:
        h, p = trial_rates07.forward(model, "switch", x)
        # Recover the unsaturated logit directly from this forward's activations.
        z = sum(a*b for a, b in zip(head[:-1], h, strict=True)) + head[-1]
        require(math.isfinite(z) and 0 <= p <= 1, "invalid prediction")
        logits.append(z)
    order = sorted(range(32), key=logits.__getitem__)
    negative = [i for i in order if logits[i] < 0]
    positive = sorted((i for i in order if logits[i] > 0), key=lambda i: -logits[i])

    queries, used = [], set()
    for lo, hi in zip(negative[:8], positive[:8]):
        width = logits[hi]-logits[lo]
        require(math.isfinite(width), "logit span overflow")
        t = -logits[lo]/width
        x = tuple((1-t)*a+t*b for a, b in zip(pool[lo][:3], pool[hi][:3])) + (1.,)
        if any(x[:3]) and x not in pool and x not in queries:
            queries.append(x)
            used.update((lo, hi))
    synthetic = len(queries)
    # Include the least certain unused observations when a pair is unavailable
    # or degenerates into a zero vector, duplicate or existing candidate.
    for i in sorted(range(32), key=lambda j: abs(logits[j])):
        if len(queries) == 8:
            break
        if i not in used:
            queries.append(pool[i])
    return queries, synthetic


def train_generated(start, seed, inventory):
    """Use the same menus and eight supervised updates per round as core11c."""
    require(type(seed) is int, "invalid seed")
    menu = list(core11c.pools(seed))
    offered = {x for pool in menu for x in pool}
    require(len(menu) == 24 and len(offered) == 768 and offered.isdisjoint(inventory),
            "repeated or reserved signal")
    origin = digest([core11c.VERSION, seed, .1, "generated", start, menu])
    model = deepcopy(start)
    states, queries, labels = {}, [], []
    synthetic = 0
    for n, pool in enumerate(menu, 1):
        batch, made = propose(model, pool)
        require(len(batch) == len(set(batch)) == 8 and
                set(batch).isdisjoint(queries) and set(batch).isdisjoint(inventory) and
                offered.isdisjoint(batch[:made]), "duplicate or reserved question")
        for x in batch:
            a, b, c, _ = x
            y = check("switch", x)
            require(type(y) is int and y == int(5*a-7*b+3*c > 0), "unverified label")
            trial_rates07.step(model, "switch", (x, y), .1, 1.)
            labels.append(y)
        synthetic += made
        queries.extend(batch)
        if n in (8, 24):
            payload = encode(model)
            require(all(model["heads"][name] == head for name, head in start["heads"].items()
                        if name != "switch"), "inactive head changed")
            states[n] = json.loads(payload)
            model = json.loads(payload)
            require(encode(model) == payload, "failed restart")
    return states, dict(origin=origin, selections=digest(queries), synthetic=synthetic,
                        queries=queries, receipt=digest([origin, queries, labels, states]),
                        cost=dict(forwards=sum(map(len, menu)), updates=len(labels)),
                        drift={str(n):core11c.drift(start, m) for n,m in states.items()},
                        direction_checks=0, restart_equal=True, inactive_equal=True)
