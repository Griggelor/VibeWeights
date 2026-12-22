"""Disambiguate candidate routes on three observationally equivalent training worlds."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from functools import partial
import json
from pathlib import Path
from random import Random

from trial_transfer11o import (COHORTS, Course, digest, encode, items, lineage, require,
                               retention, training, read, execute)
from vibeweights.questions11o import probe

ROOT = Path(__file__).resolve().parents[1]
WORLDS = ('current', 'initial', 'previous')
METHODS = ('prior', 'active', 'random')


def truth(episode, world):
    """Teacher implementation independent of the induced program."""
    initial, actions, goal = episode
    values = initial.copy()
    last = None
    for j, (src, dst, gate, sign, size) in enumerate(actions):
        signal = last if world == 'previous' and j else values[src]
        base = values[dst] if world == 'current' else initial[dst]
        if not j:
            first = int(signal >= gate)
        last = base + (sign*size if signal >= gate else 0)
        values[dst] = last
    return int(last >= goal), first


def episodes(seed, *, offers):
    rng = Random(f'pt11o-extra/{seed}/{offers}')
    result = []
    offset = 60 if offers else 80
    for j in range(64 if offers else 128):
        names = rng.sample(['A', 'B', 'C'], 3)
        initial = {k: rng.randint(offset, offset+8) for k in names}
        if offers:
            path = [(0, 1), (2, 1) if j % 2 else (2, 0)]
        else:
            path = [rng.sample(range(3), 2) for _ in range(4)]
        actions = []
        for u, v in path:
            src, dst = names[u], names[v]
            actions.append((src, dst, initial[src]+rng.randint(-5, 5),
                            rng.choice([-1, 1]), rng.randint(1, 7)))
        result.append((initial, actions, initial[dst]+rng.randint(-5, 5)))
    require(len({digest(x) for x in result}) == len(result), 'repeated probe')
    return result


def compare(routes, seed):
    offered = episodes(seed, offers=True)
    order = list(range(len(offered)))
    Random(f'order/{seed}').shuffle(order)
    choices = {}
    for w in WORLDS:
        choices[w] = {}
        for method in METHODS:
            paid = set()
            def answer(i):
                require(i not in paid and len(paid) < 2, 'extra answer')
                paid.add(i)
                return truth(offered[i], w)
            n = 0 if method == 'prior' else 2
            decision = probe(routes, offered, answer, order, active=method == 'active', count=n)
            require(len(paid) == n, 'wrong answer count')
            choices[w][method] = decision
    tests = episodes(seed, offers=False)
    targets = {w: [truth(x, w) for x in tests] for w in WORLDS}
    differs = [len(set(v)) > 1 for v in zip(*targets.values())]
    for w in WORLDS:
        for record in choices[w].values():
            ok = [execute(routes.model, x, record['selected']) == y
                  for x, y in zip(tests, targets[w], strict=True)]
            record.update(joint=sum(ok), distinct=sum(a and b for a, b in zip(ok, differs)))
    return dict(choices=choices, distinct=sum(differs), exam=digest(tests), offers=digest(offered))


def crossing(before, after, data):
    """Never carry the crossed states into the original path."""
    result = {}
    for name, heads, archive in [('old', before, before), ('new', after, after),
                                 ('heads_only', after, before), ('search_only', before, after)]:
        clone = deepcopy(before)
        clone.heads = deepcopy(heads.heads)
        clone.methods = deepcopy(archive.methods)
        result[name] = sum(retention(clone, data)['combined'])
    return result


def run(row, folder, parents=None, records=None):
    seed = row['seed']
    previous = 1701+(seed-1801) % 20
    base, ancestor, active, end = lineage(previous, parents, records)
    saved = active.save()
    expected = row['phases'][-1]
    path = folder/f'{seed}-3-normal.json'
    live = Course.restore(ancestor, active, row['stream'], path.read_text(encoding='utf-8'),
                          expected['receipt'])
    require(live.open.leaders == [3, 10, 12], 'unexpected initial tie')
    for phase in training(seed, active.meanings):
        for text, a, b in phase:
            case = read(text, active.meanings)
            require(all(truth(case, w) == (a, b) for w in WORLDS), 'world differs before probes')
    out = compare(live.open, seed)
    past = [r for f in range(4) for r in items(previous, f, 'exam', 64)]
    cross = crossing(active, live.pupil, past)
    require(cross['old'] == row['initial']['combined'] and
            cross['new'] == expected['past']['combined']['joint'], 'invalid crossed controls')
    require(active.save() == saved and live.save()[1] == expected['receipt'] and
            digest(base) == ancestor.pupil.base, 'changed live course')
    return dict(seed=seed, receipt=expected['receipt'], crossed=cross, **out)


def report(rows):
    require([r['seed'] for r in rows] == [s for c in COHORTS for s in c], 'incomplete probes')
    comparisons = {}
    for control in ('prior', 'random'):
        groups = []
        for group in COHORTS:
            ds = [sum(w['active']['joint']-w[control]['joint'] for w in row['choices'].values())
                  for row in rows if row['seed'] in group]
            wins = sum(d > 0 for d in ds)
            groups.append(dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9))
        comparisons[control] = groups
    return dict(protocol='pt11o-probes-v1', rows=rows, comparisons=comparisons,
                expected_routes=dict(current=3, initial=12, previous=10))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--parents', type=Path)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    evidence = ROOT/'docs/evidence/pt11/transfer11o.json'
    inputs = json.loads(evidence.read_text(encoding='utf-8'))['rows']
    job = partial(run, folder=args.folder, parents=args.parents, records=args.records)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        print(encode(report(list(pool.map(job, inputs)))))
