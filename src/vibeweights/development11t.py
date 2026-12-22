"""Private alternatives scored after a simulated return to an earlier subject."""
from copy import deepcopy

import numpy as np

from .development11s import candidate, loss
from .school10 import require


def options(mode):
    require(mode in ('adaptive', 'no_grow', 'no_return'), 'unknown experiment')
    actions = ['keep', 'continue', 'quarter', 'half', 'return', 'grow']
    if mode != 'adaptive':
        actions[actions.index(mode[3:])] = 'gentle'
    return actions


def mix(data, memory, count):
    require(0 <= count <= min(len(data[0]), len(memory[0])), 'invalid replay')
    if not count:
        return data
    return tuple(np.concatenate((a[:-count], b[:count])) for a, b in zip(data, memory, strict=True))


def decide(mode, net, models, data, memory, interruption, feedback, key):
    """Fixed update and slot counts across controls, explicit parameter accounting."""
    candidates, scores = {}, {}
    work = updates = slots = 0
    for name in options(mode):
        count = {'quarter': 8, 'half': 16}.get(name, 0)
        block = mix(data, memory, count)
        child, units = candidate(net, models, 'continue' if count else name, block, memory, key)
        if units:
            slots += 2*len(block[0])
            updates += 2
        # The temporary future must not contaminate the selected branch.
        probe = deepcopy(child)
        x, y = interruption
        for _ in range(2):
            probe.train(x, y, np.zeros_like(y), lr=.001)
        updates += 2
        slots += 2*len(x)
        work += units + 2*sum(v.size for v in probe.params.values())
        candidates[name] = child
        scores[name] = tuple(loss(probe, xy) for xy in feedback)
    chosen = min(scores, key=lambda a: sum(scores[a]))
    delta = [a-b for a, b in zip(scores['keep'], scores[chosen])]
    return candidates[chosen], dict(action=chosen, work=work, slots=slots, updates=updates,
                                    branches=len(candidates), new_gain=delta[0], old_gain=delta[1])
