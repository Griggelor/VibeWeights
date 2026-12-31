"""Rebuild channel choices from HY starts and archived models. Standard library only."""
from base64 import b64decode
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
from random import Random
import runpy
from zlib import decompress

HERE = Path(__file__).resolve().parent
iu = runpy.run_path(str(HERE.parent/'source11is/verify_iu.py'))
hy, W, Case, ht, wire, dot, bits, predict = (
    iu[k] for k in ('hy', 'W', 'Case', 'ht', 'wire', 'dot', 'bits', 'predict'))
ARMS = 'recent all consensus naive if error demand if3 error3 demand3'.split()
LEVELS = 'eighth half break recover copy'.split()


def equal(x, y, field):
    if wire(x) != wire(y):
        raise ValueError(f'JF mismatch in {field}')


def verify_case(case, index, history, scores):
    seed, family, world, rare = case.prefix
    demand = sorted(W, key=lambda w: -case.demand[w])
    errors = sorted(W, key=lambda w: (-case.x[w][9], w))
    ordinary = Random(f'jf-order-{seed}').sample(W, 3)
    orders = [demand[:1]]*4 + [[], errors[:1], demand[:1], ordinary, errors[:3], demand[:3]]
    target = predict(case.truth, case.exam)
    rng = Random(f'jf-reply-{seed}-{family}-{world}')
    draws = [rng.randrange(8) for _ in range(3)]
    result = []
    cache = {}
    for k, cut in enumerate(([1, 4, 1, 4, 1] if index < 16 else [1, 4, 4, 1, 4])):
        flips = [v < cut for v in draws]
        if k == 4:
            flips[1] = flips[0]
        same = flips[0] == flips[1]
        correct = not flips[0]
        entries = []
        for i, words in enumerate(orders):
            c = scores[k][index//16][i]
            keep, rev = True, []
            if i < 4:
                past = history[k] if i == 1 else history[k][-8:]
                observed = [int(hit) for match, hit in past if i == 3 or match]
                a, b = 1+observed.count(1), 1+observed.count(0)
                if i == 3:
                    a, b = a*a, b*b
                estimate = Fraction(a, a+b)
                keep = same and (i == 2 or 2*a > 3*b)
                rev = [estimate.numerator, estimate.denominator]
                c.update(agreed=int(same), late=1)
                if same:
                    c['sse'] += (estimate-correct)**2
            bank, bills, notes = case.base.copy(), [], []
            for j, w in enumerate(words):
                point = case.random[w] if i == 7 else case.q[w]
                truth = int(dot(case.truth[w], hy['X'][point]) < 0)
                label = truth ^ flips[j]
                bit = int((dot(bank[w], hy['X'][point]) < 0) == label)
                notes.append([W.index(w), point, bit, int(keep)])
                bills.append(bit)
                if i < 4:
                    bills.extend([bit ^ flips[0] ^ flips[1], bit ^ flips[0]])
                if keep:
                    key = (w, point, label)
                    if key not in cache:
                        cache[key] = case.update(w, ((point, label),))[2][1]
                    bank[w] = cache[key]
                    c['wrong'] += int(flips[j])
            mask = bits(a == b for a, b in zip(target, predict(bank, case.exam), strict=True))
            c.update(paid=len(bills), accepted=len(words)*int(keep),
                     single=(mask & 0xffffff).bit_count(), rare=(mask >> (6*rare) & 63).bit_count(),
                     jobs=sum((mask >> j & 7) == 7 for j in range(24, 96, 3)), wrong=0)
            entries.append([notes, bills, rev, format(mask, '024x')])
        history[k].append((same, correct))
        result.append([bits(flips), entries])
    return [seed, family, world, rare, case.actions, result]


def rebuild(block):
    beta = ht['coefficients']()
    router = tuple(map(tuple, hy['hx']['regress'](json.loads(iu['BASE']))))
    history = [[] for _ in LEVELS]
    scores = [[[Counter() for _ in ARMS] for _ in range(2)] for _ in LEVELS]
    rows = []
    for j in range(8):
        seed = 27340+8*block+j
        for f in hy['TYPES']:
            prep = ht['prepare'](seed, f)
            for w in [j, (j+4) % 8]:
                case = Case(seed, f, hy['CASES'][w], prep, beta, router)
                rows.append(verify_case(case, len(rows), history, scores))
    return rows, scores


def report(scores):
    def total(ks, stages=(0, 1)):
        d = {a: Counter() for a in ARMS}
        for block in scores:
            for k in ks:
                for t in stages:
                    for a, count in zip(ARMS, block[k][t], strict=True):
                        d[a].update(count)
        for a in ARMS[:4]:
            n = d[a]['agreed']
            d[a]['brier_ppm'] = round(Fraction(d[a].pop('sse', 0), n)*1000000) if n else None
        return d

    def summary(ks):
        totals = total(ks)
        deltas, won = {}, totals['recent']['rare'] >= totals['if']['rare']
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
    sse = [sum(b[k][1][i]['sse'] for b in scores for k in (2, 3)) for i in (0, 1)]
    return dict(independent=summary(range(4)), copies=summary([4]), phases=phases, post=post,
                calibrated=4*sse[0] < post['all']['agreed'] and sse[0] < sse[1])


def verify():
    filename = HERE/'jf_reliability.json'
    data = json.loads(filename.read_bytes())
    scores = []
    for g, blob in zip(range(20), data['blocks'], strict=True):
        expected, score = rebuild(g)
        equal(json.loads(decompress(b64decode(blob, validate=True))), expected, f'block {g}')
        scores.append(score)
    expected = dict(schema='vw-reliability-jf-1', published=0, arms=ARMS, levels=LEVELS,
                    blocks=data['blocks'], results=report(scores))
    if wire(expected)+b'\n' != filename.read_bytes():
        raise ValueError('JF reliability results differ')


if __name__ == '__main__':
    verify()
    print('JF reliability verified 640 HY scenarios, 3200 channels, 32000 decisions')
