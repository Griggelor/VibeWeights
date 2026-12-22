"""Course and panel construction. World identities stay on the teacher side."""
import numpy as np

from lineage11r import digest, require
from tasks11r import pairs, render, parse, partition
from vibeweights.course11r import inputs
from vibeweights.worlds11p import operand

ORDER = ('classic', 'plus', 'bounce', 'cap', 'anchor',
         'plus', 'classic', 'cap', 'anchor', 'bounce',
         'anchor', 'bounce', 'classic', 'plus', 'cap',
         'cap', 'anchor', 'plus', 'bounce', 'classic')
FAMILIES = ORDER[:5]
NEW = ('reverse', 'floor')


def rows(seed, world, split, n, meanings=None):
    records = pairs(seed, world, split, n)
    result = []
    if meanings:
        verbs = {s: sorted(k for k, v in meanings.items() if v == s) for s in (-1, 1)}
    for pair in records:
        for x, y in pair:
            require(partition(x) == split, 'panel overlap')
            if meanings:
                style = len(result) % 2 if split == 'train' else 2
                words = verbs[x[3]]
                text = render(x, words[(len(result)//2) % len(words)], style)
                require(parse(text, meanings) == x, 'surface drift')
                if style == 2:
                    require(parse(render(x, 'unbelegt', style), meanings) is None,
                            'unknown word accepted')
                x = parse(text, meanings)
            result.append((x, y))
    return result


def pack(records, nodes, spec):
    xs, ys = zip(*records)
    a = np.zeros((len(xs), 2))
    if spec:
        a[:] = [[operand(nodes, i, x[:5])/16 for i in (spec[0], spec[2])] for x in xs]
    return np.array(xs), np.array(ys), a


def course(seed, live, spec):
    lessons = [rows(f'r/{seed}/{i}', w, 'train', 512, live.pupil.meanings)
               for i, w in enumerate(ORDER)]
    x, y, a = pack([v for group in lessons for v in group], live.open.model.model['nodes'], spec)
    first = x[:1024]
    norm = first.mean(axis=0), first.std(axis=0)
    require(np.all(norm[1] > 0), 'degenerate column')
    return (x, y, a), norm, [digest(g) for g in lessons]


def transformed(data, norm, arm):
    x, y, a = data
    return inputs(x, norm, arm == 'center'), y, a


def panels(seed, live, spec):
    result = {}
    for w in FAMILIES+NEW:
        kinds = ['shift', 'scale', 'probe']
        if w in ('bounce', 'cap'):
            kinds.append('boundary')
        if w in NEW:
            kinds.append('train')
        for kind in kinds:
            n = 16 if kind == 'train' else 64 if kind == 'probe' else 128
            data = rows(f'r/{seed}/{w}/{kind}', w, kind, n, live.pupil.meanings)
            result[w, kind] = pack(data, live.open.model.model['nodes'], spec)
    return result
