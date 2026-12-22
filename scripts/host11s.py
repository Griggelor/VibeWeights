"""Reconstruct the PT11R pair trajectory. Only copies can receive new examples."""
import json
from functools import lru_cache

import numpy as np

from lineage11r import DATA, SEEDS, require
from materials11r import FAMILIES, ORDER, course, rows, transformed
from vibeweights.course11r import Model, advance, inputs


@lru_cache(maxsize=1)
def _reference():
    return json.loads((DATA/'course11r.json').read_text(encoding='utf-8'))['rows']


def clone(net, reset=False):
    if not reset:
        return Model.restore(net.state())
    child = Model(0, net.learn, net.width)
    child.params = {k: v.copy() for k, v in net.params.items()}
    return child


def batch(records, norm):
    x, y = zip(*records)
    return inputs(x, norm), np.array(y)


def hits(net, xy):
    x, y = xy
    return ((net.predict(x) >= .5) == y).all(axis=1)


def bank(seed, live, spec):
    ref = _reference()[SEEDS.index(seed)]
    raw, norm, lessons = course(seed, live, spec)
    require(ref['seed'] == seed and ref['lessons'] == lessons and
            ref['proof']['parent'] == live.save()[1], 'wrong PT11R origin')
    data = transformed(raw, norm, 'pair')
    checks = [batch(rows(f'r/{seed}/{w}/probe', w, 'probe', 64), norm) for w in FAMILIES]
    net = Model(seed)
    result = []
    for i, phase in enumerate(ref['arms']['pair']['phases']):
        net, _ = advance(net, 'pair', seed, i, data)
        require(net.step == 128*(i+1) and phase['probe'] ==
                [int(hits(net, check).sum()) for check in checks], 'PT11R forecast drift')
        result.append(clone(net))
    require(len(result) == len(ORDER), 'incomplete reconstruction')
    return result, norm, lessons
