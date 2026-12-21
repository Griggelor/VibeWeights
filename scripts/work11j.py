"""Logical work of one PT11J head's parallel updates on a fresh block."""
from vibeweights.scene11g import feasible
from vibeweights.school10 import require
from vibeweights.sprout11h import _finite


def _units(state):
    require(type(state) in (tuple, list) and len(state) == 3, "missing private state")
    name, pair, units = state
    require(type(name) is str and name.strip() and type(units) in (tuple, list),
            "invalid private state")
    require(type(pair) in (tuple, list) and len(pair) == 2 and
            all(type(v) in (tuple, list) and len(v) == size and all(map(_finite, v))
                for v, size in zip(pair, (5, 4), strict=True)), "unexpected parameter count")
    result = []
    for unit in units:
        require(type(unit) in (tuple, list) and len(unit) == 3, "malformed unit")
        x, radius, weight = unit
        require(type(x) in (tuple, list) and feasible(tuple(x)) and
                _finite(radius) and radius > 0 and _finite(weight), "invalid private unit")
        result.append((tuple(x), radius, weight))
    require(len({x for x, _, _ in result}) == len(result), "duplicate center")
    return result


def cost(previous, current, program, batch, recent):
    """Return presentations, basis evaluations, added units and stored scalars.

    Each branch starts with all current examples free. A growth step scores
    only free centers, then fits on the entire block even when none remain.
    Count zero-weight basis terms too. Storage covers this round's private
    snapshot. Prediction panels and shared parameters are separate.
    """
    require(type(batch) is int and type(recent) is int and 0 < batch <= recent,
            "inconsistent block sizes")
    require(type(program) is str and program and set(program) <= set("LGW"), "unknown step")
    passes = {"once": batch, "twice": 2*batch, "fresh": 2*recent}
    routes = {"narrow": "G", "wide": "W", "chain": program}
    require(type(previous) is dict and type(current) is dict and
            previous.keys() == current.keys() == passes.keys() | routes.keys(), "wrong bank")
    old, new, result = set(), set(), {}
    for name in previous:
        before, after = _units(previous[name]), _units(current[name])
        require(name == "fresh" or previous[name][0] == current[name][0], "changed branch")
        if name in passes:
            require(not before and not after, "unexpected radial branch")
            result[name] = [passes[name], 0, 0, 9]
            continue
        width = len(before)
        require([u[:2] for u in before] == [u[:2] for u in after[:width]],
                "removed or moved center")
        old.update(x for x, _, _ in before)
        new.update(x for x, _, _ in after[width:])
        examples = basis = 0
        free = batch
        for op in routes[name]:
            if op == "L":
                examples += 2*batch
                continue
            basis += free*width
            if free:
                require(width < len(after) and after[width][1] == (.35 if op == "G" else .8),
                        "missing or incorrect radial addition")
                free -= 1
                width += 1
            basis += batch*width
            examples += batch
        require(width == len(after) and (free < batch or before == after),
                "unexpected radial change")
        result[name] = [examples, basis, batch-free, 9+6*width]
    require(old.isdisjoint(new) and len(new) <= batch, "inconsistent training centers")
    return result
