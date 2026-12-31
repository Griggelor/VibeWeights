"""Recompute the channel study, including paid pilot counts and all masks."""
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
first = runpy.run_path(str(HERE/'verify_iu.py'))
hy, W, Case, ht, wire, dot, bits, predict = (
    first[k] for k in ('hy', 'W', 'Case', 'ht', 'wire', 'dot', 'bits', 'predict'))


def classroom(case):
    tasks = [(w, hy['X'][next(case.spare[w])]) for leave in W for _ in range(24-case.demand[leave])
             for w in W if leave != w]
    action = predict(case.base, tasks)
    target = predict(case.truth, tasks)

    def successes(row):
        return sum(row[j:j+3] == target[j:j+3] for j in range(0, 72, 3))

    traces = []
    for j, w in enumerate(W):
        counts, bills = [successes(action)], []
        for mode in ('clean', 'wrong'):
            row, key, answer = case.question(w, mode)
            counts.append(successes(predict(case.base | {w: row}, tasks)))
            bills.append([j+1, key, answer, case.stages[w][3]])
        traces.append([case.x[w], bills, counts])
    observed = bits(a == b for a, b in zip(action, target, strict=True))
    return case.prefix[0], traces, format(bits(action), '018x'), format(observed, '018x')


def test(case, coef, sums):
    seed, f, world = case.prefix[:3]
    rng = Random(f'iu-channel-{seed}-{f}-{world}')
    draws = [rng.randrange(8) for _ in range(10)]
    most = max(sorted(W), key=lambda w: case.x[w][9])
    busy = max(W, key=lambda w: case.demand[w])
    outcomes = []
    gold = predict(case.truth, case.exam)
    for probe, live in ((0, 0), (1, 1), (2, 2), (4, 4), (0, 4)):
        paid = bits(r >= probe for r in draws[:8])
        faults = bits(r < live for r in draws[8:])
        a, b = paid.bit_count()+1, 9-paid.bit_count()
        blend = [a*v+b*u for v, u in zip(*coef, strict=True)]
        values = {w: dot(case.x[w], blend) for w in sorted(W)}
        winner = max(values, key=values.get)
        simple = most if a*sums[0]+b*sums[1] > 512 else None
        learned = winner if values[winner] > 10**6 else None
        rows = []
        for arm, word in enumerate((learned, None, most, most, busy, simple, winner)):
            price = 8 if arm in (0, 5, 6) else 0
            bank = case.base.copy()
            index = accepted = -1
            if word is not None:
                index = W.index(word)
                price += 1+(arm == 3)
                if arm != 3 or faults in (0, 3):
                    mode = 'wrong' if faults & 1 else 'clean'
                    bank[word], _, accepted = case.question(word, mode)
            guesses = predict(bank, case.exam)
            mask = bits(i == j for i, j in zip(guesses, gold, strict=True))
            rows.append([index, accepted, price, f'{mask:024x}'])
        outcomes.append([paid, faults, rows])
    return seed, f, world, outcomes


def verify():
    router = tuple(map(tuple, hy['hx']['regress'](json.loads(first['BASE']))))
    beta = ht['coefficients']()
    training = []
    for seed in range(27180, 27308):
        f = hy['TYPES'][seed % 2]
        context = Case(seed, f, hy['CASES'][seed//2 % 8], ht['prepare'](seed, f), beta, router)
        training.append(classroom(context))
    data = [(i, None, [(x, None, None, counts) for x, _, counts in stages], p, t)
            for i, stages, p, t in training]
    coef = first['solve'](data)
    sums = [sum(c[k]-c[0] for _, stages, _, _ in training for _, _, c in stages) for k in (1, 2)]
    rows = []
    for family in hy['TYPES']:
        for seed in range(27308, 27340):
            prep = ht['prepare'](seed, family)
            for world in hy['CASES']:
                rows.append(test(Case(seed, family, world, prep, beta, router), coef, sums))
    expected = dict(schema='vw-query-check-1', published=0, training=training,
                    coefficients=coef, sums=sums, arms='learned if error double demand simple forced'.split(),
                    levels='clean eighth quarter half shock'.split(), rows=rows)
    if wire(expected)+b'\n' != (HERE/'iu_check.json').read_bytes():
        raise ValueError('different reliability experiment')


if __name__ == '__main__':
    verify()
    print('IU channel study verified 128 classrooms and 2560 paired trials')
