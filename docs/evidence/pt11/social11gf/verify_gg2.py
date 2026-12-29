"""Reconstruct GG2 from seeds, without FT, NumPy or model imports."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from random import Random

WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
ACTIONS = ('geprueft', 'freigegeben')
WORLDS = ('old', 'wide', 'masked', 'both')
ARMS = ('vote', 'threshold', 'sum', 'mean', 'smooth', 'learned')
PIN = 'a89b5a45d810cd6e535cd69bd43512b56d597ad1357df95f437f870b8874b4be'


def wire(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(x):
    return sha256(wire(x)).hexdigest()


def outcomes(seed, word, visit, world, exam):
    r = Random(f'gg2-{seed}-{word}-{visit}-{exam}')
    main = (Random(f'gg2-need-{seed}-{word}').randrange(2)+(not r.randrange(8))) % 2
    valid = [r.randrange(4) > 0 for _ in ACTIONS]
    large = r.randrange(4, 6), r.randrange(1, 4)
    sizes = large if world in ('wide', 'both') else (3, 1)
    result = []
    for i, ok in enumerate(valid):
        n = sizes[int(i != main)] if ok else 0
        mask = [r.randrange(2) for _ in range(5)]
        result.append((n, n if world in ('old', 'wide') else sum(mask[:n])))
    return result


def lesson(seed, world, word, visit):
    a = Random(f'gg2-ask-{seed}-{word}-{visit}').randrange(2)
    return word, ACTIONS[a], outcomes(seed, word, visit, world, False)[a][1]


def history(seed, world, count=6):
    return [lesson(seed, world, w, i) for i in range(count) for w in WORDS]


def design(data, word):
    d = [0]*6
    n = 0
    for w, a, r in data:
        if w == word:
            d[r] += (-1)**ACTIONS.index(a)
            n += 1
    return [x*60 for x in d]+[round(F(60*x, n+1)) for x in d]


def solve(rows, scale=60, penalty=8):
    k = len(rows[0][0])
    columns = list(zip(*(x for x, _ in rows), strict=True))
    target = [y*scale for _, y in rows]
    matrix = []
    for i, a in enumerate(columns):
        terms = [sum(x*y for x, y in zip(a, b, strict=True)) for b in columns+[target]]
        terms[i] += penalty*scale**2
        matrix.append(list(map(F, terms)))
    for i in range(k):
        source = matrix[i]
        pivot = [entry/source[i] for entry in source]
        for j, row in enumerate(matrix):
            if i != j:
                matrix[j] = [x-row[i]*y for x, y in zip(row, pivot, strict=True)]
        matrix[i] = pivot
    return [round(row[-1]*1000000) for row in matrix]


def fit():
    records = []
    for seed in range(14545, 14737):
        for world in WORLDS:
            data = history(seed, world)
            rng = Random(f'gg2-target-{seed}')
            for i, w in enumerate(WORDS*2):
                a = rng.randrange(2)
                value = outcomes(seed, w, i//4, world, True)[a][1]
                for n in (8, 16, 24):
                    records.append((design(data[:n], w), (2*value-2)*(-1)**a))
    return solve(records)


def score(model, lessons, word):
    x = design(lessons, word)
    delta = round(F(sum(i*c for i, c in zip(x, model, strict=True)), 60))
    return min(5000000, max(-5000000, delta))


def scores(model, data, word):
    a, b = [[n for w, q, n in data if w == word and q == act] for act in ACTIONS]
    prior = F(sum(v for _, _, v in data), len(data) or 1)
    def rates(group):
        return [group.count(3)-group.count(1), sum(n >= 3 for n in group)-group.count(1),
                sum(group), F(sum(group), len(group) or 1),
                F(sum(group)+2*prior, len(group)+2)]
    return [x-y for x, y in zip(rates(a), rates(b), strict=True)]+[score(model, data, word)]


def test(model, seed, world, data):
    values = [scores(model, data, w) for w in WORDS]
    return [[ACTIONS[int(v < 0)] for v in column]*2 for column in zip(*values, strict=True)]


def uses(seed, world, order, plans, previous=None):
    cases = []
    for i, w in enumerate(order):
        cases.append(outcomes(seed, w, order[:i].count(w), world, True))
    results, sets = [], []
    for j, plan in enumerate(plans):
        positions, shown, selected = set(), 0, {}
        for i, (word, a) in enumerate(zip(order, plan, strict=True)):
            x = ACTIONS.index(a)
            n, visible = cases[i][x]
            selected[word] = x
            positions.update((i, x, k) for k in range(n))
            shown += visible
        old = positions if previous is None else previous[j]
        choice = sum(selected[w] << i for i, w in enumerate(WORDS))
        results.append([choice, len(positions), shown, len(positions-old), len(old-positions)])
        sets.append(positions)
    return results, sets


def summarize(rows, worlds, arms):
    summary = {}
    for world in worlds:
        group = [r[-1] for r in rows if r[1] == world]
        diffs = {}
        for j, name in enumerate(arms[:-1]):
            d = [v[-1][1]-v[j][1] for v in group]
            diffs[name] = [sum(d), sum(x > 0 for x in d), sum(x < 0 for x in d), min(d), max(d)]
        summary[world] = dict(diffs=diffs, passed=all(min(s, w-l) > 0 for s, w, l, *_ in diffs.values()))
    return summary


def reconstruct():
    model = fit()
    rows, plans = [], []
    for seed in range(14737, 14865):
        for world in WORLDS:
            data = history(seed, world)
            row = [seed, world]
            previous = None
            for n in (8, 16, 24):
                plan = test(model, seed, world, data[:n])
                plans.append(plan)
                totals, previous = uses(seed, world, WORDS*2, plan, previous)
                row.append(totals)
            rows.append(row)
    summary = summarize(rows, WORLDS, ARMS)
    return dict(schema='vw-gg2-1', model=model, arms=ARMS, steps=[8, 16, 24], replay=digest(plans),
                isolated=digest([[z[-1]] for z in plans]), calibration_contacts=49152, exam_contacts=16,
                fields=['choices', 'right', 'visible', 'gained', 'dropped'],
                rows=rows, summary=summary, passed=summary['masked']['passed'] and summary['both']['passed'])


def verify():
    raw = Path(__file__).with_name('partial11gg2.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or sha256(raw).hexdigest() != PIN:
        raise ValueError('inconsistent GG2 evidence')
    print('GG2: 73728 decisions, exact coefficients, observed and total gains verified')


if __name__ == '__main__':
    verify()
