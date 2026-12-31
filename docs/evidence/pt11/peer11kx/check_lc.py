"""Reconstruct the LC split, paid tasks, deployments and vote counts from IDX."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


PT = Path(__file__).resolve().parents[1]
KP = runpy.run_path(str(PT/'lease11kk'/'verify_kp.py'))
READ = runpy.run_path(str(PT/'transfer11ji'/'verify_inputs.py'))['read']
KE, KB, G = KP['KE'], KP['KB'], KP['G']
stamp = KP['stamp']


def recover(name, labels):
    # Work in class-local positions, including the offset of JD and JH.
    shift = {'fashion': 0, 'kmnist': 8}[name]
    groups = [[] for _ in range(10)]
    for i, label in enumerate(labels):
        groups[label].append(i)
    sizes, order = [], np.empty((8, 10, 195), dtype='<i4')
    for k, ids in enumerate(groups):
        if len(ids) != 6000:
            raise ValueError('LC requires 6000 images per class')
        forbidden = set(range(1000))
        for n in range(8):
            for prefix, start in [('jd', 27624), ('jd', 27648), ('jh', 27732)]:
                rng = Random(f'{prefix}-{start+shift+n}-{k}')
                forbidden.update(rng.sample(range(1000, 6000), 93))
            for prefix, start in [('jg', 27708), ('jr', 27824), ('kb', 28008), ('ke', 28032)]:
                rng = Random(f'{prefix}-{start+shift+n}-{k}')
                forbidden.update(rng.sample(range(6000), 83))
        forbidden.update(Random(f'kp-{28208+shift}-{k}').sample(range(6000), 760))
        available = sorted(set(range(6000)) - forbidden)
        sizes.append(len(available))
        positions = Random(f'lc-{name}-{k}').sample(available, 1560)
        order[:, k] = np.asarray([ids[j] for j in positions]).reshape(8, 195)
    return sizes, order


def reconstruct(seed, block):
    exam = block[:, 95:].reshape(1000, 196)
    truth = np.arange(1000)//100
    ref = KP['rebuild'](seed, block[:, :95], exam, truth)
    final = ref['after']
    tasks = [(a, mask.bit_length()-1) for a, mask in ref['tasks']]
    own = G['fit'](block[:, 48:95].reshape(470, 196), np.eye(10).repeat(47, axis=0))
    duties = [(a, [b]) for a, b in tasks]
    banks = [G['train_teacher'](block[:, j:j+24], duties) for j in (0, 24)]
    merged = G['combine'](banks, True)[0]
    compact = KB['deployment'](own, tasks, merged)
    local = KB['deployment'](own, [], np.empty((0, 197), int))
    body = b'KE01'+bytes([2, 0, 0])+local+b''.join(KE['wire'](tasks, 196, b) for b in banks)
    consent = body + sha256(body).digest()
    route = KB['contests'](own, tasks, merged, exam)
    first = 2*int(route[:, 5].sum())
    left = int((route[:, 7]-route[:, 5]).sum())
    right = 0
    votes = G['margins'](banks[0], exam)
    for i, path in enumerate(route.tolist()):
        if path[7] > path[5]:
            pair = tuple(sorted([path[2], path[4]]))
            winner = pair[int(votes[i, tasks.index(pair)] < 0)]
            right += int(winner == path[2])

    prior = KE['replay'](own, tasks, banks, exam)
    scores = G['margins'](own, exam)
    a, two, three, both = prior[:, (0, 1, 2, 7)].T
    gap = scores.max(axis=1)-scores[np.arange(len(exam)), route[:, 2]]
    groups = 2*(both != two) + (4*gap <= np.ptp(scores, axis=1))
    choices = [np.where((m >> groups) & 1, three, two) for m in final['masks']]
    trace = np.column_stack((a, two, three, both, *choices)).astype('u1')
    if stamp(bytes(trace)) != final['trace']:
        raise ValueError('LC reference trace differs from KP')
    paired = {key: [int(((p == truth) & (two != truth)).sum()),
                    int(((p != truth) & (two == truth)).sum())]
              for key, p in zip(KP['KEYS'], trace.T, strict=True)}
    return dict(seed=seed, early=ref['early'], tasks=ref['tasks'],
                commits=[r['commit'] for r in ref['lessons']], packets=ref['packets'],
                transfer=ref['transfer'], uses=ref['uses'], order_dots=2000,
                kp_lesson_dots=sum(line['dots'] for line in ref['lessons']),
                heads=[stamp(local), stamp(compact), stamp(consent), final['head']],
                sizes=[len(local), len(compact), len(consent), final['bytes']],
                dots=[10000, 20000, 30000, 30000],
                selective=dict(local=10000, first=first, left=left, right=right),
                paired=paired, arms=final['arms'], trace=final['trace'])


def expected(folder):
    name, x, y, _, _ = READ(folder)
    sizes, order = recover(name, y)
    blocks = x[order]
    if len(np.unique(blocks.reshape(-1, 196), axis=0)) != 15600:
        raise ValueError('LC repeated image')
    start = {'fashion': 28400, 'kmnist': 28408}[name]
    return dict(schema='vw-images-1', published=0, name=name, available=sizes,
                split=stamp(bytes(order)), exam=stamp(bytes(blocks[:, :, 95:])),
                schools=[reconstruct(i, b) for i, b in enumerate(blocks, start)])


def verify(raw, result):
    if raw != (json.dumps(result, sort_keys=True, separators=(',', ':'))+'\n').encode():
        G['compare'](json.loads(raw), result, 'PT11LC')
        raise ValueError('LC noncanonical archive')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: check_lc.py RECORD IMAGE_DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11LC OK: 8 disjoint schools, 8000 held-out images, 48 sealed lessons')
