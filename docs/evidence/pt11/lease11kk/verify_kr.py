"""Rebuild KR lessons, heads, support signs and policy choices. No learner imports."""
from hashlib import sha256
from itertools import product
import json
from math import log2, sqrt
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


KQ = runpy.run_path(str(Path(__file__).with_name('verify_kq.py')))
KL, wire = KQ['KL'], KQ['wire']
stamp = KL['JY']['digest']
METHODS = ('own', 'quarter', 'half', 'kd', 'mutual', 'full', 'single', 'project')


def features(own, offered, n, ids):
    """Row and column uniqueness both required, even for equal scores."""
    values = np.einsum('ij,kj->ik', own, offered).tolist()
    ordered = [sorted(row, reverse=True) for row in values]
    columns = list(zip(*values, strict=True))
    mutual = 0
    for row, best in zip(values, ordered, strict=True):
        if best[0] != best[1]:
            col = columns[row.index(best[0])]
            mutual += max(col) == best[0] and col.count(best[0]) == 1
    return [n, mutual, sum(r[0] for r in ordered), max(map(max, values)),
            sum(r[0]-r[1] for r in ordered), sum(map(sum, values)), sum(j >= 0 for j in ids)]


def projection(samples, own, bank):
    """Independently quantized contrasts in canonical source order."""
    keys = [x.astype('<i4').tobytes() for x in bank]
    if (len(set(keys)) != 8 or not bank.any(axis=1).all()
            or set(keys).intersection(row.astype('<i4').tobytes() for row in own)):
        raise ValueError('KR requires eight separate KQ rows')
    rows = bank[sorted(range(8), key=keys.__getitem__)]
    responses = KQ['dot'](rows, samples.reshape(-1, 2048)).reshape(8, 8, -1)
    weights = [KQ['weights'](matrix.tolist()) for matrix in responses]
    result = {}
    for method, index in [('single', 3), ('project', 0)]:
        coeff = np.array([parts[index] for parts in weights], dtype=np.int64)
        extra = coeff.T @ rows
        total = extra + 32768*own
        total[~extra.any(axis=1)] = 0
        result[method] = KQ['normalize'](total, own)
    signs = [''.join('+' if x > 0 else '-' if x < 0 else '0' for x in w[0]) for w in weights]
    return result, signs


def lesson(model, local, bank, test, kl, kq, offset):
    samples, own, cutoff = local
    case = kl['case']
    if kl['cutoff'] != cutoff or stamp(bank) != case['revision']:
        raise ValueError('KR source or cutoff mismatch')
    heads = {'own': own}
    for name, head, slots, strength in KL['variants'](model, local, bank):
        if slots.tolist() != case['ids'] or (name == 'kd' and strength.tolist() != case['levels']):
            raise ValueError('KR JU or KD selection mismatch')
        heads[name] = head
    for name, head, _ in KQ['controls'](own, bank):
        heads[name] = head
    more, signs = projection(samples, own, bank)
    heads.update(more)
    if [8-s.count('0') for s in signs] != kq['project'][2]:
        raise ValueError('KR support differs from KQ')

    # Only the next 16 answers count. Never score the 80 held-out KL questions.
    scores = {'own': kl['own'], **case['scores']}
    right = []
    for name in METHODS:
        ref, start = (scores[name], 80) if name in scores else (kq[name], offset)
        answers = KQ['dot'](test, heads[name]).argmax(axis=1).tolist()
        if stamp(heads[name]) != ref[0] or answers != ref[1][start:start+16]:
            raise ValueError(f'KR deployment mismatch in {name}')
        right.append({i for i, pred in enumerate(answers) if pred == i//2})
    effects = [[len(hit-right[0]), len(right[0]-hit)] for hit in right]
    return dict(x=features(own, bank, samples.shape[1], case['ids']), signs=signs, effects=effects)


def observations(train, earlier, projected):
    model = KL['frozen_model']()
    for pos, blocks in enumerate(train):
        seed = 28100+pos
        rows = np.stack([block[Random(f'kl-{seed}-{k}').sample(range(36), 36)]
                         for k, block in enumerate(blocks)])
        teachers = [KQ['fit'](rows[i::2, :10]) for i in range(2)]
        for side in range(2):
            order = Random(f'kl-offer-{seed}-{side}').sample(range(8), 8)
            lhs, rhs = [teachers[i][order] for i in (side, 1-side)]
            refs = [archive['schools'][2*pos+side] for archive in (earlier, projected)]
            if any((ref['seed'], ref['side']) != (seed, side) for ref in refs):
                raise ValueError('KR school or side mismatch')
            stream = rows[side::2, 10:]
            for t in range(12):
                width = 2*t+2
                local = KL['KD']['local_model'](stream[:, :width])
                lesson_x = stream[:, width:width+2].reshape(16, 2048)
                old, new = [ref['stages'][t] for ref in refs]
                for mode, cut in [('all', 8), ('half', 4), ('none', 0)]:
                    bank = np.vstack([lhs[:cut], rhs[cut:]])
                    kl = dict(own=old['own'], cutoff=old['cutoff'], case=old['cases'][mode])
                    result = lesson(model, local, bank, lesson_x, kl, new[mode], 80 if t == 0 else 0)
                    yield dict(seed=seed, side=side, t=t, mode=mode, **result)


def design(row):
    n, m, best, largest, gaps, total, accepted = row['x']
    unit = 32768**2
    return [log2(n), m/8, best/(8*unit), largest/unit, gaps/(8*unit), total/(64*unit), accepted/8]


def predict(previous, targets, width):
    """Augment with explicit penalty rows. Include an unpenalized intercept."""
    if not previous:
        return np.zeros((len(targets), 8, 2))
    x = np.array(list(map(design, previous)))[:, :width]
    test = np.array(list(map(design, targets)))[:, :width]
    y = np.array([r['effects'] for r in previous], dtype=float).reshape(len(x), 16)
    keep = np.ptp(x, axis=0) > 0
    x = x[:, keep]
    center = x.mean(axis=0)
    scale = np.linalg.norm(x-center, axis=0)/sqrt(len(x))
    train = np.column_stack((np.ones(len(x)), (x-center)/scale))
    queries = np.column_stack((np.ones(len(test)), (test[:, keep]-center)/scale))
    penalty = np.eye(train.shape[1])[1:]*sqrt(len(x)/7)
    a = np.vstack([train, penalty])
    b = np.vstack([y, np.zeros((len(penalty), 16))])
    model, _, rank, _ = np.linalg.lstsq(a, b, rcond=None)
    if rank != a.shape[1] or not np.allclose(a.T @ (a @ model-b), 0, atol=1e-8):
        raise ArithmeticError('KR fit residual')
    return np.maximum(0, queries @ model).reshape(len(test), 8, 2)


def decisions(rows):
    for seed in range(28100, 28108):
        held = [row for row in rows if row['seed'] == seed]
        prior = [row for row in rows if row['seed'] < seed]
        others = [row for row in rows if row['seed'] != seed]
        all_picks = []
        for history in (prior, others):
            forecasts = [predict(history, held, width) for width in (7, 1, 0)]
            for price, values in product((1, 4), forecasts):
                score = np.round(values[:, :, 0]-price*values[:, :, 1], 9)
                all_picks.append(score.argmax(axis=1))
        for row, choices in zip(held, np.column_stack(all_picks), strict=True):
            yield dict(row, picks=choices.tolist())


def expected(folder):
    root = Path(folder)
    signature, training, _ = KL['inputs'](root)
    raw, other = [(root/name).read_bytes() for name in ('kl.json', 'kq.json')]
    earlier, projected = json.loads(raw), json.loads(other)
    if (earlier['data'] != signature or earlier['fit'] != KL['FIT']
            or sha256(raw).hexdigest() != projected['kl']
            or earlier['schema'] != 'vw-window-1' or projected['schema'] != 'vw-projection-1'
            or any(len(a['schools']) != 16 or a['published'] != 0 for a in (earlier, projected))
            or wire(earlier)+b'\n' != raw or wire(projected)+b'\n' != other):
        raise ValueError('KR archive lineage mismatch')
    rows = list(observations(training, earlier, projected))
    return dict(schema='vw-choice-1', published=0, kq=sha256(other).hexdigest(),
                rows=list(decisions(rows)))


def verify(raw, result):
    if raw != wire(result)+b'\n':
        raise ValueError('KR features, signs, effects or policy choices mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_kr.py RECORD DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KR OK: 576 rows, 4608 deployments, 6912 choices')
