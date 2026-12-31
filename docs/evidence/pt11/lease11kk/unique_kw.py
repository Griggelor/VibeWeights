"""Recount distinct KS questions. Emit only per-school and per-selector histograms."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import holdout11ks as ks


def school(seed, native, foreign, model, selectors):
    """Observe actual KS predictions. Compare only simultaneous offers of one lesson."""
    captured = []
    original = ks.predict

    def trace(batch, weights):
        result = original(batch, weights)
        captured.append((ks.kl.jo.stamp(weights), result[0].copy()))
        return result

    counts = np.zeros((6, 16), dtype=np.int64)
    rows = []
    gold = np.arange(16)//2
    expected = product(range(12), ('all', 'half', 'none'))
    with patch.object(ks, 'predict', trace):
        for (t, mode), row in zip(expected, ks.school(seed, native, foreign, model, selectors), strict=True):
            if (seed, t, mode) != (row['seed'], row['t'], row['mode']) or len(captured) != 9:
                raise ValueError('unexpected KS schedule or forecast count')
            primary, *audit = captured
            captured.clear()
            picks = row['picks']
            if ([key for key, _ in audit] != row['heads'] or primary[0] != row['heads'][picks[0]]
                    or not np.array_equal(primary[1], audit[picks[0]][1])):
                raise ValueError('unbound KS predictions')
            hits = np.stack([answers for _, answers in audit]) == gold
            if mode == 'all':
                own = hits[0].copy()
                masks = np.zeros((6, 16), dtype=np.int64)
            if not np.array_equal(own, hits[0]) or int(own.sum()) != row['own']:
                raise ValueError('different local reference across KS offers')
            effects = np.stack(((hits & ~own).sum(axis=1), (~hits & own).sum(axis=1)), axis=1)
            if effects.tolist() != row['effects']:
                raise ValueError('different KS repairs or harms')
            masks += {'all': 1, 'half': 2, 'none': 4}[mode]*(hits[picks] != own)
            if mode == 'none':
                for target, values in zip(counts, masks+8*own, strict=True):
                    target += np.bincount(values, minlength=16)
            rows.append(row)
    if captured or not (counts.sum(axis=1) == 192).all():
        raise ValueError('incomplete KW school')
    return rows, dict(seed=seed, counts=counts.tolist())


def run(originals, folder):
    raw = (folder/'ks.json').read_bytes()
    selectors = ks.policies((folder/'kr.json').read_bytes())
    model = ks.kl.kd.load(ks.kl.kd.ARCHIVE/'kd_fit.json')
    data, native, foreign = ks.pools.build(originals)
    rows, schools = [], []
    for seed, local, other in zip(range(28300, 28316), native, foreign, strict=True):
        records, histogram = school(seed, local, other, model, selectors)
        rows.extend(records)
        schools.append(histogram)
    expected = dict(schema='vw-holdout-1', published=0, kr=ks.KR, data=data, rows=rows)
    if ks.kl.jo.wire(expected)+b'\n' != raw:
        raise ValueError('KS replay differs from the original archive')
    return dict(schema='vw-unique-1', published=0, ks=sha256(raw).hexdigest(), schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: unique_kw.py ORIGINAL_DIRECTORY DIRECTORY')
    sys.stdout.buffer.write(ks.kl.jo.wire(run(*map(Path, sys.argv[1:])))+b'\n')
