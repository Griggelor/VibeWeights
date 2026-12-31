"""Diagnostic omissions and altered observations after the frozen comparison."""
from base64 import b64encode
from collections import Counter
from copy import deepcopy
from pathlib import Path
import runpy
from zlib import compress

HERE = Path(__file__).resolve().parent
ft = runpy.run_path(str(HERE/'verify_jl_reserve.py'))
hy = runpy.run_path(str(HERE/'verify_jl_ask.py'))
report = runpy.run_path(str(HERE/'report_jl.py'))
read, unpack, raw = report['read'], report['unpack'], ft['raw']


def expect_rejection(call, message):
    try:
        call()
    except ValueError as exc:
        if message in str(exc):
            return
        raise
    raise ArithmeticError('accepted manipulated archive')


def mutation_checks(ask, reserve):
    # Reuse a single independent reconstruction for repeated archive reads.
    # No changes to disk. Both verifier entry points run their original comparisons.
    beta = hy['ht']['coefficients']()
    router = tuple(map(tuple, hy['hy']['hx']['regress'](hy['json'].loads(hy['iu']['BASE']))))
    first = hy['block'](0, beta, router)
    rebuilt = ft['rebuild']()
    if first[0] != ask['blocks'][0] or raw(rebuilt) != raw(reserve):
        raise ValueError('baseline differs')
    changed = {}

    class Archive:
        def __truediv__(self, path):
            return self

        def read_bytes(self):
            return raw(changed)+b'\n'

    q, r = hy['verify'], ft['verify']
    qg, rg = q.__globals__, r.__globals__
    original = qg['HERE'], qg['block'], rg['HERE'], rg['rebuild']
    try:
        qg['HERE'] = rg['HERE'] = Archive()
        qg['block'] = lambda g, beta, router: first
        rg['rebuild'] = lambda: rebuilt
        # Each query mutation must fail on the actual first block.
        for path in ([0], [5, 0, 0, 0], [5, 4, 1, 0, 1, 1], [5, 5, 1, 0, 1, 2],
                     [5, 0, 1, 0, 2, 0], [5, 0, 1, 0, 3, 0], [5, 0, 1, 0, 4]):
            changed = deepcopy(ask)
            block = unpack(first[0])
            p = block[0]
            for i in path[:-1]:
                p = p[i]
            key = path[-1]
            p[key] = None if p[key] is not None else True
            changed['blocks'][0] = b64encode(compress(raw(block), 9)).decode()
            expect_rejection(q, 'block 0 differs')
        for path in ([0], [1], [2, 0, 0, 7], [2, 0, 1], [2, 0, 2, 0, 1, 2],
                     [2, 0, 2, 0, 3], [2, 0, 3, 0, 4, 1]):
            changed = deepcopy(reserve)
            rows = unpack(changed['traces']['train'])
            p = rows[0][0]
            for i in path[:-1]:
                p = p[i]
            key = path[-1]
            p[key] = p[key]+1 if type(p[key]) is int else 'X'
            changed['traces']['train'] = b64encode(compress(raw(rows), 9)).decode()
            expect_rejection(r, 'traces')
        for field in ('curves', 'differences', 'isolated', 'totals', 'passed'):
            changed = deepcopy(reserve)
            changed[field] = None
            expect_rejection(r, field)
        changed = reserve
        r()
    finally:
        qg['HERE'], qg['block'], rg['HERE'], rg['rebuild'] = original
    print('JL mutations rejected 7 query, 12 reserve')


def omission(reserve):
    samples = []
    for group in unpack(reserve['traces']['train']):
        rows = []
        for cap, coin, batch in group:
            x, hold, early, late = batch[0]
            if coin != hold:
                raise ValueError('unexpected training no-op')
            rows.append([x, cap, hold, sum(e[3] for e in early), sum(e[3] for e in late)])
        samples.append(rows)
    # Score the same public offers of the fixed GS path without simulating new outcomes.
    offers = [batch[1][0] for group in unpack(reserve['traces']['test']) for _, _, batch in group]

    def decisions(rows):
        curves, _ = ft['fit'](rows)
        return [sum(ft['predict'](x, curves)) > 0 for x in offers]

    full = decisions(sum(samples, []))
    if full != [bool(batch[0][1]) for group in unpack(reserve['traces']['test']) for _, _, batch in group]:
        raise ValueError('GS offers differ from the live path')
    variants = [decisions(sum(samples[:i]+samples[i+1:], [])) for i in range(len(samples))]
    frequency = list(map(sum, zip(*variants, strict=True)))
    print('omitted groups', len(variants), 'same decisions', variants.count(full),
          'reservation counts', Counter(map(sum, variants)), 'ever', sum(bool(n) for n in frequency),
          'selected', [n for n, keep in zip(frequency, full, strict=True) if keep])


def phases(ask):
    for k, level in enumerate(ask['levels']):
        differences = []
        for phase in ask['results']['phases'][level]:
            differences.append([phase['two'][key]-phase['filter'][key] for key in ('jobs', 'rare', 'wrong')])
        print(level, 'two minus filter [jobs, rare, wrong]', differences)


if __name__ == '__main__':
    a, r = read('ask'), read('reserve')
    mutation_checks(a, r)
    omission(r)
    phases(a)
