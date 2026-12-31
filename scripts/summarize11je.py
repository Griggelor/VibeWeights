"""Descriptive paired counts. Repeated tasks are never independent samples."""
from collections import defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/judge11jc'


def score(word):
    n, clean, known, choices, success = word
    hits = [(n-(clean ^ b).bit_count()) for b in choices]
    lost = [((~(clean ^ b)) & ~known & ((1<<n)-1)).bit_count() for b in choices]
    return (n, known.bit_count(), *hits, *[b.bit_count() for b in success], *lost)


def total(rows):
    return tuple(map(sum, zip(*rows, strict=True)))


def counts(rows):
    n, known, *items = total(rows)
    return dict(n=n, known=known, clean=items[:4], reported=items[4:8], missing=items[8:])


def delta(b, a):
    return tuple(x-y for x, y in zip(b, a, strict=True))


def wins(margins):
    return dict(delta=sum(margins), wins=sum(v>0 for v in margins),
                losses=sum(v<0 for v in margins), ties=margins.count(0))


def panel(groups, worlds):
    indices = defaultdict(list)
    byseed = defaultdict(lambda: defaultdict(list))
    cells, costs, pending, storage = [], [], 0, 0
    for cell, records in groups:
        rows = []
        for seed, words, work, _, opened, size in records:
            vectors = [score(w) for w in words]
            rows.append(total(vectors))
            for word, vector in zip(words, vectors, strict=True):
                for key in ('all', worlds[seed%8], 'rare' if word[0] == 8 else 'ordinary',
                            'blocks' if cell[2] else 'immediate', 'foreign' if cell[1] else 'matching',
                            f'width{cell[0]}', f'first{cell[3]}', f'second{cell[4]}'):
                    indices[key].append(vector)
            for column in (3, 4):
                byseed[seed][column,cell[column]].append(rows[-1][2:6])
            costs.append(work)
            pending += opened
            storage += size
        paired = [wins([v[5]-v[k] for v in rows]) for k in range(2, 5)]
        passed = all(d['delta'] > 0 and d['wins'] > d['losses'] for d in paired)
        cells.append(dict(cell=cell, passed=passed, comparisons=paired, **counts(rows)))
    timing = {}
    for key, column, early, late in (('first', 3, 1, 3), ('second', 4, 0, 2)):
        changes = [delta(total(d[column, late]), total(d[column, early])) for d in byseed.values()]
        timing[key] = [wins(list(values)) for values in zip(*changes, strict=True)]
    return dict(cells=cells, passed=sum(c['passed'] for c in cells),
                groups={k: counts(v) for k, v in indices.items()},
                time_effects=timing, work=total(costs), outstanding=pending, checkpoint_bytes=storage)


def report(source):
    panels = [panel(groups, source['worlds']) for groups in source['panels']]
    confirmed = [a['cell'] for a, b in zip(*(p['cells'] for p in panels), strict=True)
                 if a['passed'] and b['passed']]
    return dict(schema='vw-online-summary-1', published=0, arms=source['arms'],
                work_names=['closed','known','suffix','if_steps','if_reset','gate_steps','gate_reset'],
                panels=panels, confirmed=confirmed)


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(json.dumps(report(json.loads((HERE/'je.json').read_bytes())), separators=(',', ':'), sort_keys=True))
