"""Sealed assessment inputs, never used to fit, rank, or choose candidates."""
import numpy as np

from host11s import batch, hits
from lineage11r import require
from tasks11r import pairs, partition
from tasks11s import panel, parse, render0, render1, render2

WORLDS = ('reverse', 'floor', 'cap', 'bounce')
HELD = ('double', 'mirror')
STYLES = (render0, render1, render2)


def tests(seed, w, norm, meanings):
    kinds = ['positive', 'negative', 'scale']
    if w != 'anchor':
        kinds.extend(['conflict', 'common'])
    if w in ('bounce', 'cap', 'floor', 'mirror'):
        kinds.append('boundary')
    verbs = {s: sorted(v for v, sign in meanings.items() if sign == s)[0] for s in (-1, 1)}
    result = {}
    for kind in kinds:
        examples = panel(f's/{seed}/exam/{w}/{kind}', w, kind)
        items = []
        for j, (x, y) in enumerate(r for pair in examples for r in pair):
            require(partition(x) in ('shift', 'scale', 'boundary'), 'exam split leak')
            render = STYLES[j % len(STYLES)]
            parsed = parse(render(x, verbs[x[3]]), meanings)
            require(parsed == x and parse(render(x, 'unbelegt'), meanings) is None,
                    'bad held-out reading')
            items.append((parsed, y))
        result[kind] = batch(items, norm)
    return result


def score(net, checks):
    result = {}
    for k, xy in checks.items():
        both = hits(net, xy).reshape(-1, 2).all(axis=1)
        result[k] = int(both.sum())
        f = xy[1][::2, 0] != xy[1][1::2, 0]
        if k == 'boundary':
            require(int(f.sum()) == 32, 'boundary coverage')
            result.update(change=int(both[f].sum()), stable=int(both[~f].sum()))
        elif 'conflict' not in checks and k in ('positive', 'negative'):
            require(int(f.sum()) == 32, 'missing absolute cases')
            result[k+'_flip'] = int(both[f].sum())
    return result


def classic(seed, norm):
    return batch([r for p in pairs(f's/{seed}/old', 'classic', 'shift', 64) for r in p], norm)


def assess(net, checks, old):
    return dict(**score(net, checks), old=int(hits(net, old).reshape(-1, 2).all(axis=1).sum()))


def teach(net, data, lr=.004, pair=1.):
    x, y = data
    net.train(x, y, np.zeros_like(y), lr=lr, pair=pair)
