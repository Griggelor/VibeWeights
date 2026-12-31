"""Rebuild PT11KL from the separated KK vectors, without learner imports."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'utility11jy'
KD = runpy.run_path(str(PRIOR / 'verify_kd.py'))
JY = KD['JY']
wire = KD['wire']
FIT = 'c7923c29760ab23abc3470cf4a5d1caddf191fbb45cf3cbd036c2280c6302b90'


def frozen_model():
    raw = (PRIOR / 'kd_fit.json').read_bytes()
    if sha256(raw).hexdigest() != FIT:
        raise ValueError('KL requires frozen KD coefficients')
    return json.loads(raw)


def variants(model, local, bank):
    """Match once. Compare three interventions with identical candidate rows."""
    ids, features = KD['inputs'](local, bank)
    active = np.flatnonzero(ids >= 0)
    if len(set(ids[active])) != len(active):
        raise ValueError('KL repeated source row')
    levels = KD['policies'](model, ids, features)['kd'][1]
    fixed = (ids >= 0).astype(np.int64)
    for name, strength in [('quarter', fixed), ('half', 2*fixed), ('kd', levels)]:
        head = local[1].copy()
        for i in np.flatnonzero(strength):
            if ids[i] < 0:
                raise ValueError('KL strength without donor')
            total = 4*head[i] + strength[i]*bank[ids[i]]
            if total.any():
                head[i] = JY['unit'](total[None])[0]
        yield name, head, ids, strength


def inputs(root):
    raw = (root / 'kk.json').read_bytes()
    record = json.loads(raw)
    if (record['schema'] != 'vw-pools-1' or type(record['published']) is not int
            or record['published'] != 0 or wire(record) + b'\n' != raw):
        raise ValueError('KL requires the canonical KK manifest')
    with np.load(root / 'pools.npz', allow_pickle=False) as pools:
        if sorted(pools.files) != ['exam', 'train']:
            raise ValueError('KL unexpected pool members')
        blocks = []
        for field, size in [('train', 36), ('exam', 10)]:
            rows = pools[field]
            if (rows.dtype != np.dtype('<i2')
                    or rows.shape != (8, 16, size, 2048) or rows.min() < 0 or rows.max() > 1024
                    or sha256(rows.astype('<i2').tobytes()).hexdigest() != record[field]):
                raise ValueError(f'KL invalid KK {field} inputs')
            blocks.append(rows.astype(np.int64))
    train, exam = blocks
    keys = set()
    for block in blocks:
        for x in block.reshape(-1, 2048):
            key = sha256(x.astype('<i2').tobytes()).digest()
            if key in keys or not x.any():
                raise ValueError('KL duplicate or empty input vector')
            keys.add(key)
    return sha256(raw).hexdigest(), train, exam


def questions(exam, stream, t):
    """Match the two feedback clocks to a common prefix of resolved lessons."""
    parts = [exam]
    for lag in (0, 2):
        for lesson in range(12):
            if max(0, lesson - lag) == t and (lag == 0 or lesson != t):
                parts.append(stream[:, 2*lesson:2*lesson+2])
    return np.vstack([part.reshape(-1, 2048) for part in parts])


def stage(model, local, native, banks, exam):
    def score(head):
        answers = KD['dot'](exam, head).argmax(axis=1)
        return [JY['digest'](head), answers.tolist()]

    own = KD['local_model'](local)
    joint = KD['fit'](np.column_stack((local, native)))
    cases = {}
    for mode, bank in banks.items():
        scores = {}
        for name, head, slots, strength in variants(model, own, bank):
            scores[name] = score(head)
            if name == 'kd':
                ids, levels = slots.tolist(), strength.tolist()
        cases[mode] = dict(revision=JY['digest'](bank), ids=ids, levels=levels, scores=scores)
    return dict(cutoff=own[2], own=score(own[1]), joint=score(joint), cases=cases)


def schools(training, exams, model):
    for seed, (train, exam) in enumerate(zip(training, exams, strict=True), 28100):
        n = len(train)//2
        drawn = np.stack([block[Random(f'kl-{seed}-{i}').sample(range(len(block)), 36)]
                          for i, block in enumerate(train)])
        teachers = [KD['fit'](drawn[s::2, :10]) for s in (0, 1)]
        for side in (0, 1):
            order = Random(f'kl-offer-{seed}-{side}').sample(range(n), n)
            banks = {}
            for mode, count in [('all', n), ('half', n//2), ('none', 0)]:
                banks[mode] = np.stack([teachers[side if j < count else 1-side][i]
                                        for j, i in enumerate(order)])
            native = drawn[side::2, :10]
            local = drawn[side::2, 10:]
            stages = []
            for t in range(13):
                exam_rows = questions(exam[side::2], local[:, 2:], t)
                stages.append(stage(model, local[:, :2*(t+1)], native, banks, exam_rows))
            yield dict(seed=seed, side=side, stages=stages)


def expected(folder):
    data, train, exam = inputs(Path(folder))
    return dict(schema='vw-window-1', published=0, data=data, fit=FIT,
                schools=list(schools(train, exam, frozen_model())))


def verify(raw, result):
    if raw != wire(result) + b'\n':
        raise ValueError('KL data, assignment, strength, head or answer mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_kl.py RECORD DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KL OK: 16 schools/sides, 208 stages, 624 offers')
