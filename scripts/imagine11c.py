"""PT11C. Design questions near the estimated boundary and ask for real labels."""
from copy import deepcopy
import json
import math

import core11c
from inquiry11c import validate
from preschool_course11 import check
import trial_rates07
from vibeweights.school10 import digest, encode, require


def propose(model, pool, mixed=False):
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

    uncertain = sorted(range(32), key=lambda j: abs(logits[j]))
    originals = uncertain[:4] if mixed else []
    queries, used = [], set(originals)
    for lo, hi in zip(negative[:8], positive[:8]):
        if len(queries) == 8-len(originals):
            break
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
    for i in uncertain:
        if len(queries) == 8-len(originals):
            break
        if i not in used:
            queries.append(pool[i])
    return [pool[i] for i in originals]+queries, synthetic


def train_generated(start, seed, inventory, *, rate=.1, mixed=False):
    """Use the same menus and eight supervised updates per round as core11c."""
    require(type(seed) is int and type(rate) is float and rate in (.1, 1.)
            and type(mixed) is bool, "invalid design")
    menu = list(core11c.pools(seed))
    offered = {x for pool in menu for x in pool}
    require(len(menu) == 24 and len(offered) == 768 and offered.isdisjoint(inventory),
            "repeated or reserved signal")
    origin = digest([core11c.VERSION, seed, rate, "mixed" if mixed else "generated", start, menu])
    model = deepcopy(start)
    states, queries, labels = {}, [], []
    synthetic = 0
    for n, pool in enumerate(menu, 1):
        batch, made = propose(model, pool, mixed)
        offset = 4 if mixed else 0
        require(len(batch) == len(set(batch)) == 8 and
                set(batch).isdisjoint(queries) and set(batch).isdisjoint(inventory) and
                offered.isdisjoint(batch[offset:offset+made]), "duplicate or reserved question")
        for x in batch:
            a, b, c, _ = x
            y = check("switch", x)
            require(type(y) is int and y == int(5*a-7*b+3*c > 0), "unverified label")
            trial_rates07.step(model, "switch", (x, y), rate, 1.)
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
