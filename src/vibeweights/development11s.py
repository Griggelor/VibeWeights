"""Private alternative developments. Selection sees feedback, never exams."""
from copy import deepcopy

import numpy as np

from .course11r import widen
from .school10 import require

OPTIONS = ('continue', 'replay', 'return', 'grow', 'keep')


def loss(net, examples):
    x, y = examples
    return float(np.mean((net.predict(x)-y)**2))


def choices(mode, step, schedule):
    if mode == 'adaptive':
        return OPTIONS
    if mode == 'budget':
        return ('continue', 'replay', 'return', 'gentle', 'keep')
    return ('grow' if step in schedule else 'continue',)


def candidate(net, models, action, data, old, key):
    """Use only the current lesson and previously available approved examples."""
    if action == 'keep':
        return net, 0
    x, y = data
    if action == 'return':
        origin = min(models, key=lambda m: loss(m, data))
        child = deepcopy(origin)
        child.step = 0
        for field in (child.m, child.v):
            for value in field.values():
                value.fill(0.)
        if child.width < net.width:
            child = widen(child, key, net.width-child.width)
    elif action == 'grow':
        child = widen(net, key)
    else:
        require(action in ('continue', 'replay', 'gentle'), 'invalid learning action')
        child = deepcopy(net)
        if action == 'replay':
            x = np.concatenate((x[:-8], old[0]))
            y = np.concatenate((y[:-8], old[1]))
    for _ in range(2):
        child.train(x, y, np.zeros_like(y), lr=.00025 if action == 'gentle' else .001)
    return child, 2*sum(v.size for v in child.params.values())


def decide(options, feedback):
    """Do not use the training error for deciding between interventions."""
    return min(options, key=lambda action: loss(options[action], feedback))


def intervals(count, blocks):
    require(0 <= count <= blocks, 'invalid expansion count')
    return {int((j+.5)*blocks/count) for j in range(count)}
