"""Descriptive sensitivity checks on the two archived JF trials. No new choices."""
from base64 import b64decode
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import runpy
from zlib import decompress

HERE = Path(__file__).resolve().parent
ft = runpy.run_path(str(HERE/'verify_jf_displacement.py'))
hy = runpy.run_path(str(HERE/'verify_jf_reliability.py'))


def decode(blob):
    return json.loads(decompress(b64decode(blob, validate=True)))


def sensitivity(data):
    paid = decode(data['traces']['train'])
    control = decode(data['traces']['check'])
    sample = []
    for group in paid:
        rows = []
        for cap, coin, paths in group:
            rows.append([cap, coin, *[sum(r[3] for r in stage) for stage in paths[0]]])
        sample.append(rows)
    rows, _ = ft['fit'](sum(sample, []))
    ft['equal'](rows, data['samples'], 'visible lessons')
    for cap in (2, 3):
        models = [ft['fit'](sum(sample[:g]+sample[g+1:], []))[1][cap] for g in range(len(paid))]
        prices = [sum(pair) for pair in models]
        delta = [sum(r[3] for r in held[t])-sum(r[3] for r in flex[t])
                 for t in (0, 1) for group in control for n, _, (flex, held) in group if n == cap]
        n = len(delta)//2
        print('cap', cap, 'leave-one-group-out positive', sum(p > 0 for p in prices),
              'min/max', round(float(min(prices)), 4), round(float(max(prices)), 4),
              'matched early/late', sum(delta[:n]), sum(delta[n:]), 'n', n)
        print('MSE', {a: round(float(Fraction(*x)/n), 5)
                      for a, x in data['calibration'][str(cap)]['sse'].items()})
    print('MSE total', {a: round(float(Fraction(*x)/48), 5)
                        for a, x in data['calibration']['0']['sse'].items()})


def mutate(expected, equal, paths):
    for path in paths:
        changed = deepcopy(expected)
        p = changed
        for key in path[:-1]:
            p = p[key]
        old = p[path[-1]]
        p[path[-1]] = old+1 if type(old) is int else 'altered'
        try:
            equal(changed, expected, 'mutation')
        except ValueError:
            continue
        raise ArithmeticError('undetected mutation')


def verify():
    data = json.loads((HERE/'jf_displacement.json').read_bytes())
    sensitivity(data)
    expected, *_ = ft['classroom'](0, 'train', None, [])
    ft['equal'](decode(data['traces']['train'])[0], expected, 'initial group')
    # Assignment, price, active weights, visible sum, hidden result.
    receipt = [0, 2, 0, 0, 0]
    mutate(expected, ft['equal'], [[0, 1], receipt+[1, 2], receipt+[2, 1], receipt+[3], receipt+[4, 1]])
    archive = json.loads((HERE/'jf_reliability.json').read_bytes())
    expected, _ = hy['rebuild'](0)
    hy['equal'](decode(archive['blocks'][0]), expected, 'first block')
    # Assignment, acceptance, delayed verification, estimated probability, exam.
    arm = [0, 5, 0, 1, 0]
    mutate(expected, hy['equal'], [arm+[0, 0, 0], arm+[0, 0, 3], arm+[1, 2], arm+[2, 0], arm+[3]])
    print('JF detected ten altered receipts')


if __name__ == '__main__':
    verify()
