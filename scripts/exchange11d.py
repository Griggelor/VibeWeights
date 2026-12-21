"""PT11D. A synchronous transfer round between two private PT11C5 switches."""
import math

import inquiry11c
import trial_rates07 as net
from vibeweights.local11c import local, matrix, project
from vibeweights.school10 import require

OWNERS = ("a", "b")
MODES = ("solo", "blind", "gated", "positive", "to_a", "to_b")


def _vector(v, n):
    return (type(v) in (tuple, list) and len(v) == n and
            all(type(x) in (int, float) and math.isfinite(x) for x in v))


def options(own, peer):
    """Keep both the readout and its four local coefficients in each offer."""
    def blend(sign):
        return tuple([.75*a + sign*.25*b for a, b in zip(left, right, strict=True)]
                     for left, right in zip(own, peer, strict=True))
    return {0: (list(own[0]), list(own[1])), 1: blend(1), -1: blend(-1)}


def pick(mode, owner, errors):
    """Choose from errors in own, plus, minus order. Ties prefer plus."""
    require(mode in MODES and owner in OWNERS and len(errors) == 3 and
            all(type(n) is int and 0 <= n <= 8 for n in errors), "invalid proposals")
    if mode == "solo" or (mode.startswith("to_") and mode != "to_"+owner):
        return 0
    if mode == "blind":
        return 1
    own, plus, minus = errors
    if mode == "positive" or plus <= minus:
        return 1 if own - plus >= 2 else 0
    return -1 if own - minus >= 2 else 0


def _predict(model, x):
    _, p = net.forward(model, "switch", x)
    require(type(p) in (int, float) and 0 <= p <= 1, "bad switch output")
    return int(p >= .5)


def advance(base, heads, groups, mode, teacher):
    """Offer pre-round weights only. The teacher may retract individual labels."""
    require(mode in MODES and callable(teacher), "invalid round")
    require(all(type(d) is dict and set(d) == set(OWNERS) for d in (heads, groups)),
            "expected two participants")
    for who in OWNERS:
        pair = heads[who]
        require(type(pair) in (tuple, list) and len(pair) == 2 and
                _vector(pair[0], 5) and _vector(pair[1], 4), "invalid private state")
        inquiry11c.validate(base, groups[who])
    require(set(groups["a"]).isdisjoint(groups["b"]), "shared example")

    # No label or newly trained head may influence this round's proposals.
    proposals, selections, predictions = {}, {}, {}
    for who, peer in (("a", "b"), ("b", "a")):
        proposals[who] = options(heads[who], heads[peer])
        models = {k:local(base, *pair) for k, pair in proposals[who].items()}
        for model in models.values():
            matrix(model)  # Reject overflow even in an unused proposal.
        pool = groups[who]
        ids = inquiry11c.choose(models[0], pool, "uncertain")
        require(type(ids) is list and len(ids) == 8 and
                all(type(i) is int and 0 <= i < 32 for i in ids) and
                ids == sorted(set(ids)), "bad selection")
        selections[who] = ids
        predictions[who] = [[_predict(models[k], pool[i]) for i in ids] for k in (0, 1, -1)]

    event = {}
    for who in OWNERS:
        ids = selections[who]
        labels = [teacher(who, i, groups[who][i]) for i in ids]
        require(all(y is None or (type(y) is int and y in (0, 1)) for y in labels),
                "invalid teacher label")
        errors = [sum(v != y for v, y in zip(row, labels, strict=True) if y is not None)
                  for row in predictions[who]]
        event[who] = dict(indices=ids, labels=labels, pick=pick(mode, who, errors),
                          errors=errors, forwards=56, updates=0)

    updated = {}
    for who, row in event.items():
        head, offset = proposals[who][row["pick"]]
        model = local(base, head, offset)
        for i, y in zip(row["indices"], row["labels"], strict=True):
            if y is None:
                continue
            net.step(model, "switch", (groups[who][i], y), 1., 1.)
            head = model["heads"]["switch"]
            offset = project(base, model)
            model = local(base, head, offset)
            matrix(model)
            row["updates"] += 1
        updated[who] = (head, offset)
    return updated, event
