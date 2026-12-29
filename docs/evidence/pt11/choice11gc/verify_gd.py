"""Reconstruct GD without the project or NumPy, solving ridge in rational arithmetic."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from random import Random

WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
TIMES = ('heute', 'morgen')
HINTS = [t+' '+w for w in WORDS for t in TIMES]
ACTIONS = ('geprueft', 'freigegeben')
WORLDS = ('stable', 'varying')
ARMS = ('word', 'table', 'activity', 'blend', 'vote', 'weight', 'count', 'learned')
UNIT = 10**6
MODEL = 'afa31d22a0dc5689294404f7dd00598d4be3cc5f3a424b007f00c42e6243cee1'
REPORT = '7c19943664d0bc19000d203613b0b1ef9519e3ca2e082cf43857b9c057ef390c'


def wire(x):
    return json.dumps(x, separators=(',', ':'), sort_keys=True, allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def design(seed):
    rng = Random(f'gd-history-{seed}')
    activity = rng.sample(WORDS, 4)
    cover = rng.sample([0, 1, 2, 4], 4)
    bias = [rng.randrange(2) for _ in WORDS]
    hints = []
    for allocation in ('0012', '00011123', '000001111223'):
        indices = list(map(int, allocation))
        rng.shuffle(indices)
        for i in indices:
            w = activity[i]
            k = WORDS.index(w)
            t = bias[k] if rng.randrange(8) >= cover[k] else 1-bias[k]
            hints.append(w+' '+TIMES[t])
    return hints


def examples(seed, world, test):
    rng = Random(f'gd-needs-{seed}')
    today = [rng.randrange(2) for _ in WORDS]
    tomorrow = today if world == 'stable' else [n ^ rng.randrange(2) for n in today]
    scenes = Random(f'gd-scenes-{seed}-{test}')
    paid = Random(f'gd-paid-{seed}-{test}')
    for hint in (HINTS if test else design(seed)):
        word = next(w for w in hint.split() if w in WORDS)
        hot = (today if 'heute' in hint else tomorrow)[WORDS.index(word)]
        if scenes.randrange(8) == 0:
            hot = 1-hot
        rewards = [0 if scenes.randrange(4) == 0 else (3 if i == hot else 1) for i in range(2)]
        yield hint, paid.randrange(2), rewards


def history(seed, world):
    return [(h, ACTIONS[j], r[j]) for h, j, r in examples(seed, world, False)]


def describe(lessons, hint):
    word, time = sorted(hint.split(), key=lambda w: w in TIMES)
    by_word, by_pair, time_sum = [], [], 0
    for context, action, reward in lessons:
        a = ACTIONS.index(action)
        if time in context.split():
            time_sum += (-1)**a*reward
        if word in context.split():
            by_word.append((a, reward))
            if time in context.split():
                by_pair.append((a, reward))

    def stats(group):
        a, b = ([r for j, r in group if j == i] or [0] for i in range(2))
        d = F(sum(a), len(a))-F(sum(b), len(b))
        votes = [(-1)**(j+(r == 1)) for j, r in group if r]
        v, m = sum(votes), len(votes)
        p = F(v, m or 1)
        return sum(a)-sum(b), m, [d, v, p, p-p**3, F(v, m+1)]

    n, m = len(by_word), len(by_pair)
    w, relevant, x = stats(by_word)
    z, known, y = stats(by_pair)
    vector = [w, (w > 0)-(w < 0), F(w, 1+abs(w)), F(w, n or 1), F(w, n+2),
              *x, *y, F(z, 1+m), z, F(x[1], 1+known), F(x[1]-y[1], 1+known)]
    vote = y[2] if y[1] else x[2]
    choices = dict(word=w+time_sum, table=round(UNIT*(y[0] if m else x[0])),
                   activity=round(UNIT*x[0]), blend=round(UNIT*(2*x[0]+m*y[0])/(m+2)),
                   vote=round(1500000*vote))
    return [round(1000*u) for u in vector], choices, m


def solve(rows, width):
    """Integer normal equations, then exact elimination."""
    k = width
    equations = []
    columns = list(zip(*(x[:k] for x, _ in rows), strict=True))
    target = [y*1000 for _, y in rows]
    for i, a in enumerate(columns):
        terms = [sum(u*v for u, v in zip(a, b, strict=True)) for b in columns+[target]]
        terms[i] += 8000000
        equations.append(list(map(F, terms)))
    for i in range(k):
        source = equations[i]
        pivot = [entry/source[i] for entry in source]
        for j, row in enumerate(equations):
            if i != j:
                equations[j] = [x-row[i]*y for x, y in zip(row, pivot, strict=True)]
        equations[i] = pivot
    return [round(row[-1]*UNIT) for row in equations]


def train():
    gain, direction = [], []
    for seed in range(13025, 13153):
        for world in WORLDS:
            data = history(seed, world)
            for hint, a, r in examples(seed, world, True):
                for n in (4, 12, 24):
                    x = describe(data[:n], hint)[0]
                    gain.append((x, (-1)**a*{0: -3, 1: -1, 3: 3}[r[a]]))
                    if r[a]:
                        direction.append((x, (-1)**(a+(r[a] == 1))))
    return {arm: [solve(gain, k), solve(direction, k)]
            for arm, k in zip(ARMS[-3:], (3, 5, 19), strict=True)}


def forecast(lessons, hint, model):
    x, signed, m = describe(lessons, hint)
    probabilities = {}
    for arm, (gain, prob) in model.items():
        def score(coefs):
            return sum(c*x[i] for i, c in enumerate(coefs))
        signed[arm] = max(-3000000, min(3000000, round(F(score(gain), 1000))))
        probabilities[arm] = max(0, min(UNIT, round(F(score(prob), 2000)+500000)))
    return signed, probabilities, m


def scores(lessons, hint, model):
    return forecast(lessons, hint, model)[0]


def simulate(model):
    rows, plans = [], []
    for seed in range(13153, 13217):
        for world in WORLDS:
            data = history(seed, world)
            probes = list(examples(seed, world, True))
            total = sum(sum(values) for _, _, values in probes)
            previous = {}
            for n in (4, 12, 24):
                cases = [forecast(data[:n], h, model) for h, _, _ in probes]
                plan, totals, hits = [], [], {}
                errors = [0, 0, 0]
                valid = 0
                strata = [[0]*9 for _ in range(3)]
                for i, (scores_i, probs, m) in enumerate(cases):
                    action = int(scores_i['learned'] < 0)
                    value = probes[i][-1][action]
                    if value:
                        valid += 1
                        expected = UNIT*(action ^ (value == 3))
                        for j, arm in enumerate(ARMS[-3:]):
                            errors[j] += (probs[arm]-expected)**2
                    strata[min(m, 2)][0] += 1
                for j, arm in enumerate(ARMS):
                    decisions, current = [], set()
                    for i, (signed, p, m) in enumerate(cases):
                        a = int(signed[arm] < 0)
                        decisions.append([a, p.get(arm, 0)])
                        count = probes[i][-1][a]
                        current.update((i, a, k) for k in range(count))
                        strata[min(m, 2)][j+1] += count
                    prior = previous.get(arm, current)
                    totals.append([len(current), total-len(current), 40-total, 16,
                                   len(current-prior), len(prior-current)])
                    hits[arm] = current
                    plan.append(decisions)
                previous = hits
                rows.append([seed, world, n, totals, valid, errors, strata])
                plans.append(plan)
    return rows, plans


def calculate(model):
    rows, plans = simulate(model)
    ends = [r for r in rows if r[2] == 24]
    final = {arm: sum(r[3][i][0] for r in ends) for i, arm in enumerate(ARMS)}
    summary = {}
    for world in WORLDS:
        group = [r for r in ends if r[1] == world]
        diffs = {}
        for i, arm in enumerate(ARMS[:-1]):
            d = [r[3][7][0]-r[3][i][0] for r in group]
            diffs[arm] = [sum(d), sum(x > 0 for x in d), sum(x < 0 for x in d)]
        errors = [sum(r[5][i] for r in group) for i in range(3)]
        passed = errors[2] < errors[0] and all(min(s, w-l) > 0 for s, w, l in diffs.values())
        summary[world] = dict(diffs=diffs, errors=errors, valid=sum(r[4] for r in group), passed=passed)
    return dict(schema='vw-gd-1', model=MODEL, arms=ARMS, calibration_contacts=16384,
                replay=digest(wire(plans)), isolated=digest(wire([[p[-1]] for p in plans])),
                rows=rows, final=final, fields=['right', 'lost', 'silent', 'contacts', 'gained', 'dropped'],
                summary=summary, passed=all(v['passed'] for v in summary.values()))


def verify():
    model = train()
    for name, result, expected in (('model11gd.json', model, MODEL),
                                   ('local11gd.json', calculate(model), REPORT)):
        raw = Path(__file__).with_name(name).read_bytes()
        if raw != wire(result)+b'\n' or digest(raw) != expected:
            raise ValueError(f'GD mismatch in {name}')
    print('GD: exact fit, 24576 decisions, conditional errors, use sets and digests agree')


if __name__ == '__main__':
    verify()
