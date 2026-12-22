"""Reproduce the historical course and teach identical-length new courses."""
from host11z import bank as historical, clone
from lineage11aa import GROUPS, require
from materials11r import ORDER, course, transformed
from vibeweights.course11r import Model, advance


def bank(seed, live, spec):
    if seed in GROUPS[0]:
        return historical(seed, live, spec)
    require(seed in GROUPS[1], 'unknown line')
    raw, norm, lessons = course(seed, live, spec)
    data = transformed(raw, norm, 'pair')
    net, models = Model(seed), []
    for i in range(len(ORDER)):
        net, _ = advance(net, 'pair', seed, i, data)
        models.append(clone(net))
    return models, norm, lessons
