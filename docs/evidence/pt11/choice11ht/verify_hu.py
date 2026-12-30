"""Recompute HU from its seeds using only Python's standard library.

The reference uses signed target labels directly, known common coordinates
and scalar fixed-point arithmetic. It never removes an installed delivery.
It omits each source before selecting or constructing any intermediate row.
"""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random


WORDS = ('wartung', 'betrieb', 'diagnose', 'einsatz')
ARMS = ('local', 'direct', 'flat', 'double', 'reject_XY', 'reject_YX', 'partial_XY', 'partial_YX')
FIT = (213320, 652574, -1169915, 1345094, -312675, -10907, 3435713, -1597275, 214568, 220751)
UNIT = 10**6
ZERO = (0,)*9


def wire(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True, allow_nan=False).encode()


def same(actual, expected, label):
    if wire(actual) != wire(expected):
        raise ValueError(f'wrong {label}')


def vector(k):
    return tuple(int(c)*2-1 for c in f'{k:09b}'[::-1])


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def nearest(x, y):
    whole, rest = divmod(abs(x), y)
    return (whole + (2*rest >= y)) * (-1 if x < 0 else 1)


@lru_cache(maxsize=16384)
def norm(row):
    return tuple(nearest(v*UNIT, sum(map(abs, row)) or 1) for v in row)


@lru_cache(maxsize=32768)
def alignment(a, b):
    product = dot(a, b)
    return nearest(product*abs(product)*UNIT, dot(a, a)*dot(b, b) or 1)


@lru_cache(maxsize=16384)
def gp2(local, count, rows):
    if not rows:
        return local
    n = len(rows)
    support = nearest(UNIT*count, count+4)
    ratings = [alignment(r, local) for r in rows]
    mean = nearest(sum(ratings), n)
    features = []
    for i, rating in enumerate(ratings):
        others = [alignment(rows[i], r) for j, r in enumerate(rows) if i != j]
        agree = nearest(sum(others), len(others) or 1)
        features.append((UNIT, support, 0, rating, abs(rating), agree, nearest(rating*agree, UNIT)))
    result = []
    for k, own in enumerate(norm(local)):
        x = [nearest(own*v, 10**9) for v in (UNIT, support, mean)]
        vals = tuple(norm(r)[k] for r in rows)
        x.extend(nearest(dot(vals, field), n*10**9) for field in zip(*features, strict=True))
        result.append(dot(FIT, x))
    return tuple(result)


def packets(weights):
    return wire(['gm-linear-1', sorted(weights.items())])


def instruction(samples, rule):
    return [(x, -1 if dot(rule, x) < 0 else 1) for x in samples]


def learn(prior, samples, factor=1):
    return tuple(old + factor*sum(x[j]*label for x, label in samples) for j, old in enumerate(prior))


def exercise(seed):
    change = Random(f'hq-switch-{seed}').choice(WORDS)
    rank = Random(f'hm-focus-{seed}').sample(WORDS, 4)
    counts = dict(zip(WORDS, Random(f'gp-counts-{seed}').sample([0, 2, 4, 8], 4)))
    demand = dict(zip(WORDS, Random(f'gp-demand-{seed}').sample([12, 16, 20, 24], 4)))
    inputs = {w: list(map(vector, Random(f'gp-input-{seed}-{w}').sample(range(512), 468))) for w in WORDS}
    rule = {w: vector(Random(f'gh-rule-{seed}-{w}').randrange(512)) for w in WORDS}
    body = {(s, w): ZERO for s in 'ABCDXYR' for w in WORDS}
    for w in WORDS:
        body['R', w] = learn(ZERO, instruction(inputs[w][396:396+counts[w]], rule[w]))
    for t in (0, 1):
        if t:
            rule[change] = tuple(-x for x in rule[change])
        votes, price, totals = {}, 0, {}
        for j, s in enumerate('ABCD'):
            rng = Random(f'ha-frame-{seed}-{s}-{t}')
            axes = [a*rng.choice((-1, 1)) for a in rng.sample(range(1, 10), 9)]
            for w in WORDS:
                target = rule[w] if (rank.index(w)-j-t) % 4 < 2 else vector(
                    Random(f'hm-other-{seed}-{j}-{w}').randrange(512))
                start = 96*t+24*j
                row = learn(body[s, w], instruction(inputs[w][start:start+24], target), 4**t)
                body[s, w] = row
                price += len(packets({w: [row[abs(a)-1]*(1 if a > 0 else -1) for a in axes]}))
        for w in WORDS:
            slots = inputs[w]
            for s, offset in (('X', 292+12*t), ('Y', 298+12*t), ('R', 0)):
                samples = (slots[offset:offset+6] if offset else
                           slots[322:326]+slots[434:438] if t else slots[192:196]+slots[288:292])
                votes[s, w] = instruction(samples, rule[w])
                body[s, w] = learn(body[s, w], votes[s, w])
                totals[s, w] = len(samples)*(1+t)+(counts[w] if s == 'R' else 0)

        def state(s):
            rows = sorted((w, body[s, w]) for w in WORDS)
            totals_ = sorted((w, totals[s, w]) for w in WORDS)
            records = [(w, x, y) for w in WORDS for x, y in votes[s, w]]
            if s == 'R':
                records = [records[8*j+k] for k in range(4) for j in range(4)] + [
                    records[8*j+k] for j in range(4) for k in range(4, 8)]
                return 'local', 'own', rows, totals_, records
            return s, s, rows, totals_, records

        roots = [(s, sorted((w, body[s, w]) for w in WORDS)) for s in 'ABCD']
        size = len(wire(['hu-1', state('R'), roots, [state('X'), state('Y')]]))

        def solve(mode, order='XY', cut=''):
            weights, overlap, routes = {}, [0, 0, 0], [0, 0]
            for i, w in enumerate(WORDS):
                def trusted(s, row):
                    correct = sum((dot(row, x) < 0) == (y < 0) for x, y in votes[s, w])
                    return 2*correct > len(votes[s, w])

                accepted = []
                if mode in ('direct', 'flat'):
                    group = 'ABCDXY' if mode == 'flat' else 'ABCD'
                    accepted = [body[k, w] for k in group if trusted('R', body[k, w])]
                elif mode != 'local':
                    used = set()
                    for s in order:
                        if s == cut:
                            continue
                        group = 'BCD' if s == 'Y' else 'ABC'
                        eligible = {k for k in group if k != cut and trusted(s, body[k, w])}
                        common = eligible & used
                        if common:
                            overlap[0] += 1
                            overlap[1] += len(common)
                            if mode == 'reject':
                                continue
                        chosen = eligible-used if mode == 'partial' else eligible
                        row = gp2(body[s, w], totals[s, w], tuple(body[k, w] for k in sorted(chosen)))
                        if trusted('R', row):
                            used.update(chosen)
                            accepted.append(row)
                            routes[int(s == 'Y')] += (1 << (16+i)) + sum(
                                1 << (4*i+'ABCD'.index(k)) for k in chosen)
                            overlap[2] += int(bool(common))
                weights[w] = gp2(body['R', w], totals['R', w], tuple(accepted))
            return weights, overlap, routes

        all_models = [solve(*arm.split('_')) for arm in ARMS]
        selected = all_models[-2:]
        cuts = [solve('partial', order, s)[0] for s in 'ABCDXY' for order in ('XY', 'YX')]
        effects = [int(model != selected[j % 2][0]) for j, model in enumerate(cuts)]
        offset = 438 if t else 338
        pool = {w: iter(inputs[w][offset:offset+30]) for w in WORDS}
        exams = [(w, next(pool[w])) for w in WORDS for _ in range(6)]
        exams += [(w, next(pool[w])) for skip in WORDS for _ in range(24-demand[skip]) for w in WORDS if w != skip]

        def predict(model):
            return [int(dot(model[w], x) < 0) for w, x in exams]

        def mask(bits):
            return format(sum(2**i for i, b in enumerate(bits) if b), '06x')

        goals = predict(rule)
        forecasts = [predict(m[0]) for m in all_models]
        masks = []
        for answers in forecasts:
            ok = [a == b for a, b in zip(goals, answers, strict=True)]
            masks.append(mask(ok[:24])+mask(all(ok[k:k+3]) for k in range(24, 96, 3)))
        row = [seed, t, WORDS.index(change), price, size, [len(packets(m[0])) for m in selected],
               [m[1] for m in selected], [m[2] for m in selected], effects, masks]
        yield row, forecasts, [predict(model) for model in cuts]


def summarize(rows):
    singles = [0]*8
    triples = [0]*8
    stable = [0]*8
    totals = [0]*12
    by_arm = [[] for _ in ARMS]
    for row in rows:
        for i, mask in enumerate(row[-1]):
            a, b = int(mask[:6], 16), int(mask[6:], 16)
            by_arm[i].append(b)
            singles[i] += a.bit_count()
            triples[i] += b.bit_count()
            stable[i] += a.bit_count()-((a >> (6*row[2])) & 63).bit_count()
        for i, changed in enumerate(row[8]):
            totals[i] += changed
    result = dict(singles=singles, triples=triples, stable=stable, changed=totals,
                  max_admin=max(row[4] for row in rows), max_head=max(max(row[5]) for row in rows))
    for j, order in enumerate(('XY', 'YX')):
        diff, gains = {}, {}
        passed = True
        for i in [0, 1, 2, 3, 4+j]:
            pairs = [(m & ~n, n & ~m) for m, n in zip(by_arm[j+6], by_arm[i], strict=True)]
            wins, losses = zip(*[(m.bit_count(), n.bit_count()) for m, n in pairs], strict=True)
            delta = [a-b for a, b in zip(wins, losses, strict=True)]
            gains[ARMS[i]] = [sum(wins), sum(losses)]
            pos = sum(d > 0 for d in delta)
            neg = sum(d < 0 for d in delta)
            diff[ARMS[i]] = [sum(delta), pos, neg, min(delta), max(delta), dot(delta, delta)]
            if pos <= neg or sum(wins) <= sum(losses):
                passed = False
        result[order] = dict(diff=diff, gain_loss=gains, passed=passed,
                             overlap=[sum(row[6][j][k] for row in rows) for k in range(3)])
    return result


def verify(raw):
    saved = json.loads(raw)
    same(len(saved['rows']), 192, 'trial count')
    rows, plans, removed = [], [], []
    for seed in range(29200, 29296):
        for row, answers, cuts in exercise(seed):
            same(saved['rows'][len(rows)], row, f'trial {seed} period {row[1]}')
            rows.append(row)
            plans.append(answers)
            removed.append(cuts)
    reports = [summarize(rows[::2]), summarize(rows[1::2])]
    expected = dict(schema='vw-hu-1', arms=ARMS, order=['XY', 'YX'], words=WORDS, sources='ABCDXY',
                    fields=['seed', 'period', 'change', 'purchase_bytes', 'admin_bytes', 'head_bytes',
                            'overlap', 'routes', 'changed_after_cut', 'masks'],
                    rows=rows, summary=reports, fit=FIT, replay=sha256(wire(plans)).hexdigest(),
                    revoked=sha256(wire(removed)).hexdigest(), cuts=sum(map(len, removed)),
                    passed=all(r[k]['passed'] for r in reports for k in ('XY', 'YX')))
    if raw != wire(expected)+b'\n':
        raise ValueError('inconsistent summary, replay or encoding')


if __name__ == '__main__':
    verify(Path(__file__).with_name('hu.json').read_bytes())
    print('PT11HU OK · 192 Versuche, 2304 Entzugsköpfe')
