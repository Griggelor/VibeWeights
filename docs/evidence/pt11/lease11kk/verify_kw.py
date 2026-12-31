"""Reconstruct question-level overlap for all six KS choices, without learner imports."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import runpy
import sys
from types import FunctionType

import numpy as np


KS = runpy.run_path(str(Path(__file__).with_name('verify_ks.py')))
KR, wire = KS['KR'], KS['wire']
MODES = ('all', 'half', 'none')


def replay(own, foreign, history):
    """Reuse the KS clock, preserving each hit set until choices are verified."""
    positions = []

    def observe(model, local, bank, test):
        samples, first, _ = local
        heads = {'own': first}
        for name, head, slots, _ in KR['KL']['variants'](model, local, bank):
            heads[name] = head
            ids = slots.tolist()
        for name, head, _ in KR['KQ']['controls'](first, bank):
            heads[name] = head
        heads.update(KR['projection'](samples, first, bank)[0])
        ordered = [heads[name] for name in KR['METHODS']]
        hits = []
        for head in ordered:
            scores = KR['KQ']['dot'](test, head)
            if scores.shape != (16, 8):
                raise ValueError('KW incomplete prediction matrix')
            hits.append({i for i, pred in enumerate(scores.argmax(axis=1)) if pred == i//2})
        positions.append(hits)
        return dict(x=KR['features'](first, bank, samples.shape[1], ids),
                    heads=[KR['stamp'](h) for h in ordered], own=len(hits[0]),
                    effects=[[len(s-hits[0]), len(hits[0]-s)] for s in hits])

    # The copy keeps the observer local to this invocation.
    base = KS['evaluate']
    evaluate = FunctionType(base.__code__, dict(base.__globals__, observe=observe))
    return evaluate(own, foreign, history), positions


def overlap(rows, positions):
    keys = product(range(28300, 28316), range(12), MODES)
    groups = {}
    for key, row, hits in zip(keys, rows, positions, strict=True):
        if (row['seed'], row['t'], row['mode']) != key or len(row['picks']) != 6:
            raise ValueError('KW unexpected KS order or choices')
        groups[key] = hits[0], [hits[j] ^ hits[0] for j in row['picks']]
    schools = []
    for seed in range(28300, 28316):
        counts = [[0]*16 for _ in range(6)]
        for t in range(12):
            trials = [groups[seed, t, mode] for mode in MODES]
            local = trials[0][0]
            if any(hit != local for hit, _ in trials):
                raise ValueError('KW changed own answers between offers')
            for selector, bins in enumerate(counts):
                # Disjoint subsets of the 16 known lesson positions.
                for i in range(16):
                    code = 8 if i in local else 0
                    for bit, (_, changes) in enumerate(trials):
                        if i in changes[selector]:
                            code |= 1 << bit
                    bins[code] += 1
        if any(sum(bins) != 192 for bins in counts):
            raise ValueError('KW missing positions')
        schools.append(dict(seed=seed, counts=counts))
    return schools


def reconstruct(manifest, own, foreign, directory):
    root = Path(directory)
    prior = (root/'kr.json').read_bytes()
    if sha256(prior).hexdigest() != KS['KR_HASH']:
        raise ValueError('KW needs the fixed KR history')
    raw = (root/'ks.json').read_bytes()
    rows, positions = replay(own, foreign, json.loads(prior)['rows'])
    KS['verify'](raw, dict(schema='vw-holdout-1', published=0, kr=KS['KR_HASH'],
                           data=manifest, rows=rows))
    return dict(schema='vw-unique-1', published=0, ks=sha256(raw).hexdigest(),
                schools=overlap(rows, positions))


def expected(original, directory):
    restored = KS['restore'](KS['KK']['inputs'](original))
    return reconstruct(*KS['reserve'](*restored), directory)


def verify(raw, result):
    if raw != wire(result) + b'\n':
        raise ValueError('KW history, local status or overlap mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit('usage: verify_kw.py KW_JSON ORIGINAL_DIRECTORY DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(*sys.argv[2:]))
    print('PT11KW OK: 16 schools, 3072 unique questions, 6 policies, 3 offers')
