"""Rebuild all paid paths from FT roots and archived GS/GG2 weights."""
from base64 import b64encode
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import runpy
from zlib import compress

HERE = Path(__file__).resolve().parent
jf = runpy.run_path(str(HERE.parent/'judge11jc/verify_jf_displacement.py'))
hw, ia, iw, raw = (jf[k] for k in ('hw', 'ia', 'iw', 'raw'))
ARMS = dict(train=['random', 'flex'], check=['flex', 'hold'], test='learned flex hold price pool late'.split())
UNIT = 10**6


def predict(x, curves):
    def value(curve):
        avg, row = curve
        return avg+ia['nearest'](sum(a*b for a, b in zip(row, x, strict=True)), 100)
    if not curves:
        return Fraction(), Fraction()
    e, l, eh, lh = map(value, curves)
    return Fraction(eh-e, UNIT), Fraction(lh-l, UNIT)


def fit(rows):
    # The independent IA reader solves the ridge problem over fractions.
    _, baseline = jf['fit']([r[1:] for r in rows])
    coefficients = []
    for arm in (0, 1):
        for phase in (3, 4):
            group = [(r[0], r[phase]) for r in rows if r[2] == arm]
            if not group:
                return [], baseline
            avg = round(Fraction(sum(y for _, y in group)*UNIT, len(group)))
            centered = [(x, Fraction(avg, UNIT), y) for x, y in group]
            coefficients.append([avg, ia['fit'](centered)])
    return coefficients, baseline


def classroom(g, split, model, actions):
    roots = [75000+24*g+6*k for k in range(4)]
    first = []
    for root in roots:
        tasks = Random(f'gk-gap-{root}').sample(hw['WORDS'], 4)[1:]*2
        intro = [hw['lesson'](root, w, j//3, hw['need'](root, w)) for j, w in enumerate(tasks)]
        first.append((intro, [None, None]))
    start = Random(f'hb-budget-{7000+g}').randrange(2)
    arms = ARMS[split]
    students = {a: deepcopy(first) for a in arms}
    counts = {a: Counter(intro=sum(len(s[0]) for s in first)) for a in arms}
    trace, learn, paired = [], [], []
    for i in range(3):
        cap = 2+((start+i) % 2)
        coin = Random(f'jl-assign-{g}-{i}').randrange(2)
        batch, outcomes = [], []
        for a in arms:
            c = counts[a]
            c.update(cap=cap)
            left, visits, periods = cap, [], []
            for t in (2*i, 2*i+1):
                menus, states = zip(*(hw['terms'](14000+4*g+k, root, t, students[a][k][0])
                                      for k, root in enumerate(roots)), strict=True)
                rates = [[(cost, bid) for bid, cost, kind, _ in menu if kind] for menu in menus]
                slots = ia['order'](rates, left)
                if not t % 2:
                    x = ia['features'](rates, cap)
                    alt = ia['order'](rates, cap-1)
                    changed = alt != slots
                    if split == 'test':
                        curves, ref = model
                        early, late = predict(x, curves)
                        rule = dict(flex=False, hold=True, learned=early+late > 0, late=late > 0,
                                    price=sum(ref[cap]) > 0, pool=sum(ref[0]) > 0)[a]
                    else:
                        rule = coin if a == 'random' else a == 'hold'
                    hold = int(changed and rule)
                    c.update(opportunity=int(changed), different=hold, held=hold)
                    if hold:
                        slots = alt
                period = []
                for k, slot in enumerate(slots):
                    root, state = roots[k], states[k]
                    r = hw['settle'](root, t, state, slot, menus[k][slot], *students[a][k])
                    view, visible = iw['application'](r['active'], root, t, *state[:3])
                    jf['equal']([visible, view[0], sum(map(int, view[1]))],
                                [sum(r['counts']), r['actions'], r['right']], 'FT world')
                    paid = r['charge'][2]
                    left -= paid
                    if left < (0 if t % 2 else hold):
                        raise ValueError('FT budget exceeded')
                    c.update(visible=visible, uses=len(view[1]))
                    ia['account'](view, paid, t, state[1], {}, actions, c)
                    period.append([slot, r['charge'], r['active'], visible, view])
                periods.append(period)
                visits.append(sum(r[3] for r in period))
            c.update(unspent=left)
            if a == 'random' and changed:
                learn.append([x, cap, coin, *visits])
            outcomes.append(visits)
            batch.append([x, hold, *periods])
        trace.append([cap, coin, batch])
        if split == 'check':
            if changed:
                paired.append([x, cap, [v-u for u, v in zip(*outcomes, strict=True)]])
            else:
                jf['equal'](batch[0], batch[1], 'unchanged order')
            students = {a: deepcopy(students[arms[coin]]) for a in arms}
    return trace, counts, learn, paired


def validation(model, rows):
    curves, ref = model
    report = {}
    for cap in (0, 2, 3):
        data = [(x, k, y) for x, k, y in rows if not cap or k == cap]
        sse = {}
        for arm in ('learned', 'zero', 'pool', 'price'):
            loss = [0, 0, 0]
            for x, k, y in data:
                forecast = dict(learned=predict(x, curves), zero=[0, 0], pool=ref[0], price=ref[k])[arm]
                for j, (a, b) in enumerate(zip([*forecast, sum(forecast)], [*y, sum(y)], strict=True)):
                    loss[j] += (a-b)**2
            sse[arm] = list(map(jf['ratio'], loss))
        values = [Fraction(*v[-1]) for v in sse.values()]
        report[str(cap)] = dict(n=len(data), sse=sse, passed=bool(data and values[0] < min(values[1:])))
    return report


def rebuild():
    totals, actions, model, traces = {}, [], None, {}
    ds = {a: [] for a in ARMS['test'][1:]+['full']}
    for split, groups in zip(ARMS, (range(48), range(48, 64), range(64, 88)), strict=True):
        totals[split] = {a: Counter() for a in ARMS[split]}
        train, check, trace = [], [], []
        for g in groups:
            expected, counts, learn, validation_rows = classroom(g, split, model, actions)
            trace.append(expected)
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
        traces[split] = b64encode(compress(raw(trace), 9)).decode()
        if split == 'train':
            model = fit(train)
        if split == 'check':
            calibration = validation(model, check)
    differences = {k: jf['compare'](v) for k, v in ds.items()}
    return dict(schema='vw-reserve-jl-1', published=0, arms=ARMS, totals=totals, traces=traces,
                curves=model[0], reference={str(k): list(map(jf['ratio'], v)) for k, v in model[1].items()},
                differences=differences, calibration=calibration, heads=len(actions),
                isolated=iw['digest'](raw(actions)),
                passed=all(d['passed'] for d in differences.values()) and calibration['0']['passed'])


def verify():
    expected = rebuild()
    data = (HERE/'jl_reserve.json').read_bytes()
    if raw(expected)+b'\n' != data:
        actual = json.loads(data)
        raise ValueError('JL reserve differs in '+str([k for k in expected if raw(expected[k]) != raw(actual[k])]))
    return expected


if __name__ == '__main__':
    print('JL reserve verified', verify()['heads'], 'heads')
