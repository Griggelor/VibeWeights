"""Reconstruct LL with spectral ridge from LJ's original split. No learner imports."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
LJ = runpy.run_path(str(HERE/'check_lj.py'))
wire, hit = LJ['wire'], LJ['hit']
DIGEST = 'abb125fcaa6cb206e87eddc8be6b504bc9afd548f456b41f43bf81e54e28366b'
MODES = ('all', 'half', 'none')
ARMS = ('own', 'latest', 'seen', 'new')


def transition(start, current):
    """Enumerate truth tuples lexicographically, first coordinate most significant."""
    counts = Counter(zip(*start, *current, strict=True))
    return [counts[key] for key in product((False, True), repeat=4)]


def parts(initial, native, other, f):
    """Partition the original signed impulse before further fitting or normalization."""
    local, penalty, heads = LJ['solve'](initial)
    occupied = np.any(initial != 0, axis=(0, 1))
    order = Random(f'lj-{f}').sample(range(6), 6)
    a, b = [LJ['JY']['fit'](rows)[order] for rows in (native, other)]
    ids, shifts = [], []
    for bank in (a, np.vstack((a[:3], b[3:])), b):
        mapping = LJ['mutual'](heads[0], bank)
        full = LJ['impulse'](local, penalty, bank, mapping)
        seen = full.copy()
        seen[~occupied] = 0
        shifts.extend((full, seen, full-seen))
        ids.append(mapping)
    return int(occupied.sum()), ids, shifts


def school(f, native, other, prior):
    if native.shape != (6, 44, 2048) or other.shape != (6, 10, 2048) or len(prior) != 33:
        raise ValueError('LL incomplete group')
    stream, fixed = native[:, 10:36], native[:, 36:]
    occupied, ids, shifts = parts(stream[:, :6], native[:, :10], other, f)
    start, rows = {}, {}
    for t, n in enumerate(range(6, 27, 2)):
        current = LJ['solve'](stream[:, :n], shifts)[2]
        own = current[0]
        local_hits = hit(own, fixed)
        later = stream[:, n:n+2] if t < 10 else None
        for i, mode in enumerate(MODES):
            ref = prior[11*i+t]
            if (ref['f'], ref['mode'], ref['t'], ref['ids']) != (f, mode, t, ids[i]):
                raise ValueError('LL unexpected LJ group or mapping')
            item = dict(f=f, mode=mode, t=t, occupied=occupied)
            heads = (own, *current[1+3*i:4+3*i])
            for name, head in zip(ARMS, heads, strict=True):
                values = LJ['metric'](head, own, fixed, later)
                if name in ('own', 'latest') and wire(values) != wire(ref[name]):
                    raise ValueError(f'LL differs from LJ at {f}/{mode}/{t}/{name}')
                now = local_hits, hit(head, fixed)
                if t == 0:
                    start[mode, name] = now
                item[name] = dict(values, transition=transition(start[mode, name], now))
            rows[mode, t] = item
    return [rows[mode, t] for mode in MODES for t in range(11)]


def expected(folder):
    raw = (HERE/'lj.json').read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('LL requires the pinned LJ archive')
    lj = json.loads(raw)
    meta, native, foreign = LJ['reserve'](folder)
    if wire(meta) != wire(lj['data']) or len(lj['rows']) != 198:
        raise ValueError('LL different original inputs or coverage')
    rows = []
    for f in range(6):
        rows.extend(school(f, native[f], foreign[f], lj['rows'][33*f:33*(f+1)]))
    return dict(schema='vw-parts-1', published=0, lj=DIGEST, rows=rows)


def verify(raw, expected):
    if raw != wire(expected)+b'\n':
        observed = json.loads(raw)
        if isinstance(observed, dict) and isinstance(observed.get('rows'), list):
            for i, (row, want) in enumerate(zip(observed['rows'], expected['rows'])):
                if isinstance(row, dict):
                    for key in want:
                        if wire(row.get(key)) != wire(want[key]):
                            raise ValueError(f'LL mismatch in row {i}, field {key}')
        raise ValueError('LL lineage, coverage or canonical archive differs')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_ll.py ORIGINALS LL_JSON')
    verify(Path(sys.argv[2]).read_bytes(), expected(sys.argv[1]))
    print('PT11LL OK: 9 original files, 198 checkpoints, 792 heads and transitions')
