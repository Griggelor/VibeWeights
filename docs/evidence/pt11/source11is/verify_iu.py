"""Rebuild IU and check clock choices and masked results without project imports."""
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
hy = runpy.run_path(str(HERE.parent/'effort11hy/verify_hy.py'))
W, X, dot, wire, digest, ht = (hy[k] for k in ('W', 'X', 'dot', 'wire', 'digest', 'ht'))
BASE = (hy['OLD']/'ht.json').read_bytes()
ARMS = 'learned if error_ask error_replay hx no_ask no_replay free random late absent wrong'.split()
predict, bits = hy['gp']['predict'], ht['bits']


def solve(training):
    # Recover the two integer coefficient rows with exact rational arithmetic.
    rows = [x+[10**6*(a-b), 10**6*(h-b)] for _, _, stages, _, _ in training
            for x, _, _, (b, a, h) in stages]
    cols = list(zip(*rows, strict=True))
    m = [[Fraction(dot(u, v)+40000*(i == j)) for j, v in enumerate(cols)]
         for i, u in enumerate(cols[:24])]
    for k, pivot in enumerate(m):
        pivot[:] = [x/pivot[k] for x in pivot]
        for j, row in enumerate(m):
            if k != j:
                row[:] = [u-row[k]*v for u, v in zip(row, pivot, strict=True)]
    return [[round(r[j]) for r in m] for j in (24, 25)]


class Case:
    def __init__(self, seed, family, world, prep, beta, router):
        data, initial, sources, visited, rare = prep
        truth, streams, _ = hy['scenario'](seed, family, world, data, visited)
        self.prefix = [seed, family, world, W.index(rare)]
        self.exam = data[-1]
        self.truth = truth
        self.demand = data[3]
        self.stages, self.x, self.q, self.random, self.spare = {}, {}, {}, {}, {}

        def update(w, extra=()):
            return hy['bank'](initial[w], sources[w], streams[w]+extra, beta, router)

        self.update = update
        for w in W:
            result = update(w)
            self.stages[w] = result
            proj, bank = result[2][:2]
            free = sorted(set(range(512))-set(visited[w])-set(data[0][w]))
            Random(f'iu-{seed}-{w}').shuffle(free)
            self.spare[w] = iter(free[8:])
            self.random[w] = free[0]
            m = {i: dot(bank, X[i]) for i in free[:8]}
            k = min(m, key=lambda i: abs(m[i]))
            self.q[w] = k
            norm = max(1, sum(map(abs, bank)))
            self.x[w] = result[0]+[self.demand[w]*100//24, abs(m[k])*100//norm,
                                    sum(map(abs, m.values()))*100//8//norm,
                                    100*int((dot(proj, X[k]) < 0) != (m[k] < 0))]
        self.base = {w: self.stages[w][2][1] for w in W}
        self.actions = [self.stages[w][1] for w in W]

    def question(self, w, mode):
        k = self.random[w] if mode == 'random' else self.q[w]
        value = int(dot(self.truth[w], X[k]) < 0) ^ (mode == 'wrong')
        correct = int((dot(self.base[w], X[k]) < 0) == value)
        if mode in ('late', 'absent'):
            return self.base[w], k, -2 if mode == 'late' else -1
        return self.update(w, ((k, value),))[2][1], k, correct

    def teach(self):
        tasks = [(w, X[next(self.spare[w])]) for leave in W for _ in range(24-self.demand[leave])
                 for w in W if w != leave]
        gold = predict(self.truth, tasks)
        baseline = predict(self.base, tasks)
        feedback = [a == b for a, b in zip(baseline, gold, strict=True)]

        def jobs(predictions):
            return sum(predictions[k:k+3] == gold[k:k+3] for k in range(0, 72, 3))

        samples = []
        for j, w in enumerate(W):
            row, k, bit = self.question(w, 'clean')
            hx = self.stages[w][2][-1]
            totals = [jobs(baseline)]+[jobs(predict(self.base | {w: v}, tasks)) for v in (row, hx)]
            work = self.stages[w][3]
            samples.append([self.x[w], [j+1, k, bit, work], work, totals])
        return (self.prefix[0], self.actions, samples, f'{bits(baseline):018x}', f'{bits(feedback):018x}')

    def route(self, coef, arm):
        if arm == 'if':
            return 0
        if arm == 'hx':
            return 9
        if arm.startswith('error'):
            w = min(W, key=lambda w: (-self.x[w][9], w))
            return W.index(w)+(1 if arm == 'error_ask' else 5)
        options = [(dot(self.x[w], coef[j]), w, j) for j in (0, 1) for w in W
                   if arm != ('no_ask', 'no_replay')[j]]
        value, w, j = min(options, key=lambda t: (-t[0], t[1], t[2]))
        return 1+W.index(w)+4*j if value > (0 if arm == 'free' else 100000) else 0

    def model(self, code, arm, done=None):
        rows = self.base.copy()
        k = bit = -1
        work = 0
        if code == 9:
            # IN uses projection on activities not reached before expiry.
            for j, w in enumerate(sorted(W)):
                rows[w] = self.stages[w][2][0 if done is not None and j >= done else -1]
                work += self.stages[w][3]
        elif code and done != 0:
            w = W[(code-1) % 4]
            work = self.stages[w][3]
            if code <= 4:
                rows[w], k, bit = self.question(w, arm)
            else:
                rows[w] = self.stages[w][2][-1]
        forecast = predict(rows, self.exam)
        gold = predict(self.truth, self.exam)
        good = bits(a == b for a, b in zip(forecast, gold, strict=True))
        return [code, k, bit, work], format(good, '024x'), forecast


def verify_clock(coef, beta, router):
    raw = json.loads((HERE/'iu_clock.json').read_bytes())
    times = iter(raw['rows'])
    if (raw['schema'], raw['calibration'], raw['budget']) != (
            'vw-query-clock-1', digest(wire(coef)), 10**8):
        raise ValueError('different clock parameters')
    for seed in range(27168, 27180):
        family = hy['TYPES'][seed % 2]
        prep = ht['prepare'](seed, family)
        for world in hy['CASES']:
            case = Case(seed, family, world, prep, beta, router)
            for arm in Random(f'iu-clock-{seed}-{world}').sample(ARMS[:7], 7):
                row = next(times)
                cpu, code, tried, done, mask = row[3:]
                limit = 4 if code == 9 else int(code != 0)
                if (row[:3] != [seed, world, arm] or code != case.route(coef, arm)
                        or any(type(v) is not int for v in (cpu, code, tried, done))
                        or cpu <= 0 or not 0 <= done <= tried <= limit
                        or (cpu < 10**8 and done != limit) or tried-done > 1
                        or mask != case.model(code, arm, done)[1]):
                    raise ValueError('different clock decision or result')
    if next(times, None) is not None:
        raise ValueError('extra clock trial')


def verify():
    router = tuple(map(tuple, hy['hx']['regress'](json.loads(BASE))))
    beta = ht['coefficients']()
    training = []
    for i in range(27008, 27136):
        f = hy['TYPES'][i % 2]
        training.append(Case(i, f, hy['CASES'][i//2 % 8], ht['prepare'](i, f), beta, router).teach())
    coef = solve(training)
    rows, checks = [], []
    for f in hy['TYPES']:
        answers = []
        for seed in range(27136, 27168):
            prep = ht['prepare'](seed, f)
            for world in hy['CASES']:
                case = Case(seed, f, world, prep, beta, router)
                results = [case.model(case.route(coef, arm), arm) for arm in ARMS]
                receipts, masks, plans = zip(*results, strict=True)
                rows.append([*case.prefix, case.actions, receipts, masks])
                answers.append(plans)
        checks.append(digest(wire(answers)))
    expected = dict(schema='vw-query-1', published=0, base=digest(BASE), price=100000,
                    training=training, coefficients=coef, arms=ARMS, rows=rows, checks=checks)
    if wire(expected)+b'\n' != (HERE/'iu.json').read_bytes():
        raise ValueError('different IU experiment')
    verify_clock(coef, beta, router)


if __name__ == '__main__':
    verify()
    print('IU verified 128 classrooms, 512 comparisons, 672 timed outcomes')
