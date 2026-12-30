"""Recompute the activity regressions, payments and comparisons without project imports."""
from base64 import b64decode
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from random import Random
from zlib import decompress

FILE = Path(__file__).with_name('hv.json')
ARMS = 'joint flex nowait short equal matched local mean withdrawn'.split()
CONTROLS = ARMS[1:6]+['mean']


def check(ok, label):
    if not ok:
        raise ValueError(f'inconsistent HV {label}')


def price(group, window):
    return 1+(Random(f'hb-budget-{1100+group}').randrange(2)+window) % 2


def fit(rows):
    # Ridge with x scaled by 100. Solve the integer normal equations exactly.
    cols = list(zip(*(x+[100*y] for x, y in rows), strict=True))
    matrix = []
    for i, x in enumerate(cols[:12]):
        row = [sum(a*b for a, b in zip(x, y, strict=True)) for y in cols]
        row[i] += 320000
        matrix.append(list(map(Fraction, row)))
    for i, row in enumerate(matrix):
        row[:] = [x/row[i] for x in row]
        for j in range(i+1, 12):
            matrix[j] = [x-matrix[j][i]*y for x, y in zip(matrix[j], row, strict=True)]
    result = []
    for row in matrix[::-1]:
        result.insert(0, row[-1]-sum(x*y for x, y in zip(row[12-len(result):12], result, strict=True)))
    return list(map(round, result))


def training(doc):
    design = json.loads(decompress(b64decode(doc['design'], validate=True)))
    check(len(design) == len(doc['trials']) == 768, 'sample size')
    for j, mode in enumerate(('adaptive', 'short')):
        rows = [[], [], []]
        for k, (bids, trial) in enumerate(zip(design, doc['trials'], strict=True)):
            root, t, index, paid, draw, reward = trial
            check(root == 40816+6*(k//3) and t == 2*(k%3)+1 and paid == price(k//12, k%3), 'assignment')
            check(index == Random(f'hv-activity-{root}-{t-1}').randrange(4), 'activity')
            arms = 2+len(bids)
            check(arms in (3, 4) and draw == Random(f'hv-draw-{root}-{t-1}').randrange(arms), 'draw')
            check(type(reward) is int and -16 <= reward <= 24, 'reward')
            values = [0]*arms
            values[draw] = reward*arms*1000000
            priors = [0, 0]+[v for v, _ in bids]
            for a, b in ((1, 0), (2, 0), (3, 2)):
                if a < arms:
                    x = bids[max(0, a-2)][1][j]
                    check(len(x) == 12 and x[:2] == [100, 100*(paid-1)], 'design')
                    rows[a-1].append((x, values[a]-values[b]-priors[a]+priors[b]))
        check(list(map(fit, rows)) == doc['models'][mode], 'regression')


def group(totals, number, entry):
    cap, trace, labels = entry
    data = iter(b64decode(trace, validate=True))
    local = {a: Counter() for a in ARMS}
    check(cap == 4*sum(price(number, w) for w in range(3)), 'cap')
    for t in range(6):
        if not t % 2:
            spent, early = Counter(), {}
        for arm in ARMS[:7]:
            c = local[arm]
            for k in range(4):
                tag, hits, rare = next(data), next(data), next(data)
                kind, code = divmod(tag, 16)
                i, imported = code//2-1, code%2
                check(kind <= 4 and -1 <= i < 4 and (i == -1) == (kind == 0), 'plan')
                check(imported == (kind == 3) or kind == 4, 'import')
                check(rare <= 10 and rare <= hits <= 30+rare, 'answers')
                amount = (0, 1, 2, 1, 2)[kind]
                if arm == 'joint':
                    early['matched', t, k] = amount
                if arm == 'matched':
                    check(kind <= 2 and amount == early[arm, t, k], 'individual payment')
                if arm == 'local':
                    check(amount == 0, 'initial head')
                c.update(right=hits, rare=rare, paid=amount, imports=imported, skipped=int(kind == 0),
                         rejected=int(kind == 4 and not imported))
                c['late' if t % 2 else 'early'] += amount
                if amount:
                    c[f'buy_{i}'] += 1
                if not t % 2:
                    early[arm, k] = amount
                elif not early[arm, k]:
                    c['neither' if not kind else 'later_own' if kind <= 2 else 'later_source'] += 1
                owner = (arm, k if arm == 'equal' else None)
                spent[owner] += amount
                check(spent[owner] <= price(number, t//2)*(1 if arm == 'equal' else 4), 'window')
                if arm == 'joint':
                    for other in ARMS[-2:]:
                        own, sparse = next(data), next(data)
                        check(sparse <= 10 and sparse <= own <= 30+sparse, 'alternate head')
                        local[other].update(right=own, rare=sparse, paid=amount)
                if arm in ('joint', 'flex') and imported:
                    diff = hits-(own if arm == 'joint' else next(data))
                    c['same' if diff == 0 else 'better' if diff > 0 else 'worse'] += 1
                    c.update(lost=max(0, -diff), gained=max(0, diff))
    check(next(data, None) is None, 'trailing receipts')
    check(labels == [[c['right'], c['rare'], c['paid']] for c in local.values()], 'group totals')
    for arm in ARMS:
        totals[arm].update(local[arm])


def verify(doc):
    check(doc['schema'] == 'vw-lesson-1' and doc['arms'] == ARMS and not doc['development']
          and doc['published'] == 0, 'experiment')
    training(doc)
    heads = 48*24*9
    passed = True
    for name, offset in (('exam', 64), ('transfer', 88)):
        rows = doc['results'][name]
        groups = rows['groups']
        check(len(groups) == 24 and sum(g[0] for g in groups) == rows['cap'], 'groups')
        totals = {a: Counter() for a in ARMS}
        for g, entry in enumerate(groups):
            group(totals, offset+g, entry)
        check(totals == rows['totals'], 'totals')
        heads += totals['flex']['imports']
        ok = True
        for arm in CONTROLS:
            d = sorted(g[2][0][0]-g[2][ARMS.index(arm)][0] for g in groups)
            rare = totals['joint']['rare']-totals[arm]['rare']
            wins, losses = sum(x > 0 for x in d), sum(x < 0 for x in d)
            check(dict(net=sum(d), trimmed=sum(d[:-2]), wins=wins, losses=losses,
                       rare=rare) == rows['differences'][arm], 'comparison')
            if wins <= losses or rare < 0 or sum(d) <= 0 or arm == 'flex' and sum(d[:-2]) <= 0:
                ok = False
        check(rows['passed'] is ok, 'result')
        passed &= ok
    check(doc['heads'] == heads and doc['passed'] is passed, 'overall')
    return heads


if __name__ == '__main__':
    print('HV', verify(json.loads(FILE.read_bytes())), 'heads verified')
