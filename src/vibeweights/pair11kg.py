"""Learn joint source choices from lessons received after the initial local fit."""
from dataclasses import dataclass, field
import json
from itertools import product
from math import isqrt

import numpy as np

from . import outcome11kd as kd
from .portable11jo import predict

jy = kd.jy
ACTIONS = ('own', 'quarter', 'half', 'kd2', 'kd')
SIZE = len(ACTIONS)


def key(bank):
    return tuple(sorted(row.astype('<i4').tobytes() for row in bank))


def _choose(table, order, *, price=1, margin=True, early=False):
    def rank(pair):
        gain, loss = table[pair][2:] if early else table[pair][:2]
        changed = gain+loss
        discount = 1+isqrt(changed-1) if margin and changed else 0
        return (price*loss+discount-gain, loss, sum(pair), tuple(pair[i] for i in order))
    # The all-local choice always has rank (0,0,0,...).
    return list(min(table, key=rank))


def select(effects, order):
    if (type(effects) is not list or len(effects) != SIZE**2 or type(order) is not list
            or any(type(i) is not int for i in order) or sorted(order) != [0, 1]):
        raise ValueError('incomplete paired comparison')
    for row in effects:
        if (type(row) is not list or len(row) != 4 or any(type(i) is not int or i < 0 for i in row)
                or row[2] > row[0] or row[3] > row[1]):
            raise ValueError('invalid changes')
    if any(effects[0]):
        raise ValueError('reference must be unchanged')
    table = dict(zip(product(range(SIZE), repeat=2), effects, strict=True))
    same = {p: v for p, v in table.items() if p[0] == p[1]}
    separate = [_choose({p: v for p, v in table.items() if not p[1-i]}, order)[i]
                for i in (0, 1)]
    return dict(kg=_choose(table, order), kg2=_choose(table, order, price=2),
                kg4=_choose(table, order, price=4), raw=_choose(table, order, margin=False),
                early=_choose(table, order, early=True), same=_choose(same, order),
                separate=separate)


def _rules(model, local, bank):
    ids, split, features = kd.describe(local, bank)
    on = (ids >= 0).astype(np.int64)
    levels = (0*on, on, 2*on, model.choose(ids, features, 2),
              model.choose(ids, features), 2*split)
    return [(bank, ids, scales) for scales in levels]


def _validate(before, after, banks):
    for lessons in (before, after):
        jy._signed(lessons, 3, 0, 1024)
        if len(lessons) < 2 or lessons.shape[1] % 2 or not lessons.any(axis=2).all():
            raise ValueError('expected paired nonempty lessons')
    if before.shape[::2] != after.shape[::2]:
        raise ValueError('incompatible revision')
    if not isinstance(banks, (list, tuple)) or len(banks) > 2:
        raise ValueError('expected up to two experimental sources')
    for bank in banks:
        jy._bank(bank, before.shape[::2])


def _observe(model, first, extra, banks):
    menus = [_rules(model, first, bank) for bank in banks]
    exam = extra.reshape(-1, extra.shape[-1])
    n = extra.shape[1]
    expected = np.arange(len(exam))//n
    original = predict(exam, first.own)[0] == expected
    early = np.arange(len(exam)) % n < n//2
    table = {}
    for pair in product(range(SIZE), repeat=len(banks)):
        updates = [choices[i] for choices, i in zip(menus, pair, strict=True)]
        correct = predict(exam, jy.compile_head(first.own, updates))[0] == expected
        gain, loss = correct & ~original, ~correct & original
        table[pair] = [int(x.sum()) for x in (gain, loss, gain & early, loss & early)]
    return table


@dataclass(frozen=True)
class Decision:
    own: np.ndarray
    cutoffs: list
    effects: list
    order: list
    selected: dict
    menus: tuple
    _record: bytes = field(init=False, repr=False)

    def _record_bytes(self):
        return json.dumps([self.effects, self.order, self.selected], sort_keys=True).encode()

    def __post_init__(self):
        if self.selected != select(self.effects, self.order):
            raise ValueError('inconsistent selection')
        object.__setattr__(self, '_record', self._record_bytes())

    def contributions(self, name):
        if self._record_bytes() != self._record:
            raise ValueError('changed evidence or policy')
        if name == 'own':
            return []
        if name == 'halfsplit':
            pair = [SIZE]*2
        elif name in ACTIONS:
            pair = [ACTIONS.index(name)]*2
        elif name in self.selected:
            pair = self.selected[name]
        else:
            raise ValueError('unknown policy')
        return [menu[i] for menu, i in zip(self.menus, pair, strict=True)]

    def head(self, name='kg'):
        return jy.compile_head(self.own, self.contributions(name))


def learn(model, initial, extra, banks):
    _validate(initial, extra, banks)
    if len(banks) != 2:
        raise ValueError('paired study needs two sources')
    copies = [b.astype(np.int64, copy=True) for b in banks]
    for b in copies:
        b.setflags(write=False)
    first = jy.Local.fit(initial)
    effects = list(_observe(model, first, extra, copies).values())
    order = sorted(range(2), key=lambda i: key(copies[i]))
    selected = select(effects, order)
    revised = jy.Local.fit(np.concatenate((initial, extra), axis=1))
    menus = tuple(tuple(_rules(model, revised, b)) for b in copies)
    revised.own.setflags(write=False)
    for menu in menus:
        for _, ids, scales in menu:
            ids.setflags(write=False)
            scales.setflags(write=False)
    result = Decision(revised.own, [first.cutoff, revised.cutoff], effects, order, selected, menus)
    result.head()  # Includes copy checks against the revised model.
    return result


def rebuild(model, initial, extra, banks):
    """Repeat the decision using only currently retained material."""
    _validate(initial, extra, banks)
    if len(banks) == 2:
        return learn(model, initial, extra, banks).head()
    if not banks:
        return jy.Local.fit(np.concatenate((initial, extra), axis=1)).own
    table = _observe(model, jy.Local.fit(initial), extra, banks)
    index, = _choose(table, [0])
    revised = jy.Local.fit(np.concatenate((initial, extra), axis=1))
    return jy.compile_head(revised.own, [_rules(model, revised, banks[0])[index]])
