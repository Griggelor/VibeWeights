"""Measure live cache misses during delayed correction against a clean oracle."""
import argparse
from collections import Counter
from pathlib import Path

import numpy as np

import choice11ed as ed
from vibeweights.replay11ed2 import POLICIES, Repair
from vibeweights.triad11du import ORDERS, target


BUDGETS = (0, 1, 2, 4, 8, 11)


def trial(data, offers, school, policy, seed):
    faulty, actual = ed.teach_run(data, school, offers, seed, policy, True)
    early = list(faulty)[6]
    repair = Repair(offers, policy, faulty, early, actual[early], margin=ed.du.MARGIN)
    calls, stops = [], []

    def teach(i):
        if i in faulty or i in calls or repair.pending != i:
            raise ArithmeticError('unexpected teacher access')
        calls.append(i)
        return ORDERS.index(tuple(np.argsort(target(*data[i]))))

    for limit in BUDGETS:
        head = repair.advance(limit - len(calls), teach)
        if len(calls) != repair.used or len(calls) > limit:
            raise ArithmeticError('incorrect query accounting')
        if head is not None:
            break
        if len(calls) != limit or repair.pending is None:
            raise ArithmeticError('premature stop')
        stops.append((repair.path, repair.pending))
    if head is None:
        raise ArithmeticError('eleven new answers must suffice')

    # The independent reference and scoring labels enter only after completion.
    clean, _ = ed.teach_run(data, school, offers, seed, policy, False)
    order = tuple(clean)
    reference = ed.fit(data, clean)
    if (repair.path != order or calls != [i for i in order if i not in faulty]
            or head.pack() != reference.pack()
            or any(path != order[:len(path)] or pending != order[len(path)]
                   or pending in faulty for path, pending in stops)):
        raise ArithmeticError('trajectory, cache miss or head differs from clean run')
    return len(calls), head, ed.fit(data, actual)


def summarize(runs, frames, gold):
    need, repaired, corrected = zip(*runs, strict=True)
    stats = []
    for heads in (repaired, corrected):
        stats.append([ed.score([h.predict(f) for f in frames], gold) for h in heads])
    clean, only = stats
    diff = [b['cost'] - a['cost'] for a, b in zip(clean, only, strict=True)]
    return dict(extra=list(need), total=sum(need), histogram=dict(sorted(Counter(need).items())),
                completed={str(k): sum(x <= k for x in need) for k in BUDGETS},
                clean_cost=sum(r['cost'] for r in clean), corrected_cost=sum(r['cost'] for r in only),
                clean_wrong=sum(r['wrong'] for r in clean), corrected_wrong=sum(r['wrong'] for r in only),
                corrected_delta=diff, worse=sum(d > 0 for d in diff), equal=diff.count(0),
                better=sum(d < 0 for d in diff))


def study():
    data = ed.du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    school = ed.ActionSchool(offers, ed.du.MARGIN)
    runs = {p: [trial(data, offers, school, p, seed) for seed in ed.dv.SEEDS] for p in POLICIES}
    frames, gold = ed.normalize_cases(ed.fresh(), 24)
    return dict(schema='vw-ed2-1', seeds=list(ed.dv.SEEDS), budget=[6, 12], corrected_position=7,
                forms=len(frames), verified=sum(map(len, runs.values())),
                arms={p: summarize(rows, frames, gold) for p, rows in runs.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ed.du.lab.emit(args.out/'recovery.json', study(), args.stage == 'replay')
