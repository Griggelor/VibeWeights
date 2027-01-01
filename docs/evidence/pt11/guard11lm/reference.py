"""Rebuild LM/LN from original inputs, historical LJ spectral ridge and scalar votes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


PEER = Path(__file__).resolve().parents[1] / 'peer11kx'
DIGEST = 'abb125fcaa6cb206e87eddc8be6b504bc9afd548f456b41f43bf81e54e28366b'
MODES = ('all', 'half', 'none')


def bucket(u, v):
    if u == v:
        return 0
    size = 1 + (max(u, v) > 2 * min(u, v))
    return size if v > u else -size


def predict(own, start, latest, history):
    """One unlabeled query. Recount previously resolved disagreements at each price."""
    def winner(scores):
        return max(range(len(scores)), key=scores.__getitem__)

    a = winner(own)
    choices = dict(own=a, start=winner(start), latest=winner(latest),
                   mean=winner([x+y for x, y in zip(own, start, strict=True)]))
    pending = []
    for name, other, b in (('keep', start, choices['start']), ('take', latest, choices['latest'])):
        for rule in ('Margin', 'Global', 'Learn', 'Safe'):
            choices[name+rule] = a
        if a == b:
            continue
        u, v = own[a]-own[b], other[b]-other[a]
        z = bucket(u, v)
        pending.append((name, z, a, b))
        if v > u:
            choices[name+'Margin'] = b
        for rule, price in (('Learn', 1), ('Safe', 4)):
            total = weighted = 0
            for duel, group, repaired in history:
                if duel == name:
                    delta = 1 if repaired else -price
                    total += delta
                    weighted += delta * (4 if group == z else 1)
            if price == 1 and total > 0:
                choices[name+'Global'] = b
            if weighted > 0 or (weighted == 0 and v > u):
                choices[name+rule] = b
    choices['joint'] = choices['keepLearn'] if choices['takeLearn'] == a else choices['takeLearn']
    return choices, pending


def batch(heads, examples, history):
    """Return counts and a separate feedback list. No within-batch updates."""
    c, n, d = examples.shape
    scores = examples.reshape(c*n, d) @ np.vstack(heads).astype(np.int64).T
    counts, feedback = {}, []
    for i, (own, start, latest) in enumerate(scores.reshape(c*n, 3, c).tolist()):
        choices, pending = predict(own, start, latest, history)
        truth = i // n
        for name, z, a, b in pending:
            if truth in (a, b):
                feedback.append((name, z, truth == b))
        local, initial = choices['own'] == truth, choices['start'] == truth
        for arm, answer in choices.items():
            hit = answer == truth
            row = counts.setdefault(arm, Counter())
            flags = (hit, hit and not local, local and not hit,
                     initial and not hit, hit and not initial, answer != choices['own'])
            row.update(j for j, flag in enumerate(flags) if flag)
    return {arm: [row[j] for j in range(6)] for arm, row in counts.items()}, feedback


def school(lj, f, native, other, prior):
    lessons, fixed = native[:, 10:36], native[:, 36:]
    local, penalty, initial = lj['solve'](lessons[:, :6])
    start = initial[0]
    order = Random(f'lj-{f}').sample(range(6), 6)
    a, b = [lj['JY']['fit'](block)[order] for block in (native[:, :10], other)]
    banks = (a, np.vstack((a[:3], b[3:])), b)
    ids = [lj['mutual'](start, bank) for bank in banks]
    impulses = [lj['impulse'](local, penalty, bank, mapping)
                for bank, mapping in zip(banks, ids, strict=True)]

    # One spectral factorization for the three source conditions at each step.
    histories = {mode: [] for mode in MODES}
    rows = {}
    for t, n in enumerate(range(6, 27, 2)):
        current = lj['solve'](lessons[:, :n], impulses)[2]
        for j, mode in enumerate(MODES):
            ref = prior[11*j+t]
            if (ref['f'], ref['mode'], ref['t'], ref['ids']) != (f, mode, t, ids[j]):
                raise ValueError(f'Unexpected LJ mapping at {f}/{mode}/{t}')
            heads = current[0], start, current[j+1]
            history = histories[mode]
            exam, _ = batch(heads, fixed, history)
            arms = {name: dict(fixed=result, later=None) for name, result in exam.items()}
            if t < 10:
                later, feedback = batch(heads, lessons[:, n:n+2], history)
                for name, result in later.items():
                    arms[name]['later'] = result
                history.extend(feedback)
            for name, head in (('own', current[0]), ('latest', current[j+1])):
                observed = dict(head=lj['JY']['digest'](head),
                                fixed=arms[name]['fixed'][:3],
                                later=None if t == 10 else arms[name]['later'][:3])
                if lj['wire'](observed) != lj['wire'](ref[name]):
                    raise ValueError(f'LJ disagreement at {f}/{mode}/{t}/{name}')
            rows[mode, t] = dict(f=f, mode=mode, t=t, arms=arms)
    return [rows[mode, t] for mode in MODES for t in range(11)]


def expected(folder):
    raw = (PEER/'lj.json').read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Expected the frozen LJ archive')
    prior = json.loads(raw)
    lj = runpy.run_path(str(PEER/'check_lj.py'))
    meta, native, other = lj['reserve'](folder)
    if lj['wire'](meta) != lj['wire'](prior['data']) or len(prior['rows']) != 198:
        raise ValueError('LJ split or coverage differs')
    rows = []
    for f in range(6):
        rows.extend(school(lj, f, native[f], other[f], prior['rows'][33*f:33*(f+1)]))
    return dict(schema='vw-guard-1', published=0, lj=DIGEST, rows=rows)


def verify(raw, result):
    canonical = json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    if raw != canonical + b'\n':
        observed = json.loads(raw)
        if isinstance(observed, dict) and isinstance(observed.get('rows'), list):
            for i, (row, want) in enumerate(zip(observed['rows'], result['rows'])):
                if isinstance(row, dict) and isinstance(row.get('arms'), dict):
                    for name, counts in want['arms'].items():
                        if row['arms'].get(name) != counts:
                            raise ValueError(f'Guard mismatch in row {i}, arm {name}')
        raise ValueError('Guard lineage, types, coverage or canonical encoding differs')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: reference.py ORIGINALS REPORT')
    verify(Path(sys.argv[2]).read_bytes(), expected(sys.argv[1]))
    print('PT11LM/LN OK: 9 originals, 396 LJ heads, 198 checkpoints, 13 arms each')
