"""Mechanically separate the PT11EK authors' files into disjoint views."""
import argparse
from itertools import permutations
import json
from pathlib import Path

from vibeweights.world11eh import tokens


def split(folder, panel='ek'):
    starts, offered, anchors, reserve = [], {}, {}, []
    shared = set()
    for path in sorted(folder.glob(panel+'_*.json')):
        label = path.stem.split('_', 1)[1]
        data = json.loads(path.read_bytes())
        if [len(data[k]) for k in ('seed', 'lessons', 'transfer', 'shared', 'unknown')] != [3, 10, 12, 3, 2]:
            raise ValueError('incomplete author contribution')
        starts.extend((s, label) for s in data['seed'])
        for s in data['lessons']:
            offered[s] = label
        offered[data['shared'][0]] = 'ambiguous'
        offered[data['unknown'][0]] = 'unknown'
        shared.update(tokens(data['shared'][0]))
        for w in data['anchors']:
            if w in anchors or w not in ' '.join(data['seed']+data['lessons']).split():
                raise ValueError('invalid teaching anchor')
            anchors[w] = label
        reserve.extend((s, label, 'novel') for s in data['transfer'])
        for key in ('shared', 'unknown'):
            reserve.extend((s, None, key) for s in data[key][1:])
    if len(starts) != 9 or len(offered) != 36:
        raise ValueError('incomplete panel')
    for (a, _), (b, _) in permutations(starts[::3], 2):
        reserve.append((a+' '+b, None, 'mixed'))
    words = sorted(set().union(*(tokens(s) for s in offered)))
    senses = {w: anchors.get(w, 'ambiguous' if w in shared or
              len({y for s, y in offered.items() if w in tokens(s)}) > 1 else 'unknown')
              for w in words}
    known = {tokens(t) for t in offered} | {tokens(t) for t, _ in starts}
    unique = {tokens(s) for s, _, kind in reserve if kind != 'mixed'}
    if len(known) != 45 or len(unique) != 45 or known & unique:
        raise ValueError('overlapping teaching and test bags')
    return dict(seed=starts, offers=sorted(offered)), dict(scenes=offered, words=senses), dict(
        old=starts, reserve=reserve)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--panel', choices=('ek','next','probe'), default='ek')
    args = parser.parse_args()
    root = args.out
    root.mkdir(exist_ok=True)
    for name, view in zip(('pool', 'teacher', 'exam'), split(Path(__file__).parent, args.panel), strict=True):
        with (root/(name+'.json')).open('x') as out:
            json.dump(view, out, sort_keys=True)
