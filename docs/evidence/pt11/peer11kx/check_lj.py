"""Recompute LJ from pinned originals using thin SVD, without learner imports."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
KY = runpy.run_path(str(HERE/'verify_ky.py'))
KS, wire = KY['KS'], KY['wire']
JY = KY['KR']['KL']['JY']
KY_HASH = '6da4daf7df2a153790b96b9ee65b7dc1a4eaf59b1679de1077c5c3a226934530'
MODES = ('all', 'half', 'none')
PRIORS = ('latest', 'early', 'selected', 'partial', 'shifted')


def panel(registry, candidates, local, other, families, n, m):
    labels = KS['KK']['LABELS']
    # Unused quotas are full from the beginning, not skipped in the exclusion tally.
    limits = {i: families*(n if k in local else m if k in other else 0)
              for i, k in enumerate(labels)}
    rows, dropped = registry.select(candidates, limits)

    def partition(keys):
        return np.stack([np.split(np.asarray(rows[labels.index(k)], '<i2'), families)
                         for k in keys], axis=1)

    own, foreign = partition(local), partition(other)
    meta = dict(authors=len(registry.authors), threads=len(registry.threads), excluded=dropped,
                own=sha256(own.tobytes()).hexdigest(), foreign=sha256(foreign.tobytes()).hexdigest())
    return meta, own.astype(np.int64), foreign.astype(np.int64)


def reserve(folder):
    registry, candidates = KS['restore'](KS['KK']['inputs'](folder))
    previous = KS['reserve'](registry, candidates)[0]
    if wire(previous) != wire(KY['pinned']('ks.json', KY['KS_HASH'])['data']):
        raise ValueError('LJ prior KS split differs')
    raw = (HERE/'ky.json').read_bytes()
    if sha256(raw).hexdigest() != KY_HASH:
        raise ValueError('LJ requires the frozen KY archive')
    previous = panel(registry, candidates, (0, 1, 2, 3, 4, 7, 10, 15),
                     (5, 6, 9, 17, 18, 20, 25, 26), 9, 48, 8)[0]
    if wire(dict(kk=KS['KK_HASH'], **previous)) != wire(json.loads(raw)['data']):
        raise ValueError('LJ prior KY split differs')
    labels = KS['KK']['LABELS']
    orders = [((0,4,6,15,18,20),(1,5,9,17,25,26)),((0,4,15,17,18,20),(1,5,6,9,25,26))]
    quotas = {j:sum(132*(k in a)+30*(k in b) for a,b in orders) for j,k in enumerate(labels)}
    entries, reasons = registry.select(candidates,quotas)
    pool = {k: iter(entries[j]) for j,k in enumerate(labels)}
    def allocate(role,n):
        return np.asarray([[[next(pool[k]) for _ in range(n)] for k in order[role]]
                           for order in orders for _ in range(3)],dtype='<i2')
    own = allocate(0,44)
    foreign = allocate(1,10)
    if any(next(it,None) is not None for it in pool.values()):
        raise ValueError('unused question')
    meta = dict(authors=len(registry.authors), threads=len(registry.threads), excluded=reasons,
                own=sha256(own.tobytes()).hexdigest(),foreign=sha256(foreign.tobytes()).hexdigest())
    own, foreign = own.astype(np.int64), foreign.astype(np.int64)
    if meta['authors'] != 17752 or meta['threads'] != 17752:
        raise ValueError('LJ incomplete or overlapping groups')
    return dict(ky=KY_HASH, **meta), own, foreign


def solve(block, shifts=()):
    """Spectral ridge, retaining the part of each impulse outside the sample span."""
    c, n, d = block.shape
    x = block.reshape(-1, d).astype(float)
    y = np.eye(c).repeat(n, axis=0)
    penalty = np.einsum('ij,ij->', x, x) / len(x)
    u, s, vt = np.linalg.svd(x, full_matrices=False)
    gain = s/(s*s+penalty)
    own = vt.T @ (gain[:, None] * (u.T @ y))
    weights = own
    if shifts:
        b = np.hstack(shifts)
        response = (b - vt.T @ ((gain*s)[:, None]*(vt @ b))) / penalty
        weights = np.column_stack((own, np.tile(own, len(shifts))+response))
    rhs = x.T @ y
    if shifts:
        rhs = np.column_stack((rhs, np.tile(rhs, len(shifts))+b))
    residual = x.T @ (x @ weights) + penalty*weights - rhs
    if not np.allclose(residual, 0, atol=1e-7, rtol=0):
        raise ArithmeticError('LJ ridge residual')
    q = np.rint(weights.T*10**9).astype(np.int64)
    heads = JY['unit'](q).reshape(-1, c, d)
    if not np.array_equal(heads[0], JY['fit'](block)):
        raise ArithmeticError('LJ local SVD and Cholesky disagree')
    return own, penalty, heads


def mutual(local, bank):
    scores = (local @ bank.T).tolist()
    columns = list(zip(*scores, strict=True))
    ids = []
    for row in scores:
        best = max(row)
        j = row.index(best)
        ids.append(j if row.count(best) == 1 and columns[j].count(best) == 1
                   and max(columns[j]) == best else -1)
    return ids


def mix(own, bank, ids):
    result = own.copy()
    for i, j in enumerate(ids):
        if j >= 0:
            row = 2*own[i]+bank[j]
            if row.any():
                result[i] = JY['unit'](row[None])[0]
    return result


def hit(head, examples):
    c, n, d = examples.shape
    return (examples.reshape(-1, d) @ head.T).argmax(axis=1) == np.arange(n*c)//n


def mappings(initial, latest, bank):
    early = JY['fit'](initial[:, :2])
    ids = mutual(early, bank)
    exam = initial[:, 2:6]
    base = int(hit(early, exam).sum())
    selected = [-1]*len(bank)
    candidate = mix(early, bank, ids)
    for i, j in enumerate(ids):
        if j < 0:
            continue
        changed = early.copy()
        changed[i] = candidate[i]
        if hit(changed, exam).sum() > base:
            selected[i] = j
    cutoff = JY['JU']['calibrate'](*(JY['fit'](a) for a in np.split(initial, 2, axis=1)))
    return dict(latest=mutual(latest, bank), early=ids, selected=selected,
                partial=JY['assign'](latest, bank, cutoff), shifted=selected[-1:]+selected[:-1])


def impulse(local, penalty, bank, ids):
    b = np.zeros_like(local)
    for i, j in enumerate(ids):
        if j >= 0:
            b[:, i] = bank[j] * (penalty/2 * np.linalg.norm(local[:, i])/np.linalg.norm(bank[j]))
    return b


def metric(head, own, fixed, later):
    def score(data):
        correct, before = hit(head, data), hit(own, data)
        return [int(correct.sum()), int((correct & ~before).sum()), int((before & ~correct).sum())]

    return dict(head=JY['digest'](head), fixed=score(fixed),
                later=None if later is None else score(later))


def school(f, native, foreign):
    order = Random(f'lj-{f}').sample(range(6), 6)
    a, b = [JY['fit'](group)[order] for group in (native[:, :10], foreign)]
    banks = (a, np.vstack((a[:3], b[3:])), b)
    stream, fixed = native[:, 10:36], native[:, 36:]
    initial = stream[:, :6]
    local, penalty, heads = solve(initial)
    links = [mappings(initial, heads[0], bank) for bank in banks]
    shifts = [impulse(local, penalty, bank, ids[key])
              for bank, ids in zip(banks, links, strict=True) for key in PRIORS]
    cases = []
    for t, n in enumerate(range(6, 27, 2)):
        current = solve(stream[:, :n], shifts)[2]
        own = current[0]
        later = stream[:, n:n+2] if t < 10 else None
        baseline = metric(own, own, fixed, later)
        for pos, (mode, bank) in enumerate(zip(MODES, banks, strict=True)):
            live = mix(own, bank, mutual(own, bank))
            row = dict(f=f, mode=mode, t=t, ids=links[pos]['latest'], own=baseline,
                       live=metric(live, own, fixed, later))
            for k, name in enumerate(PRIORS):
                row[name] = metric(current[1+pos*len(PRIORS)+k], own, fixed, later)
            cases.append(row)
    return sorted(cases, key=lambda r: (MODES.index(r['mode']), r['t']))


def expected(folder):
    meta, own, foreign = reserve(folder)
    rows = [r for f, (x, y) in enumerate(zip(own, foreign, strict=True)) for r in school(f, x, y)]
    return dict(schema='vw-transfer-1', published=0, data=meta, rows=rows)


def verify(raw, result):
    if raw != wire(result)+b'\n':
        observed = json.loads(raw)
        if isinstance(observed, dict) and isinstance(observed.get('rows'), list):
            for i, (row, want) in enumerate(zip(observed['rows'], result['rows'])):
                if isinstance(row, dict):
                    for key in want:
                        if wire(row.get(key)) != wire(want[key]):
                            raise ValueError(f'LJ disagreement in row {i}, field {key}')
        raise ValueError('LJ split, coverage or canonical archive differs')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_lj.py ORIGINAL_DIRECTORY RECORD')
    verify(Path(sys.argv[2]).read_bytes(), expected(sys.argv[1]))
    print('PT11LJ OK: 9 original files, 17752 authors and threads, 198 rows, 7 heads per row')
