"""Private archive recall on return. No live state changes or new teacher calls."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
from pathlib import Path
import re

from trial_transfer11o import COHORTS, Course, digest, encode, items, lineage, require
from vibeweights.recall11o import outputs, recall

ROOT = Path(__file__).resolve().parents[1]


def signature(text):
    numbers = tuple(map(int, re.findall(r'\d+', text)))
    return numbers[:2]+numbers[-1:] if 'Lieferplan' in text else numbers


def new_cases(previous, old):
    blocked = {signature(text) for text, *_ in old}
    fresh = []
    for family in range(4):
        quotas = [16]*4
        for row in items(previous, family, 'exam', 384):
            text, a, b = row
            key = signature(text)
            if key not in blocked and quotas[2*a+b]:
                blocked.add(key)
                fresh.append(row)
                quotas[2*a+b] -= 1
        require(not any(quotas), 'incomplete new examination')
    return fresh


def score(pupil, choices, data):
    totals = {k: 0 for k in choices}
    needed = [set(indices) for indices in zip(*choices.values())]
    for text, a, b in data:
        votes = outputs(pupil, text, all_rules=needed)
        for k, (i, j) in choices.items():
            totals[k] += (votes[0][i], votes[1][j]) == (a, b)
    return totals


def run(row, folder, parents=None, records=None):
    seed = row['seed']
    previous = 1701+(seed-1801) % 20
    base, ancestor, active, end = lineage(previous, parents, records)
    saved = active.save()
    expected = row['phases'][-1]
    normal = (folder/f'{seed}-3-normal.json').read_text(encoding='utf-8')
    live = Course.restore(ancestor, active, row['stream'], normal, expected['receipt'])
    support = [r for f in range(4) for r in items(previous, f, 'school', 250)[:8]]
    choices, costs = recall(live.pupil, active, support)
    old = [r for f in range(4) for r in items(previous, f, 'exam', 64)]
    fresh = new_cases(previous, old)
    scores = score(live.pupil, choices, old)
    require(scores['current'] == expected['past']['combined']['joint'], 'changed baseline')
    new = score(live.pupil, choices, fresh)
    require(active.save() == saved and live.save()[1] == expected['receipt'] and
            digest(base) == ancestor.pupil.base, 'changed live course')
    return dict(seed=seed, receipt=expected['receipt'], support=digest(support), exam=digest(fresh),
                choices=choices, costs=costs, old=scores, fresh=new)


def report(rows):
    require([r['seed'] for r in rows] == [s for c in COHORTS for s in c], 'incomplete returns')
    comparisons = {}
    for control in ('current', 'entry', 'restricted'):
        groups = []
        for group in COHORTS:
            ds = [row['fresh']['recall']-row['fresh'][control] for row in rows if row['seed'] in group]
            wins = sum(d > 0 for d in ds)
            groups.append(dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9))
        comparisons[control] = groups
    return dict(protocol='pt11o-return-v1', rows=rows, comparisons=comparisons)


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
