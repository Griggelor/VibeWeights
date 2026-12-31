"""Reconstruct IO–IR without project imports. All fitting arithmetic is exact."""
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import chain
from math import sumprod
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
hu = runpy.run_path(str(HERE.parent/'choice11ht'/'verify_hu.py'))
W, FIT, wire, rnd, gp2 = (hu[k] for k in ('WORDS', 'FIT', 'wire', 'nearest', 'gp2'))
U = 10**6
CASES = ('stable', 'abrupt', 'novel', 'axis', 'return', 'gradual', 'noise', 'missing')


def digest(value):
    return sha256(wire(value)).hexdigest()


def bits(flags):
    return sum(1 << i for i, flag in enumerate(flags) if flag)


@lru_cache(maxsize=4096)
def normal(values):
    scale = sum(map(abs, values)) or 1
    return tuple(rnd(U*x, scale) for x in values)


def linear(rows, weights):
    return tuple(sumprod(weights, col) for col in zip(*rows, strict=True))


def regress(records):
    """Integer normal equations, fraction-free elimination and exact rounding."""
    features, labels = zip(*records, strict=True)
    columns = tuple(zip(*features, strict=True))
    size = len(columns)
    A = []
    for i, row in enumerate(columns):
        terms = [A[j][i] for j in range(i)]
        terms.extend(sumprod(row, col) for col in columns[i:])
        terms[i] += 2000000
        terms.append(U*sumprod(row, labels))
        A.append(terms)
    if size != 72:
        raise ValueError('incomplete feature matrix')
    return solve([r[:56] + [r[-1]] for r in A[:56]]), solve(A)


def solve(A):
    size = len(A)
    last = 1
    for i, pivot in enumerate(A):
        if pivot[i] <= 0:
            raise ValueError('invalid ridge system')
        for row in A[i+1:]:
            for k in range(i+1, size+1):
                row[k], remainder = divmod(pivot[i]*row[k]-row[i]*pivot[k], last)
                if remainder:
                    raise ValueError('inexact elimination')
        last = pivot[i]
    coefficients = [Fraction(0)]*size
    for i in reversed(range(size)):
        rhs = A[i][-1]-sumprod(A[i][i+1:size], coefficients[i+1:])
        coefficients[i] = Fraction(rhs, A[i][i])
    return tuple(map(round, coefficients))


@lru_cache(maxsize=16384)
def block(z, context):
    # All context components are nonnegative. Round exact half steps away from zero.
    if z < 0:
        return tuple(-v for v in block(-z, context))
    return tuple((z*c+50000)//100000 for c in context)


def features(unit, mixture, flags, misses, hits, lost):
    def ratio(seq):
        return 100*sum(seq)//len(seq) if seq else 0
    early, project = flags
    recent = ratio(early[-4:])
    n = len(early)
    context = (100, 100//(n+1), 100*lost//max(n+lost, 1),
               ratio(early), ratio(project), recent, ratio(project[-4:]), recent**2//100)

    def normsum(seq):
        if not seq:
            return (0,)*len(unit[0])
        return normal(tuple(map(sum, zip(*seq, strict=True))))

    all_rows = (*unit, normal(mixture), normsum(misses), normsum(hits[-4:]))
    return tuple(tuple(chain.from_iterable(block(v, context) for v in column))
                 for column in zip(*all_rows, strict=True))


def reweight(weights, correct, scale):
    pay = [v*(1+2*ok) for v, ok in zip(weights, correct, strict=True)]
    total = sum(pay)
    return tuple(rnd(U*((scale-len(pay))*v+total), scale*total) for v in pay)


def projection(start, step):
    delta = max(0, U//8-sumprod(start, step))
    norm = sumprod(step, step)
    return tuple(v+rnd(k*delta, norm) for v, k in zip(start, step, strict=True))


def simulate(initial, donors, events, params=None):
    """Use signed observations. Never instantiate or mutate the model under test."""
    own = linear(*zip(*initial, strict=True))
    prior = normal(gp2(own, len(initial), tuple(donors)))
    opposite = tuple(-v for v in prior)
    zero = (0,)*len(own)
    a, b, c = prior, opposite, zero
    mass, top = (4, 8, 1, 1, 1, 1), (1, 3, 2, 2)
    losses = ([], [])
    right, wrong, recent, trace = [], [], [], []
    lost = 0
    for x, y in (*events, (None, None)):
        short = tuple(map(sum, zip(*recent[-4:]))) if recent else zero
        panel = (prior, a, opposite, b, c, short)
        normed = tuple(map(normal, panel))
        mixture = linear(normed, mass)
        if params or x is None:
            rows = features(normed, mixture, losses, wrong, right, lost)
        if not params and x is None:
            return rows, mixture, trace
        if params:
            io, ip = params
            choices = (a, mixture, tuple(sumprod(r[:56], io) for r in rows),
                       tuple(sumprod(r, ip) for r in rows))
            combined = linear(tuple(map(normal, choices)), top)
            if x is None:
                return (*choices, combined), top, trace
            votes = [sumprod(v, x) < 0 for v in choices]
            decision = int(sumprod(combined, x) < 0)
            trace.append(bits((*votes, decision)))
            if y is not None:
                top = reweight(top, (bit == (y < 0) for bit in votes), 128)
        else:
            trace.append(int(sumprod(mixture, x) < 0))
        if y is None:
            lost += 1
            continue
        z = tuple(y*k for k in x)
        recent.append(z)
        correct = [((sumprod(row, x) < 0) == (y < 0)) for row in panel]
        mass = reweight(mass, correct, 384)
        (right if correct[0] else wrong).append(z)
        for group, success in zip(losses, correct[:2], strict=True):
            group.append(int(not success))
        a, b, c = (projection(q, z) for q in (a, b, c))


def lessons(pool, direction):
    return tuple((x, -1 if sumprod(direction, x) < 0 else 1) for x in pool)


def material(seed, width, w):
    rng = Random(f'io-rules-{seed}-{w}')
    amplitudes = range(1, 8) if width == 9 else (1, 1, 1, 2, 4, 8, 16)

    def fresh():
        return tuple(rng.choice([-1, 1])*rng.choice(amplitudes) for _ in range(width))

    first, second, unrelated = fresh(), fresh(), fresh()
    if len({r for v in (first, second, unrelated) for r in (v, tuple(-a for a in v))}) != 6:
        raise ValueError('repeated direction')
    i = Random(f'io-x-{seed}-{w}').sample(range(2**width), 192)
    inputs = tuple(tuple(2*int(d)-1 for d in reversed(format(k, f'0{width}b'))) for k in i)
    if len(set(inputs)) != len(inputs):
        raise ValueError('reused contact')
    return first, second, unrelated, inputs


def course(seed, width, w, foreign):
    start, variant, distractor, pool = material(seed, width, w)
    case = CASES[seed % 8]
    rare = Random(f'io-rare-{seed}').choice(W)
    count = 4 if w == rare else 12
    omitted = Random(f'io-mute-{seed}-{w}').sample(range(count), count//4)
    finish = start
    if w in Random(f'io-pair-{seed}').sample(W, 2):
        if case in ('novel', 'gradual', 'missing'):
            finish = variant
        elif case == 'axis':
            pos = Random(f'io-one-{seed}-{w}').randrange(width)
            finish = start[:pos]+(-start[pos],)+start[pos+1:]
        elif case in ('return', 'abrupt'):
            finish = tuple(-s for s in start)
    other = foreign and w in Random(f'io-wrong-{seed}').sample(W, 2)
    a = lessons(pool[:64], distractor if other else start)
    b = lessons(pool[64:128], start)
    teachers = tuple(linear(*zip(*records, strict=True)) for records in (a, b))
    initial = lessons(pool[128:134], start)
    stream = []
    for j in range(count):
        x = pool[134+j]
        before, after = sumprod(start, x), sumprod(finish, x)
        if case == 'gradual':
            score = (count-j-1)*before+(j+1)*after
        elif j < count//3 or (case == 'return' and j >= 2*count//3):
            score = before
        else:
            score = after
        y = -1 if score < 0 else 1
        if j in omitted:
            y = {'missing': None, 'noise': -y}.get(case, y)
        stream.append((x, y))
    goal = start if case == 'return' else finish
    return initial, teachers, tuple(stream), goal, pool, rare, goal != start


def examples(seed):
    for w in W:
        initial, teachers, stream, goal, pool, *_ = course(seed, 9, w, bool((seed//8) % 2))
        design, _, _ = simulate(initial, teachers, stream)
        cols = tuple(zip(*design, strict=True))
        for x, y in lessons(pool[146:154], goal):
            yield tuple(sumprod(c, x) for c in cols), 1000*y


def regression():
    records = [item for seed in range(25388, 25708) for item in examples(seed)]
    if len(records) != 10240:
        raise ValueError('incomplete training')
    return digest(records), regress(records)


def exercise(seed, foreign, params):
    width = 23 if seed >= 25836 else 9
    matrices, target, exams, changed, reports = {}, {}, {}, [], []
    for w in W:
        initial, teachers, stream, goal, pool, rare, shift = course(seed, width, w, foreign)
        target[w] = goal
        exams[w] = iter(pool[154:])
        changed.append(shift)
        active, weights, log = simulate(initial, teachers, stream, params)
        # Recompute after removal from the untouched input stream, without teacher A.
        solo, kept, independent = simulate(initial, teachers[1:], stream, params)
        reports.append((log, weights, independent, kept))

        start = linear(*zip(*initial, strict=True))
        projected = normal(start)
        observations = [p for p in stream if p[1] is not None]
        for x, y in observations:
            projected = projection(projected, tuple(y*t for t in x))
        records = initial+tuple(observations)
        latest = linear(*zip(*records, strict=True))
        simple = linear(tuple(map(normal, (latest, *teachers))), (1, 1, 1))
        fused = gp2(latest, len(records), teachers)
        matrices[w] = (fused, active[0], active[1], simple, projected, *active[2:], solo[-1])
    order = [w for w in W for _ in range(6)]
    for omitted in W:
        order.extend([v for v in W if v != omitted]*6)
    forecasts, labels = [], []
    for w in order:
        x = next(exams[w])
        forecasts.append(tuple(int(sumprod(row, x) < 0) for row in matrices[w]))
        labels.append(int(sumprod(target[w], x) < 0))
    answers = tuple(zip(*forecasts, strict=True))
    masks = []
    for answer in answers:
        mask = bits(a == b for a, b in zip(answer, labels, strict=True))
        masks.append(format(mask, '024x'))

    def portable(i):
        return wire(['gm-linear-1', [(w, matrices[w][i]) for w in sorted(W)]])

    result = (seed, width, foreign, W.index(rare), bits(changed), digest(reports), masks,
              len(portable(7)), sha256(portable(8)).hexdigest())
    return result, answers


def reconstruct():
    sample_hash, params = regression()
    checks, rows, cuts = [], [], {}
    for foreign in (False, True):
        group = []
        for seed in range(25708, 25964):
            row, responses = exercise(seed, foreign, params)
            # Once the first donor has gone, its original quality must be irrelevant.
            cut = (row[8], row[6][-1], responses[-1])
            if foreign:
                if cut != cuts[seed]:
                    raise ValueError('first donor survived withdrawal')
            else:
                cuts[seed] = cut
            rows.append(row)
            group.append(responses)
        checks.append(digest(group))
    return dict(schema='vw-compose-1', published=0, beta_gp2=FIT, sample_hash=sample_hash,
                fit=params, arms='gp2 project bank mean own io ip iq removed'.split(),
                checks=checks, rows=rows)


def verify(raw):
    if wire(reconstruct())+b'\n' != raw:
        raise ValueError('IO–IR evidence differs from exact independent reconstruction')


if __name__ == '__main__':
    verify((HERE/'io.json').read_bytes())
    print('PT11IO–IR OK · 10240 Lernproben, 512 Prüfungen mit Entzug')
