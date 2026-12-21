"""Ask for variation in a locally under-observed coordinate, never for a label."""
from math import fsum
from .questions11f import _rank, _validate
from .school10 import require


def axis_or_none(axis):
    require(axis is None or type(axis) is int and axis in range(3), "invalid request")


def need(pool):
    _validate(pool,[.5]*32,(32,))
    missing = [i for i in range(3) if fsum(x[i]*x[i] for x in pool)/32 < .12]
    return missing[0] if len(missing)==1 else None


def suggest(pool,axis):
    axis_or_none(axis)
    _validate(pool,[.5]*32,(32,))
    if axis is None:
        return list(range(8))
    ranked = sorted(range(32),key=lambda j:(-round(abs(pool[j][axis]),12),j))
    return sorted(ranked[:8])


def invent(pool,axis):
    axis_or_none(axis)
    _validate(pool,[.5]*32,(32,))
    if axis is None:
        return pool[:8]
    return [x[:axis]+(1. if i%2 else -1.,)+x[axis+1:] for i,x in enumerate(pool[:8])]


def take(axis,own,probs,extra,scores):
    axis_or_none(axis)
    _validate(own,probs,(32,))
    _validate(extra,scores,(8,))
    if axis is None:
        return sorted(_rank(probs)[:8])
    require(set(own).isdisjoint(extra), "duplicate partner question")
    good = [i for i in _rank(scores) if abs(extra[i][axis])>=.6][:3]
    return sorted(_rank(probs)[:8-len(good)]+[32+i for i in good])
