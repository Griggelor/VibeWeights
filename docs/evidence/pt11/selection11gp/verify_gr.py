"""Independent prequential replay. All labels and paid replies originate at GF seed paths."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import runpy

ROOT = Path(__file__).resolve().parents[1]
gf = runpy.run_path(str(ROOT/'social11gf/verify_gf.py'))
wire, digest = gf['wire'], gf['digest']
PIN = 'c4b6639bc3f5efd7097b291524e91dbb7ae72fcf2d34857e730149eea9312edb'
ARMS = ('separate', 'frozen', 'cumulative', 'short', 'joint', 'unguarded', 'free')
VIEWS = ('stable', 'quality', 'demand', 'visibility', 'combined')


def initial():
    raw = (ROOT/'social11gf/advice11gf.json').read_bytes()
    if digest(raw) != gf['PIN']:
        raise ValueError('wrong calibration')
    return gf['estimate']([((tuple(c[0]), *c[1:]), *values)
                           for c, *values in json.loads(raw)['training']])


def probability(n):
    return (7+n['visible'])*1000//(8+n['all'])


def predicted(n, card, action, signal):
    votes, risk, frequent = card[:3]
    counts = [1+n[risk, votes, y] for y in (0, 1)]
    if signal:
        for i in range(2):
            counts[i] *= (n[risk, action, i, signal]+1)*(n[risk, action, 1-i, 'all']+3)
    return 1000*counts[1]//sum(counts), (n['u', frequent]+6)*1000//(n['n', frequent]+1), probability(n)


def learn(actual):
    known = [(c, a, r, valid, times) for c, a, r, valid, times in actual if valid is not None]
    counts = gf['estimate'](known)
    for k in (False, True):
        group = [n for c, a, r, valid, n in actual if c[2] == k]
        counts['u', k] = sum(group)
        counts['n', k] = len(group)
    counts['all'], counts['visible'] = len(actual), len(known)
    return counts


class Memory:
    def __init__(self, base, strategy):
        self.base, self.strategy = base, strategy
        self.completed = []
        self.losses = []
        self.errors = [0]*5
        self.total = Counter()

    def candidates(self):
        cumulative, recent = self.base.copy(), self.base.copy()
        for key, n in self.total.items():
            cumulative[key] += 4*n
        for row in self.completed[-4:]:
            for key, n in row.items():
                recent[key] += 32*n
        return [self.base, cumulative, recent]

    def current(self):
        models = self.candidates()
        names = ('frozen', 'cumulative', 'short')
        if self.strategy in names:
            index = names.index(self.strategy)
            return models[index], [index]*3
        def penalty(mode, signal):
            return sum(r[mode][signal] for r in self.losses[-4:])
        chosen = [min(range(3), key=lambda m: penalty(m, s)) for s in range(3)]
        if self.strategy == 'joint':
            chosen = [chosen[0]]*3
        elif self.strategy != 'unguarded' and probability(models[chosen[2]]) < 350:
            chosen[0] = int(penalty(1, 0) < penalty(0, 0))
        result = models[chosen[0]].copy()
        for label in ('u', 'n'):
            for hot in (False, True):
                result[label, hot] = models[chosen[1]][label, hot]
        return result, chosen

    def close(self, chosen, models, actual):
        losses = [[0, 0, 0] for _ in range(3)]
        for c, a, r, valid, uses in actual:
            for i, prediction in enumerate(models):
                p, n, v = predicted(prediction, c, a, r)
                if valid is not None:
                    losses[i][0] += (p-(1000 if valid else 0))**2
                losses[i][1] += (n-1000*uses)**2
                losses[i][2] += (v-(0 if valid is None else 1000))**2
        for d in range(3):
            self.errors[d] += losses[chosen[d]][d]
        self.losses.append(losses)
        batch = learn(actual)
        self.total.update(batch)
        self.completed.append(batch)
        self.errors[3] += batch['visible']
        self.errors[4] += batch['all']


def signals(model, cards, plan, replies):
    flags = []
    for c, a, r in zip(cards, plan, replies):
        before = model[c[1], c[0], True]+1 >= 4*(model[c[1], c[0], False]+1)
        after = gf['value'](model, c, a)[1][r] if a else before
        flags.append((before, after))
    return flags


def answers(cards, labels, plan, flags):
    return {(i, j) for i, (c, (y, n), a) in enumerate(zip(cards, labels, plan))
            for j in range(n) if y and flags[i][int(not (c[5] and a == 2 and j < n//2))]}


def replay(seed, view, prior, errors, periods):
    timing = Random(f'gr-switch-{seed}')
    begin = timing.randint(5, 8)
    end = begin+timing.randint(8, 11)
    agents = {a: Memory(prior, a) for a in ARMS}
    trace, backlog = [], []
    total = {a: [0]*12 for a in ARMS}
    for t in range(24):
        if t >= 2:
            for arm, args in backlog[t-2].items():
                agents[arm].close(*args)
        trigger = begin <= t < end
        shifted = trigger and view in ('quality', 'combined')
        reverse = trigger and view in ('demand', 'combined')
        fewer = trigger and view in ('visibility', 'combined')
        rng = Random(f'gr-data-{seed}-{t}')
        cards, replies, labels, visible = [], [], [], []
        for i in range(12):
            valid, hot = rng.random() < .84, bool(rng.randrange(2))
            uses = rng.randrange(7) + (6 if hot != reverse else 0)
            visible.append(rng.random() < (.15 if fewer else .875))
            c, r, *_ = gf['draw'](f'gr-{seed}-{t}-{i}', valid, hot, shifted)
            cards.append(c)
            replies.append(r)
            labels.append((valid, uses))
        plans, paid, flags, choices, pending, hits = {}, {}, {}, {}, {}, {}
        for arm, agent in agents.items():
            model, chosen = agent.current()
            choices[arm] = chosen
            plans[arm], paid[arm], _ = gf['simulate'](cards, labels, replies, model, arm)
            flags[arm] = signals(model, cards, plans[arm], paid[arm])
            actual = [(c, a, r, y if shown else None, n) for c, a, r, (y, n), shown in
                      zip(cards, plans[arm], paid[arm], labels, visible)]
            pending[arm] = chosen, agent.candidates(), actual
            hits[arm] = answers(cards, labels, plans[arm], flags[arm])
        for a in ARMS:
            row = gf['tally'](cards, labels, plans[a], paid[a], flags[a])
            row += [len(hits[a]-hits['frozen']), len(hits['frozen']-hits[a])]
            total[a] = [x+y for x, y in zip(total[a], row)]
        trace.append((plans, paid, flags, choices))
        backlog.append(pending)
        phase = 'change' if trigger else 'before' if t < begin else 'after'
        for j, k in enumerate(choices['separate']):
            periods[phase][j][k] += 1
    for a in ARMS:
        errors[a] = [x+y for x, y in zip(errors[a], agents[a].errors)]
    return [seed, begin, end, total, digest(wire(trace))]


def diagnostics():
    return ({a: [0]*5 for a in ARMS}, {s: [[0]*3 for _ in range(3)] for s in ('before', 'change', 'after')})


def verify():
    raw = Path(__file__).with_name('signals11gr.json').read_bytes()
    prior = initial()
    reports = {}
    for view in VIEWS:
        errors, modes_ = diagnostics()
        rows = [replay(s, view, prior, errors, modes_) for s in range(1232, 1256)]
        reports[view] = dict(rows=rows, errors=errors, modes=modes_,
                             summary=gf['summary']([r[3] for r in rows], ARMS))
    result = dict(schema='vw-gr-1', published=0, calibration=gf['PIN'], reports=reports,
                  fields=gf['FIELDS']+('new_vs_frozen', 'lost_vs_frozen'),
                  passed=all(v['summary']['passed'] for v in reports.values()))
    if digest(raw) != PIN or wire(result)+b'\n' != raw:
        raise ValueError('inconsistent GR evidence')
    print('GR matched 241920 choices, three predictive score streams and paired applications')


if __name__ == '__main__':
    verify()
