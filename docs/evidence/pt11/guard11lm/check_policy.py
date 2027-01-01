"""Rebuild LV from UCI letters and the frozen LT lessons, with exact school voting."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
from string import ascii_uppercase
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
LT = runpy.run_path(str(HERE/'check_filter.py'))
LQ, REF = LT['LQ'], LT['REF']
TRAINING = 'b0e3d195adc2898e38e476ea40f09d8575d6c3567999dc0b2797f205dc7dbfc5'
METHODS = ('own', 'evidence', 'both', 'calibrated', 'latest')


def schools(raw):
    prior = dict(enumerate(LQ['schools'](raw)))
    prior.update({f: (a, b) for f, a, b in LT['schools'](raw)})
    records = [(label, bytes(map(int, cols))) for label, *cols in
               csv.reader(raw.decode('ascii').splitlines())]
    counts = Counter(features for _, features in records)
    pool = {}
    for letter in ascii_uppercase:
        values = [x for label, x in records if label == letter and counts[x] == 1]
        Random('lq-'+letter).shuffle(values)
        pool[letter] = values
    offset = Counter()

    def draw(names, n):
        block = []
        for name in names:
            pos = offset[name]
            part = pool[name][pos:pos+n]
            if len(part) != n:
                raise ValueError(f'LV insufficient unique letters for {name}')
            block.extend(part)
            offset[name] += n
        values = np.frombuffer(b''.join(block), dtype=np.uint8)
        return (256 * np.eye(16, dtype=np.int64)[values]).reshape(6, n, 256)

    for f in range(36):
        first = f if f<24 else 2*f-24
        cycle = (ascii_uppercase*3)[first:first+26]
        reserved = []
        for width in (44,10):
            part = []
            for key in cycle:
                if key not in reserved and (f<24 or offset[key]+width<=len(pool[key])):
                    part.append(key)
                    if len(part)==6:
                        break
            if len(part)!=6:
                raise ValueError('incomplete panel')
            reserved.extend(part)
        native,foreign = draw(reserved[:6],44),draw(reserved[6:],10)
        if f < 24:
            if not (np.array_equal(native, prior[f][0]) and np.array_equal(foreign, prior[f][1])):
                raise ValueError(f'LV differs from earlier reservation at school {f}')
        else:
            yield f, native, foreign


def features(arms):
    return tuple(sum(j >= 0 for j in arms[name]['ids'])
                 for name in ('latest', 'both', 'calibrated', 'evidence'))


def training():
    raw = (HERE/'lt.json').read_bytes()
    if sha256(raw).hexdigest() != TRAINING:
        raise ValueError('LV requires the frozen LT lessons')
    rows = json.loads(raw)['rows']
    if len(rows) != 396:
        raise ValueError('Incomplete training panel')
    # Discard offer names, fixed tests and absolute hit counts before policy fitting.
    groups = []
    for i in range(0, len(rows), 33):
        group = []
        for j in range(i, i+33, 11):
            lessons = rows[j:j+10]
            totals = {}
            for name in METHODS:
                feedback = [row['arms'][name]['later'] for row in lessons]
                totals[name] = (sum(r for _, r, _ in feedback), sum(h for _, _, h in feedback))
            group.append((features(rows[j]['arms']), totals))
        groups.append(group)
    return groups


def choose(groups, target):
    nearest = []
    for school in groups:
        distances = [sum(abs(a-b) for a, b in zip(vector, target, strict=True))
                     for vector, _ in school]
        best = min(distances)
        tied = [scores for d, (_, scores) in zip(distances, school, strict=True) if d == best]
        nearest.append((best, tied))
    cutoff = sorted(distance for distance, _ in nearest)[4]

    def value(method, price):
        total = Fraction()
        for distance, offers in nearest:
            if distance <= cutoff:
                outcomes = [offer[method] for offer in offers]
                total += Fraction(sum(r-price*h for r, h in outcomes), len(offers))
        return total

    def winner(price):
        return max(METHODS, key=lambda method: value(method, price))

    return dict(learn=winner(1), safe=winner(4),
                majority='latest' if target[1] > 3 else 'evidence')


def expected(raw):
    if sha256(raw).hexdigest() != LQ['SOURCE']:
        raise ValueError('LV requires the frozen UCI letter data')
    lj = runpy.run_path(str(REF['PEER']/'check_lj.py'))
    groups = training()
    rows = []
    for f, native, other in schools(raw):
        panel = LT['school'](lj, f, native, other)
        for i in range(0, 33, 11):
            choice = choose(groups, features(panel[i]['arms']))
            rows.extend(dict(row, choice=choice) for row in panel[i:i+11])
    return dict(schema='vw-policy-1', published=0, source=LQ['SOURCE'], training=TRAINING, rows=rows)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_policy.py LETTERS_DATA REPORT')
    REF['verify'](Path(sys.argv[2]).read_bytes(), expected(Path(sys.argv[1]).read_bytes()))
    print('PT11LV OK: 24 earlier reservations, 12 new schools, 36 choices, 2376 heads')
