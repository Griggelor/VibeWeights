"""Reconstruct FT sessions from roots with the independent IW/HW readers."""
from base64 import b64decode
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import runpy
from zlib import decompress

HERE = Path(__file__).resolve().parent
iw = runpy.run_path(str(HERE.parent/'source11is/verify_iw.py'))
hw, ia, raw = iw['hw'], iw['ia'], iw['raw']
ARMS = dict(train=['random', 'flex'], check=['flex', 'hold'], test='price flex hold pool late'.split())


def equal(x, y, field):
    if raw(x) != raw(y):
        raise ValueError(f'JF mismatch in {field}')


def classroom(g, split, model, actions):
    roster = [(12000+4*g+k, 68000+24*g+6*k) for k in range(4)]
    first = []
    for _, root in roster:
        tasks = Random(f'gk-gap-{root}').sample(hw['WORDS'], 4)[1:]*2
        intro = [hw['lesson'](root, w, j//3, hw['need'](root, w)) for j, w in enumerate(tasks)]
        first.append((intro, [None, None]))
    start = Random(f'hb-budget-{5000+g}').randrange(2)
    arms = ARMS[split]
    students = {a: deepcopy(first) for a in arms}
    counts = {a: Counter(intro=sum(len(s[0]) for s in first)) for a in arms}
    trace, learn, paired = [], [], []
    for i in range(3):
        cap = 2+((start+i) % 2)
        coin = Random(f'jf-assign-{g}-{i}').randrange(2)
        batch, outcomes = [], []
        for a in arms:
            if split == 'test':
                hold = dict(flex=False, hold=True, price=sum(model[cap]) > 0,
                            pool=sum(model[0]) > 0, late=model[cap][1] > 0)[a]
            else:
                hold = coin if a == 'random' else int(a == 'hold')
            c = counts[a]
            c.update(cap=cap, held=int(hold))
            left, visits, periods = cap, [], []
            for t in (2*i, 2*i+1):
                menus, states = zip(*(hw['terms'](n, root, t, s[0])
                                      for (n, root), s in zip(roster, students[a], strict=True)), strict=True)
                rates = [[(cost, bid) for bid, cost, kind, _ in menu if kind] for menu in menus]
                slots = ia['order'](rates, left)
                if not t % 2:
                    alt = ia['order'](rates, cap-1)
                    changed = alt != slots
                    c.update(opportunity=int(changed), different=int(hold and changed))
                    if hold:
                        slots = alt
                period = []
                for k, slot in enumerate(slots):
                    root, state = roster[k][1], states[k]
                    r = hw['settle'](root, t, state, slot, menus[k][slot], *students[a][k])
                    view, visible = iw['application'](r['active'], root, t, *state[:3])
                    equal([visible, view[0], sum(map(int, view[1]))],
                          [sum(r['counts']), r['actions'], r['right']], 'FT world')
                    paid = r['charge'][2]
                    left -= paid
                    if left < 0:
                        raise ValueError('FT budget exceeded')
                    c.update(visible=visible, uses=len(view[1]))
                    ia['account'](view, paid, t, state[1], {}, actions, c)
                    period.append([slot, r['charge'], r['active'], visible, view])
                periods.append(period)
                visits.append(sum(r[3] for r in period))
            c.update(unspent=left)
            if a == 'random' and changed:
                learn.append([cap, coin, *visits])
            outcomes.append(sum(visits))
            batch.append(periods)
        trace.append([cap, coin, batch])
        if split == 'check':
            if changed:
                paired.append([cap, outcomes[1]-outcomes[0]])
            else:
                equal(batch[0], batch[1], 'unchanged order')
            students = {a: deepcopy(students[arms[coin]]) for a in arms}
    return trace, counts, learn, paired


def fit(rows):
    samples, model = [], {}
    for cap in (2, 3, 0):
        means = []
        for i in (0, 1):
            pairs = [(x, y) for c, h, x, y in rows if (not cap or c == cap) and h == i]
            sums = [sum(col) for col in zip(*pairs, strict=True)] if pairs else [0, 0]
            if cap:
                samples.append([cap, i, len(pairs), *sums])
            means.append([Fraction(total, len(pairs)) for total in sums] if pairs else None)
        model[cap] = ([y-x for x, y in zip(*means, strict=True)] if all(means) else [0, 0])
    return samples, model


def ratio(x):
    return [x.numerator, x.denominator]


def validation(model, rows):
    result = {}
    for cap in (0, 2, 3):
        n = 0
        loss = dict(price=0, pool=0, zero=0)
        for c, delta in rows:
            if cap and cap != c:
                continue
            n += 1
            loss['price'] += (delta-sum(model[c]))**2
            loss['pool'] += (delta-sum(model[0]))**2
            loss['zero'] += delta**2
        result[str(cap)] = dict(n=n, sse={k: ratio(v) for k, v in loss.items()},
                                passed=bool(n and loss['price'] < min(loss['pool'], loss['zero'])))
    return result


def compare(deltas):
    right, rare, paid = zip(*deltas, strict=True)
    total = sum(right)
    trimmed = total-sum(sorted(right, reverse=True)[:2])
    w, l = sum(d > 0 for d in right), sum(d < 0 for d in right)
    return dict(net=total, rare=sum(rare), paid=sum(paid), wins=w, losses=l, trimmed=trimmed,
                passed=trimmed > 0 and w > l and sum(rare) >= 0 and sum(paid) <= 0)


def verify():
    filename = HERE/'jf_displacement.json'
    data = json.loads(filename.read_bytes())
    totals, actions, model = {}, [], None
    ds = {a: [] for a in ARMS['test'][1:]+['full']}
    for split, groups in zip(ARMS, (range(48), range(48, 64), range(64, 88)), strict=True):
        trace = json.loads(decompress(b64decode(data['traces'][split], validate=True)))
        totals[split] = {a: Counter() for a in ARMS[split]}
        train, check = [], []
        for g, batch in zip(groups, trace, strict=True):
            expected, counts, learn, validation_rows = classroom(g, split, model, actions)
            equal(batch, expected, f'FT group {g}')
            for a, c in counts.items():
                totals[split][a].update(c)
            train.extend(learn)
            check.extend(validation_rows)
            if split != 'check':
                primary = counts[ARMS[split][0]]
                for a in ARMS[split][1:]:
                    delta = [primary[k]-counts[a][k] for k in ('right', 'rare', 'paid')]
                    if a == 'flex':
                        ds['full'].append(delta)
                    if split == 'test':
                        ds[a].append(delta)
        if split == 'train':
            samples, model = fit(train)
        if split == 'check':
            calibration = validation(model, check)
    differences = {k: compare(v) for k, v in ds.items()}
    expected = dict(schema='vw-displacement-jf-1', published=0, arms=ARMS, totals=totals, traces=data['traces'],
                    samples=samples, model={str(k): list(map(ratio, v)) for k, v in model.items()},
                    differences=differences, calibration=calibration, heads=len(actions),
                    isolated=iw['digest'](raw(actions)),
                    passed=all(d['passed'] for d in differences.values()) and calibration['0']['passed'])
    equal(sorted(data['traces']), sorted(ARMS), 'FT cohorts')
    if raw(expected)+b'\n' != filename.read_bytes():
        raise ValueError('JF displacement totals differ')


if __name__ == '__main__':
    verify()
    print('JF displacement verified 88 groups, 5952 heads')
