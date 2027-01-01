"""Reconstruct the second UCI letter panel, consuming all prior LQ reservations."""
from hashlib import sha256
from itertools import islice
from pathlib import Path
from random import Random
import runpy
from string import ascii_uppercase
import sys

import numpy as np


LQ = runpy.run_path(str(Path(__file__).with_name('check_letters.py')))
REF = LQ['REF']


def schools(raw):
    # The LQ verifier also checks count, label range, width and feature domain.
    prior = list(LQ['schools'](raw))
    records = {}
    for line in raw.decode('ascii').splitlines():
        label, *fields = line.split(',')
        key = tuple(map(int, fields))
        records[key] = None if key in records else label

    pool = {}
    for label in ascii_uppercase:
        keys = [key for key, letter in records.items() if letter == label]
        Random('lq-'+label).shuffle(keys)
        pool[label] = iter(keys)

    def draw(labels, n):
        block = [list(islice(pool[label], n)) for label in labels]
        if any(len(group) != n for group in block):
            raise ValueError('LT insufficient distinct letters')
        values = np.asarray(block)
        return 256 * (values[..., None] == np.arange(16)).reshape(6, n, 256).astype(np.int64)

    doubled = ascii_uppercase * 2
    for f in range(24):
        native = draw(doubled[f:f+6], 44)
        foreign = draw(doubled[f+6:f+12], 10)
        if f < 12:
            if not (np.array_equal(native, prior[f][0]) and np.array_equal(foreign, prior[f][1])):
                raise ValueError('LT reservation differs from LQ')
        else:
            yield f, native, foreign


def supported(scores, i, j):
    """Count only strict wins of source j, separating its proposed target from all others."""
    positive = negative = 0
    for target, group in enumerate(scores):
        for row in group:
            if all(row[j] > value for k, value in enumerate(row) if k != j):
                if target == i:
                    positive += 1
                else:
                    negative += 1
    return positive >= 3 and positive > negative


def mappings(lj, initial, own, bank, left, right, cutoff):
    latest, first, last = [lj['mutual'](head, bank) for head in (own, left, right)]
    scores = (initial @ bank.T).tolist()
    both, calibrated, evidence = [], [], []
    for i, j in enumerate(latest):
        both.append(j if first[i] == last[i] == j else -1)
        calibrated.append(j if j >= 0 and own[i] @ bank[j] > cutoff else -1)
        evidence.append(j if j >= 0 and supported(scores, i, j) else -1)
    return dict(latest=latest, both=both, calibrated=calibrated,
                evidence=evidence, shifted=evidence[-1:]+evidence[:-1])


def school(lj, f, native, other):
    lessons, fixed = native[:, 10:36], native[:, 36:]
    initial = lessons[:, :6]
    local, penalty, heads = lj['solve'](initial)
    fit = lj['JY']['fit']
    left, right = fit(initial[:, :3]), fit(initial[:, 3:])
    cutoff = lj['JY']['JU']['calibrate'](left, right)
    order = Random(f'lj-{f}').sample(range(6), 6)
    a, b = [fit(source)[order] for source in (native[:, :10], other)]
    banks = (a, np.vstack((a[:3], b[3:])), b)
    shifts, index = [], {}
    for mode, bank in zip(REF['MODES'], banks, strict=True):
        index[mode] = dict(own=(0, [-1]*6))
        for name, ids in mappings(lj, initial, heads[0], bank, left, right, cutoff).items():
            shifts.append(lj['impulse'](local, penalty, bank, ids))
            index[mode][name] = len(shifts), ids

    rows = {}
    for t, n in enumerate(range(6, 27, 2)):
        current = lj['solve'](lessons[:, :n], shifts)[2]
        later = None if t == 10 else lessons[:, n:n+2]
        for mode, entries in index.items():
            arms = {name: dict(lj['metric'](current[k], current[0], fixed, later), ids=ids)
                    for name, (k, ids) in entries.items()}
            rows[mode, t] = dict(f=f, mode=mode, t=t, arms=arms)
    return [rows[mode, t] for mode in REF['MODES'] for t in range(11)]


def expected(raw):
    if sha256(raw).hexdigest() != LQ['SOURCE']:
        raise ValueError('LT requires the frozen UCI letter data')
    lj = runpy.run_path(str(REF['PEER']/'check_lj.py'))
    rows = [row for f, native, other in schools(raw) for row in school(lj, f, native, other)]
    return dict(schema='vw-filter-1', published=0, source=LQ['SOURCE'], rows=rows)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_filter.py LETTERS_DATA REPORT')
    REF['verify'](Path(sys.argv[2]).read_bytes(), expected(Path(sys.argv[1]).read_bytes()))
    print('PT11LT OK: 12 further schools, 396 checkpoints, 2376 heads')
