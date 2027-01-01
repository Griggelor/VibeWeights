"""Reconstruct LQ from the pinned UCI letters, spectral LJ and independent controls."""
from collections import Counter, deque
import csv
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy
from string import ascii_uppercase
import sys

import numpy as np


REF = runpy.run_path(str(Path(__file__).with_name('reference.py')))
SOURCE = '2b89f3602cf768d3c8355267d2f13f2417809e101fc2b5ceee10db19a60de6e2'


def schools(raw):
    records = []
    for label, *values in csv.reader(raw.decode('ascii').splitlines()):
        features = tuple(map(int, values))
        if (len(label) != 1 or label not in ascii_uppercase or len(features) != 16
                or min(features) < 0 or max(features) > 15):
            raise ValueError('Invalid UCI letter')
        records.append((label, features))
    if len(records) != 20000:
        raise ValueError('Incomplete letter set')

    frequency = Counter(features for _, features in records)
    pool = {}
    for letter in ascii_uppercase:
        unique = [x for label, x in records if label == letter and frequency[x] == 1]
        Random('lq-'+letter).shuffle(unique)
        pool[letter] = deque(unique)

    def draw(labels, n):
        if any(len(pool[label]) < n for label in labels):
            raise ValueError('Not enough distinct letters')
        values = [[pool[label].popleft() for _ in range(n)] for label in labels]
        indicators = np.eye(16, dtype=np.int64)[values]
        return 256 * indicators.reshape(6, n, 256)

    for f in range(12):
        alphabet = ascii_uppercase[f:] + ascii_uppercase[:f]
        yield draw(alphabet[:6], 44), draw(alphabet[6:12], 10)


def neighbors(examples, queries):
    # Recover categorical positions. Python's stable sort preserves class then lesson.
    def categories(data):
        return data.reshape(-1, 16, 16).argmax(axis=2)

    train = categories(examples)
    width = examples.shape[1]
    first, five = [], []
    for query in categories(queries):
        differences = np.count_nonzero(train != query, axis=1).tolist()
        order = sorted(range(len(train)), key=differences.__getitem__)
        first.append(order[0] // width)
        votes = Counter(j // width for j in order[:5])
        five.append(max(range(6), key=votes.__getitem__))
    return np.array(first), np.array(five)


def controls(examples, start, own, pooled, queries):
    x = queries.reshape(-1, 256)
    truth = np.arange(len(x)) // queries.shape[1]
    local, initial, together = [(x @ head.T).argmax(axis=1) for head in (own, start, pooled)]
    current, old = local == truth, initial == truth

    def tally(answer):
        correct = answer == truth
        flags = (correct, correct & ~current, current & ~correct,
                 old & ~correct, correct & ~old, answer != local)
        return [int(np.count_nonzero(mask)) for mask in flags]

    one, five = neighbors(examples, queries)
    return dict(knn1=tally(one), knn5=tally(five), pooled=tally(together))


def school(lj, f, native, other):
    prior = lj['school'](f, native, other)
    rows = REF['school'](lj, f, native, other, prior)
    fixed = native[:, 36:]
    start = lj['JY']['fit'](native[:, 10:16])
    for t, end in enumerate(range(16, 37, 2)):
        examples = native[:, 10:end]
        own = lj['JY']['fit'](examples)
        pooled = lj['solve'](native[:, :end])[2][0]
        exam = controls(examples, start, own, pooled, fixed)
        later = None if t == 10 else controls(examples, start, own, pooled, native[:, end:end+2])
        for row in rows[t::11]:
            for name in exam:
                row['arms'][name] = dict(fixed=exam[name], later=None if later is None else later[name])
    return rows


def expected(raw):
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError('LQ requires the frozen UCI letter data')
    lj = runpy.run_path(str(REF['PEER']/'check_lj.py'))
    rows = []
    for f, (native, other) in enumerate(schools(raw)):
        rows.extend(school(lj, f, native, other))
    return dict(schema='vw-alphabet-1', published=0, source=SOURCE, rows=rows)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_letters.py LETTERS_DATA REPORT')
    REF['verify'](Path(sys.argv[2]).read_bytes(), expected(Path(sys.argv[1]).read_bytes()))
    print('PT11LQ OK: 12 schools, 396 checkpoints, 16 arms each')
