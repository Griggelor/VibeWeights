"""Estimate joint choices closer to deployment using pairs of withheld new lessons."""
import numpy as np

from . import pair11kg as kg


def fold(initial, extra, index):
    kg._validate(initial, extra, [])
    if extra.shape[1] != 6 or type(index) is not int or index not in (0, 1, 2):
        raise ValueError('expected three consecutive pairs of new lessons')
    held = np.arange(6)//2 == index
    return np.concatenate([initial, extra[:, ~held]], axis=1), extra[:, held]


def _cross(model, initial, extra, banks):
    trials, cutoffs = [], []
    for index in range(3):
        train, held = fold(initial, extra, index)
        local = kg.jy.Local.fit(train)
        table = kg._observe(model, local, held, banks)
        for row in table.values():
            # KG counts the first half of each block. Across the original
            # six examples the early positions are 0,1 (all), 2 (one), then none.
            if index == 0:
                row[2:] = row[:2]
            elif index == 2:
                row[2:] = [0, 0]
        trials.append(table)
        cutoffs.append(local.cutoff)
    total = {p: [sum(field) for field in zip(*(t[p] for t in trials), strict=True)]
             for p in trials[0]}
    return cutoffs, total, [list(t.values()) for t in trials]


def learn(model, initial, extra, banks):
    kg._validate(initial, extra, banks)
    if len(banks) != 2:
        raise ValueError('paired study needs two sources')
    sources = [bank.astype(np.int64, copy=True) for bank in banks]
    cutoffs, totals, trials = _cross(model, initial, extra, sources)
    order = sorted(range(2), key=lambda i: kg.key(sources[i]))
    effects = list(totals.values())
    selected = kg.select(effects, order)
    final = kg.jy.Local.fit(np.concatenate((initial, extra), axis=1))
    menus = tuple(tuple(kg._rules(model, final, b)) for b in sources)
    final.own.setflags(write=False)
    for menu in menus:
        for bank, ids, scales in menu:
            for field in (bank, ids, scales):
                field.setflags(write=False)
    decision = kg.Decision(final.own, cutoffs+[final.cutoff], effects, order, selected, menus)
    decision.head()
    return decision, trials


def rebuild(model, initial, extra, banks):
    kg._validate(initial, extra, banks)
    if extra.shape[1] != 6:
        raise ValueError('expected six new lessons')
    if len(banks) == 2:
        return learn(model, initial, extra, banks)[0].head()
    if not banks:
        return kg.rebuild(model, initial, extra, [])
    _, totals, _ = _cross(model, initial, extra, banks)
    index, = kg._choose(totals, [0])
    local = kg.jy.Local.fit(np.concatenate((initial, extra), axis=1))
    return kg.jy.compile_head(local.own, [kg._rules(model, local, banks[0])[index]])
