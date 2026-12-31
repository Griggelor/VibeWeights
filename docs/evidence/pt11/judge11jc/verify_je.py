"""Reconstruct decisions, weight hashes, checkpoint lengths and work, no learner imports."""
from hashlib import sha256
from itertools import product
import json
from math import sumprod
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'source11is'
v = runpy.run_path(str(OLD/'verify_is.py'))
words, wire, digest, bits, sign = (v[k] for k in ('W', 'wire', 'digest', 'bits', 'sign'))
arms = ('fixed', 'ix', 'if', 'gate_if')
BASE = 'e9f43817662336d4ac95a7cf8880d4cc689e0b9d0e5cf07507e7e361ee78bbfa'


def calibration():
    raw = (OLD/'is.json').read_bytes()
    if sha256(raw).hexdigest() != BASE:
        raise ValueError('changed IS calibration')
    data = json.loads(raw)
    return data['gates'], data['motion']


def rows(first, active, available, gates, motion):
    features, joint, *_ = v['evidence'](first, active, available)
    values = v['credits'](gates, features)
    prior = v['normal'](v['combine'](first, active, values))
    design, guarded = v['transform'](first, active, available, values, True)
    fitted = tuple(sumprod(r, motion) for r in design)
    bank = v['io']['simulate'](first, active, available)[1]
    # The static actor stores the unscaled integer row.
    return prior, (tuple(t//250 for t in joint), fitted, bank, guarded)


def checkpoint(word, first, active, gates, motion, known, issued, arm):
    records = []
    for j, ((x, target), bit) in enumerate(issued):
        state = 'pending'
        if j in known:
            state = 'missing' if target is None else 'correct' if bit == (target < 0) else 'wrong'
        records.append((f'{j:032x}', x, bit, state))
    body = ('vw-live-1', word, first, active, gates, motion, records)
    return len(wire(('vw-online-1', arm, v['io']['FIT'], True, body)))


def course(seed, word, cell, model, memo):
    width, foreign, delayed, early, late = cell
    first, donors, visits, start, end, _, _, _, _, extra, _ = v['course'](
        seed, word, width, 'flat' if width == 9 else 'tail', False, foreign)
    n = len(visits)
    stream = visits + tuple(v['lessons'](extra, end))
    target = [y if seed % 8 not in (6, 7) else sign(start if i < n//3 else end, x)
              for i, (x, y) in enumerate(stream)]
    removed = Random(f'ix-cut-{seed}-{word}').randrange(2)
    due = [j if not delayed else 3*(j//3)+(2 if j%3 else 3) for j in range(len(stream))]
    costs = [0]*7
    trace, answers, saves = [], [[] for _ in arms], [[] for _ in arms]
    active = tuple(zip(('a', 'b'), donors, strict=True))
    previous, retained = None, 0
    outstanding = 0

    def rebuild(events):
        selected = tuple(d for _, d in active)
        key = (first, selected, events)
        if key not in memo:
            memo[key] = rows(first, selected, events, *model)
        return memo[key]

    for i, (x, _) in enumerate(stream):
        closed = [j for j in range(i) if due[j] < i]
        available = tuple(stream[j] for j in closed)
        if i in (early*n//4, n+late):
            active = (active[1-removed],) if len(active) == 2 else ()
            outstanding += i-len(closed)
            for k, arm in enumerate(arms):
                size = checkpoint(word, first, active, *model, closed,
                                  zip(stream[:i], answers[k], strict=True), arm)
                saves[k].append((i-len(closed), size))
            previous, retained = None, 0
        prior, heads = rebuild(available)
        trace.append(heads)
        for k, head in enumerate(heads):
            answers[k].append(int(sumprod(head, x) < 0))
        length = next((j for j in range(i) if due[j] >= i), i)
        known = sum(y is not None for _, y in available)
        front = sum(y is not None for _, y in stream[:length])
        reset = retained if prior != previous else 0
        work = (len(closed), known, known-front, known-retained, 0, known-retained+reset, reset)
        costs = [a+b for a, b in zip(costs, work, strict=True)]
        previous, retained = prior, front
    last = rebuild(stream)[1]
    trace.append(last)
    proof = (saves, tuple(digest(seq) for seq in zip(*trace, strict=True)))
    success = [bits(y is not None and b == (y < 0) for b, (_, y) in zip(seq, stream, strict=True))
               for seq in answers]
    log = (len(stream), bits(y < 0 for y in target), bits(y is not None for _, y in stream),
           tuple(map(bits, answers)), success)
    return log, costs, proof, outstanding, sum(v for seq in saves for _, v in seq), last


def trial(seed, cell, model, memo):
    data = [course(seed, w, cell, model, memo) for w in words]
    logs, costs, proofs, pending, sizes, end = zip(*data, strict=True)
    total = tuple(map(sum, zip(*costs, strict=True)))
    return (seed, logs, total, digest(proofs), sum(pending), sum(sizes)), digest(end)


def check(actual, expected):
    if wire(actual) != wire(expected):
        raise ValueError('different JE actions, weights, work or checkpoint sizes')


def panel(first, model):
    output = []
    for width in (9, 23):
        cells = list(product((width,), (False, True), (False, True), (1, 3), (0, 2)))
        groups = [(c, []) for c in cells]
        for seed in range(first, first+32):
            # Memoize identical complete reference problems across paired controls only.
            memo, finals = {}, set()
            for cell, records in groups:
                record, end = trial(seed, cell, model, memo)
                records.append(record)
                finals.add(end)
            if len(finals) != 1:
                raise ValueError('source-dependent end state')
        output.extend(groups)
    return output


def verify():
    model = calibration()
    expected = dict(schema='vw-online-1', published=0, calibration=BASE, arms=arms,
                    worlds=v['io']['CASES'], panels=[panel(i, model) for i in (26712, 26744)])
    if wire(expected)+b'\n' != (HERE/'je.json').read_bytes():
        raise ValueError('different JE decisions or archive')


if __name__ == '__main__':
    verify()
    print('JE verified 2048 paired courses, 458752 actions')
