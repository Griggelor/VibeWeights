"""Recompute questions, delayed learning, held-out IF results and block criteria."""
from base64 import b64encode
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import runpy
from zlib import compress

HERE = Path(__file__).resolve().parent
iu = runpy.run_path(str(HERE.parent/'source11is/verify_iu.py'))
hy, W, Case, ht, wire, dot, bits, predict = (
    iu[k] for k in ('hy', 'W', 'Case', 'ht', 'wire', 'dot', 'bits', 'predict'))
ARMS = 'filter all window confirm two jf error3 demand3 error if'.split()
LEVELS = 'eighth half break recover copy missing'.split()


def forecast(i, history):
    if i in (0, 3, 4):
        # Integer likelihoods for the two states, then transition counts.
        a = b = 1
        for hit, _ in history:
            if hit is not None:
                a *= 8 if hit else 2
                b *= 5
            a, b = 15*a+b, a+15*b
        return Fraction(8*a+5*b, 10*(a+b))
    sample = history if i == 1 else history[-8:]
    ready = [ok for ok, same in sample if ok is not None and (i != 5 or same)]
    return Fraction(ready.count(True)+1, len(ready)+2)


def case_trace(case, index, history, scores):
    seed, family, world, rare = case.prefix
    demand = sorted(W, key=lambda w: -case.demand[w])
    errors = sorted(W, key=lambda w: (-case.x[w][9], w))
    target = predict(case.truth, case.exam)
    rng = Random(f'jl-reply-{seed}-{family}-{world}')
    draws = [rng.randrange(8) for _ in range(3)]
    missing = [rng.randrange(4) == 0 for _ in range(3)]
    result, cache = [], {}
    for k, cut in enumerate(([1, 4, 1, 4, 1, 1] if index < 16 else [1, 4, 4, 1, 4, 4])):
        flips = [v < cut for v in draws]
        if k == 4:
            flips[1] = flips[0]
        if k == 5:
            flips = [None if m else f for m, f in zip(missing, flips, strict=True)]
        entries = []
        for i in range(len(ARMS)):
            c = scores[k][index//16][i]
            rev = []
            if i < 6:
                p = forecast(i, history[k])
                rev = [p.numerator, p.denominator]
                repeat = i in (3, 5) or i < 3 and p <= Fraction(3, 4)
                words = [demand[0] if i == 5 else errors[0]]*2 if repeat else errors[:2]
                c.update(repeat=int(repeat), late=1)
            else:
                words = [errors[:3], demand[:3], errors[:1], []][i-6]
            bank, bills, notes, labels = case.base.copy(), [], [], []
            for j, w in enumerate(words):
                point = case.q[w]
                x = hy['X'][point]
                truth = (dot(case.truth[w], x) < 0) == (dot(bank[w], x) < 0)
                notes.append([W.index(w), point])
                labels.append(truth)
                bills.append(None if flips[j] is None else truth ^ flips[j])
            updates = bills.copy()
            if i < 6:
                present = [v for v in bills if v is not None]
                single = p > Fraction(3, 5)
                if repeat:
                    ready = bool(present and len(set(present)) == 1)
                    if i == 5:
                        ready &= len(present) == 2 and single
                    elif len(present) < 2 or k == 4:
                        ready &= single
                    updates = [present[0] if ready else None]
                elif not single:
                    updates = [None, None]
                bills.append(labels[0])
                if flips[0] is not None:
                    c.update(observed=1, sse=(p-int(not flips[0]))**2)
            for j, bit in enumerate(updates):
                if bit is None:
                    continue
                w = words[j]
                point = case.q[w]
                label = int((dot(bank[w], hy['X'][point]) < 0) == bit)
                key = (w, point, label)
                if key not in cache:
                    cache[key] = case.update(w, ((point, label),))[2][1]
                bank[w] = cache[key]
                c['wrong'] += int(bit != labels[j])
            mask = bits(a == b for a, b in zip(target, predict(bank, case.exam), strict=True))
            c.update(paid=len(bills), accepted=len(updates)-updates.count(None), missing=bills.count(None),
                     single=(mask & 0xffffff).bit_count(), rare=(mask >> (6*rare) & 63).bit_count(),
                     jobs=sum((mask >> j & 7) == 7 for j in range(24, 96, 3)), wrong=0)
            entries.append([notes, bills, updates, rev, format(mask, '024x')])
        history[k].append((None if flips[0] is None else not flips[0], flips[0] == flips[1]))
        result.append([flips, entries])
    return [seed, family, world, rare, case.actions, result]


def block(g, beta, router):
    history = [[] for _ in LEVELS]
    scores = [[[Counter() for _ in ARMS] for _ in range(2)] for _ in LEVELS]
    rows = []
    for j in range(8):
        seed = 72008+8*g+j
        for f in hy['TYPES']:
            prep = ht['prepare'](seed, f)
            for w in [j, (j+4) % 8]:
                case = Case(seed, f, hy['CASES'][w], prep, beta, router)
                rows.append(case_trace(case, len(rows), history, scores))
    return b64encode(compress(wire(rows), 9)).decode(), scores


def report(scores):
    def total(ks, stages=(0, 1)):
        d = {a: Counter() for a in ARMS}
        for b in scores:
            for k in ks:
                for t in stages:
                    for a, count in zip(ARMS, b[k][t], strict=True):
                        d[a].update(count)
        for a in ARMS[:6]:
            n = d[a]['observed']
            d[a]['brier_ppm'] = round(Fraction(d[a].pop('sse', 0), n)*1000000) if n else None
        return d

    def summary(ks):
        totals = total(ks)
        deltas, won = {}, totals['filter']['rare'] >= totals['if']['rare']
        for j in range(1, len(ARMS)):
            ds = [sum(b[k][t][0]['jobs']-b[k][t][j]['jobs'] for k in ks for t in (0, 1))
                  for b in scores]
            gain, lose = sum(x > 0 for x in ds), sum(x < 0 for x in ds)
            net = sum(ds)-sum(sorted(ds, reverse=True)[:2])
            deltas[ARMS[j]] = [sum(ds), gain, lose, net]
            won &= sum(ds) > 0 and gain > lose and net > 0
        return dict(totals=totals, differences=deltas, passed=won)

    phases = {name: [total([k], [t]) for t in (0, 1)] for k, name in enumerate(LEVELS)}
    post = total([2, 3], [1])
    sse = [sum(b[k][1][i]['sse'] for b in scores for k in (2, 3)) for i in range(3)]
    return dict(independent=summary(range(4)), copies=summary([4]), missing=summary([5]),
                phases=phases, post=post,
                calibrated=4*sse[0] < post['filter']['observed'] and sse[0] < min(sse[1:]))


def verify():
    filename = HERE/'jl_ask.json'
    data = json.loads(filename.read_bytes())
    beta = ht['coefficients']()
    router = tuple(map(tuple, hy['hx']['regress'](json.loads(iu['BASE']))))
    scores, blocks = [], []
    for g, blob in zip(range(16), data['blocks'], strict=True):
        expected, score = block(g, beta, router)
        if expected != blob:
            raise ValueError(f'JL ask block {g} differs')
        blocks.append(expected)
        scores.append(score)
    expected = dict(schema='vw-ask-jl-1', published=0, arms=ARMS, levels=LEVELS,
                    blocks=blocks, results=report(scores))
    if wire(expected)+b'\n' != filename.read_bytes():
        raise ValueError('JL ask results differ')
    return expected


if __name__ == '__main__':
    print('JL ask verified', len(verify()['blocks']), 'blocks')
