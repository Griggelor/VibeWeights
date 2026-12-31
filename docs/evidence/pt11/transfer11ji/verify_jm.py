"""Recompute PT11JM from source images without importing any project learner."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import struct

import numpy as np

HERE = Path(__file__).resolve().parent
REF = runpy.run_path(str(HERE.parent/'judge11jc'/'verify_jg.py'))
CLASSES = range(10)


def requests(c):
    result = REF['tasks'](c)
    counts = sorted((-(int(c[i, j])+int(c[j, i])), i, j)
                    for i in CLASSES for j in range(i+1, 10))
    cumulative = np.cumsum([-n for n, _, _ in counts])
    k = 0 if not cumulative[-1] else min(10, 1 + int(np.searchsorted(cumulative, cumulative[-1]/2)))
    result['ranked'] = [(i, [j]) for _, i, j in counts[:10]]
    result['sparse'] = result['ranked'][:k]
    result['matched'] = [(i, [(i+1) % 10]) for i in range(k)]
    return result


def offer(duties, values):
    raw = struct.pack('<4sHH', b'JG1A', values.shape[1]-1, len(duties))
    raw += b''.join(struct.pack('<BH', *row) for row in REF['masks'](duties))
    raw += values.astype('<i4').tobytes()
    return sha256(raw + sha256(raw).digest()).hexdigest()


def retain(duties, path, truth, policy):
    if policy == 'all':
        return list(range(len(duties)))
    net = {}
    for (first, second, _, _, answer), label in zip(path.tolist(), truth.tolist(), strict=True):
        key = frozenset((first, second))
        net[key] = net.get(key, 0) + int(answer == label) - int(first == label)
    full = sum(net.values())
    if policy == 'global':
        return list(range(len(duties))) if full > 0 else []
    return [i for i, (a, (b,)) in enumerate(duties)
            if (net.get(frozenset((a, b)), 0) or full) > 0]


def rebuild(seed, x, y, exam, truth):
    blocks = np.array([x[Random(f'jg-{seed}-{k}').sample(np.where(y == k)[0].tolist(), 83)]
                       for k in CLASSES])
    if len(set(map(bytes, np.vstack([blocks.reshape(830, -1), exam])))) != len(exam)+830:
        raise ValueError('duplicate split')

    def own(n):
        return REF['fit'](blocks[:, 54:54+n].reshape(n*10, -1), np.eye(10).repeat(n, axis=0))

    predictions = REF['margins'](own(3), blocks[:, 57:77].reshape(200, -1)).argmax(1)
    c = np.zeros((10, 10), dtype=int)
    np.add.at(c, (np.repeat(list(CLASSES), 20), predictions), 1)
    before, after = own(23), own(29)
    later = blocks[:, 77:].reshape(60, -1)
    labels = np.repeat(list(CLASSES), 6)
    teachers = blocks[:, :24], blocks[:, 24:48], blocks[:, list(range(18)) + list(range(48, 54))]
    memo = {}

    def record(local, duties, weights):
        key = (local.tobytes(), str(duties), weights.tobytes() if duties else b'')
        if key not in memo:
            memo[key] = REF['record'](local, duties, weights, exam, truth, c)
        return memo[key]

    result = {'seed': seed, 'first': sha256(predictions.astype('u1')).hexdigest(),
              'confusion': c.tolist(), 'arms': {}, 'before': record(before, [], None),
              'after': record(after, [], None)}
    for arm, tasks in requests(c).items():
        teachers_rows = [REF['train_teacher'](t, tasks) for t in teachers] if tasks else []
        ask = (40+3*len(tasks)) if tasks else 0
        reply = ask + 4*(x.shape[1]+1)*len(tasks)
        row = result['arms'][arm] = dict(tasks=REF['masks'](tasks), request=ask, offer=reply,
                                         sent=[offer(tasks, r) for r in teachers_rows], conditions={})
        for n in (2, 3):
            entry = row['conditions']['clean' if n == 2 else 'near'] = {
                'transfer': n*(ask+reply), 'none': result['after']['head']}
            if n == 2:
                entry['copy_transfer'] = 3*(ask+reply)
            for start in range(2):
                fused = REF['combine'](teachers_rows[start:n], True)[0]
                path = REF['infer'](before, tasks, fused, later)
                if start == 0:
                    entry.update(late=sha256(path).hexdigest(),
                                 late_hit=int((path[:, 4] == labels).sum()),
                                 before=record(before, tasks, fused))
                policies = {'sparse': ('all', 'guard', 'global'), 'ranked': ('all', 'guard'),
                            'learn2': ('all', 'guard')}.get(arm, ('all',))
                for policy in policies:
                    idx = retain(tasks, path, labels, policy)
                    out = record(after, [tasks[i] for i in idx], fused[idx])
                    entry.setdefault(policy, {})['single' if start else 'after'] = out
    result['distinct'] = len(memo)
    return result


def verify(report, directory=None):
    raw = Path(report).read_bytes()
    doc = json.loads(raw)
    if (json.dumps(doc, sort_keys=True, separators=(',', ':'))+'\n').encode() != raw:
        raise ValueError('noncanonical evidence')
    if directory is None:
        name, data = 'uci', REF['read'](None)
    else:
        name, *data = runpy.run_path(str(HERE/'verify_inputs.py'))['load'](directory, 'jm')
    seed = {'uci': 27700, 'fashion': 27708, 'kmnist': 27716}[name]
    expected = dict(name=name, version=1, size=697 if name == 'uci' else 1500,
                    schools=[rebuild(seed+i, *data) for i in range(8)])
    REF['compare'](doc, expected, 'PT11JM')
    print('PT11JM', name, 'verified', sum(s['distinct'] for s in doc['schools']), 'unique deployments')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', nargs='?', default=HERE/'jm.json')
    parser.add_argument('directory', nargs='?')
    args = parser.parse_args()
    verify(args.record, args.directory)
