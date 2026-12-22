"""Measure private sharing and choose a bounded archive after a subject shift."""
import numpy as np

from .sharing11w import pack, routes


def observations(pool, records):
    """Record both routed and individual binary predictions on visible guards."""
    choices = routes(pool, records)
    individual = []
    for r in records:
        x, y = r['ordinary']
        individual.append([((m.predict(x) >= .5) == y).all(axis=1).astype(int).tolist()
                           for m in pool])
    return dict(routes=choices, individual=individual)


def recover(pool, records, capacity):
    """Greedily restore full experts for visible shifted guards, using a fixed budget.

    This is a replacement reservoir: the shared active weights are released. The
    uncompressed cold archive is reported separately by the caller.
    """
    capacity = min(capacity, len(pool))
    if capacity < 1:
        raise ValueError('empty recovery budget')
    losses = np.empty((len(pool), len(records)))
    for i, model in enumerate(pool):
        for j, r in enumerate(records):
            x, y = r['cue']
            losses[i, j] = ((model.predict(x)-y)**2).mean()
    selected = []
    best = np.full(len(records), np.inf)
    while len(selected) < capacity:
        remaining = [i for i in range(len(pool)) if i not in selected]
        pick = min(remaining, key=lambda i: (float(np.minimum(best, losses[i]).sum()), i))
        selected.append(pick)
        best = np.minimum(best, losses[pick])
    return sorted(selected)


def share(pool, records):
    before = observations(pool, records)
    packed, info = pack(pool, records)
    return packed, info, before, observations(packed, records)
