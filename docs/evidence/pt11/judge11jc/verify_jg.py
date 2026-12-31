"""Reproduce the full PT11JG record independently. No project imports."""
import argparse
import gzip
from hashlib import sha256
import importlib.util
import io
import json
from pathlib import Path
import random
import struct

import numpy as np

PINS = ['6ebb3d2fee246a4e99363262ddf8a00a3c41bee6014c373ed9d9216ba7f651b8',
        '3401d35f7b9df67d62c63d52859a4fbbd4df06795a8138352240008a4893ab92']
DIGITS = range(10)


def read(path):
    if path:
        raw = Path(path).read_bytes()
        if sha256(raw).hexdigest() != PINS[1]:
            raise ValueError('AV archive')
        with np.load(io.BytesIO(raw), allow_pickle=False) as arrays:
            pool = arrays['trainx'].reshape(60000, 196)
            label = arrays['trainy']
            take, counts = [], [0]*10
            for i, t in enumerate(arrays['t10ky']):
                if 700 <= counts[t] < 800:
                    take.append(i)
                counts[t] += 1
            if len(take) != 1000:
                raise ValueError('panel')
            return pool, label, arrays['t10kx'][take].reshape(-1, 196), arrays['t10ky'][take]
    folder = Path(importlib.util.find_spec('sklearn').origin).parent
    with gzip.open(folder / 'datasets/data/digits.csv.gz', 'rb') as f:
        raw = f.read()
    if sha256(raw).hexdigest() != PINS[0]:
        raise ValueError('UCI data')
    a = np.genfromtxt(io.BytesIO(raw), delimiter=',', dtype=int)
    return a[:1100, :64], a[:1100, 64], a[1100:, :64], a[1100:, 64]


def fit(x, target):
    """Primal system, independently of the learner's sample-space system."""
    origin = np.sum(x, axis=0, dtype=np.int64) / len(x)
    z = x - origin
    gram = z.T.dot(z)
    gram.flat[::len(origin)+1] += (z*z).sum()/len(z)
    w = np.linalg.solve(gram, z.T.dot(target))
    return np.round(np.vstack((w, -origin.dot(w))).T*10**7).astype(np.int64)


def tasks(matrix):
    ranks = [sorted(set(DIGITS)-{k}, key=lambda t: (-(matrix[t, k] + matrix[k, t]), t))
             for k in DIGITS]
    return {
        'fixed2': [(k, [(k+1)%10]) for k in DIGITS],
        'fixed3': [(k, sorted([(k+1)%10, (k+2)%10])) for k in DIGITS],
        'learn2': [(k, r[:1]) for k, r in enumerate(ranks)],
        'learn3': [(k, sorted(r[:2])) for k, r in enumerate(ranks)],
        'general': [(k, [j for j in DIGITS if k != j]) for k in DIGITS],
        'all45': [(k, [j]) for k in DIGITS for j in range(k+1, 10)],
    }


def train_teacher(teacher, duties):
    rows = []
    for k, others in duties:
        negative = [teacher[others[i % len(others)], i // len(others)] for i in range(24)]
        rows.append(fit(np.vstack([teacher[k], negative]), np.array([1]*24+[-1]*24)[:, None])[0])
    return np.array(rows)


def combine(donors, unique):
    sums, count = [], 0
    for group in zip(*donors, strict=True):
        different = np.unique(group, axis=0)
        sums.append(sum(different if unique else group))
        count += len(different)
    return np.array(sums), count


def margins(rows, x):
    # Exact for the test panels and int32 weights since absolute sums are < 2**53.
    return np.column_stack([x, np.ones(len(x))]).dot(rows.T)


def infer(own, duties, specialists, x):
    values = margins(own, x)
    top = values.argmax(axis=1)
    values[range(len(x)), top] = -np.inf
    alt = values.argmax(axis=1)
    path = np.zeros((len(x), 5), np.uint8)
    path[:, 0], path[:, 1] = top, alt
    if duties:
        votes = margins(specialists, x)
        # Reconstruct a pair-to-specialist table, then route by local pair.
        for j, (anchor, others) in enumerate(duties):
            for rival in others:
                match = ((top == anchor) & (alt == rival)) | ((alt == anchor) & (top == rival))
                path[match, 2] += 1
                path[match, 3] += (np.where(votes[match, j] < 0, rival, anchor) == alt[match])
    path[:, 4] = np.where(path[:, 3] > path[:, 2]/2, alt, top)
    return path


def masks(duties):
    return [[a, sum(2**b for b in rival)] for a, rival in duties]


def record(own, duties, specialists, exam, truth, matrix):
    raw = struct.pack('<4sHH', b'JG1D', exam.shape[1], len(duties))
    raw += b''.join(struct.pack('<BH', *row) for row in masks(duties))
    raw += own.astype('<i4').tobytes()
    if duties:
        raw += specialists.astype('<i4').tobytes()
    raw += sha256(raw).digest()
    path = infer(own, duties, specialists, exam)
    result = dict(bytes=len(raw), head=sha256(raw).hexdigest(), trace=sha256(path).hexdigest(),
                  hit=0, errors=[0]*10, outside=0, missed=0, failed=0, gain=0, loss=0,
                  routes=0, tied=0, votes=0, repeated=0)
    for (a, b, n, v, decision), y in zip(path.tolist(), truth.tolist(), strict=True):
        result['votes'] += n
        result['routes'] += n > 0
        result['tied'] += n > 0 and n == 2*v
        result['hit'] += decision == y
        result['errors'][y] += decision != y
        if a == y:
            result['loss'] += decision != y
        else:
            result['repeated'] += int(matrix[a,y] + matrix[y,a] > 0)
            result['outside' if b != y else 'missed' if n == 0 else
                   'gain' if decision == y else 'failed'] += 1
    return result


def compare(actual, expected, context):
    if type(actual) is not type(expected):
        raise ValueError(f'{context}: type')
    if isinstance(expected, dict):
        if set(actual) != set(expected):
            raise ValueError(f'{context}: keys')
        for k, v in expected.items():
            compare(actual[k], v, f'{context}/{k}')
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f'{context}: length')
        for i, value in enumerate(expected):
            compare(actual[i], value, f'{context}/{i}')
    elif actual != expected:
        raise ValueError(f'{context}: {actual} differs from {expected}')


def rebuild(seed, pool, labels, exam, truth, start):
    positions = [random.Random(f'jg-{seed}-{k}').sample(np.where(labels == k)[0].tolist()[start:], 83)
                 for k in DIGITS]
    rows = pool[positions]
    if len({v.tobytes() for v in np.concatenate((rows.reshape(830, -1), exam))}) != len(exam)+830:
        raise ValueError('overlap')
    def student(n):
        return fit(rows[:, 54:54+n].reshape(n*10, -1), np.eye(10).repeat(n, axis=0))
    teacher = rows[:, :24], rows[:, 24:48], rows[:, list(range(18)) + list(range(48, 54))]
    contact = rows[:, 57:77].reshape(200, -1)
    first = margins(student(3), contact).argmax(axis=1).astype('u1')
    matrix = np.zeros((10, 10), dtype=int)
    np.add.at(matrix, (np.repeat(list(DIGITS), 20), first), 1)
    before, after = student(23), student(29)
    later = rows[:, 77:].reshape(60, -1)
    out = {'seed': seed, 'first': sha256(first).hexdigest(), 'confusion': matrix.tolist(), 'arms': {}}
    for key, own in [('before', before), ('after', after)]:
        out[key] = record(own, [], None, exam, truth, matrix)
    for name, duties in tasks(matrix).items():
        a, b, c = [train_teacher(t, duties) for t in teacher]
        query = 40 + 3*len(duties)
        offer = query + 4*(1+exam.shape[1])*len(duties)
        signs = margins(a, exam) < 0
        entry = out['arms'][name] = {
            'tasks': masks(duties), 'request': query, 'offer': offer, 'conditions': {},
            'unseen': int(sum(matrix[k, r]+matrix[r, k] == 0 for k, rivals in duties for r in rivals)),
            'agreement': [int((signs == (margins(v, exam) < 0)).sum()) for v in [b, c]]}
        for mode, offers in [('clean', (a, b)), ('near', (a, b, c)),
                             ('copy', (a, b, a)), ('naive', (a, b, a))]:
            weight, count = combine(offers, mode != 'naive')
            later_path = infer(before, duties, weight, later)
            rec = entry['conditions'][mode] = {
                'transfer': len(offers)*(query + offer), 'distinct': count,
                'late': sha256(later_path).hexdigest(),
                'late_hit': int(sum(later_path[:, 4] == np.repeat(list(DIGITS), 6))),
                'before': record(before, duties, weight, exam, truth, matrix),
                'after': record(after, duties, weight, exam, truth, matrix),
                'none': out['after'],
            }
            left = [o for o in offers if not np.array_equal(o, a)]
            for key, keep in [('single', offers[1:]), ('group', left)]:
                w, _ = combine(keep, mode != 'naive')
                rec[key] = record(after, duties, w, exam, truth, matrix) if keep else out['after']
    return out


def verify(report, archive=None):
    raw = json.loads(Path(report).read_bytes())
    exams = raw.pop('schools')
    av = int(archive is not None)
    compare(raw, {'version': 1, 'data': PINS[av], 'size': [697, 1000][av]}, 'manifest')
    if type(exams) is not list or len(exams) != 8:
        raise ValueError('expected eight schools')
    data = read(archive)
    for i, school in enumerate(exams):
        seed = 27800+8*av+i
        compare(school, rebuild(seed, *data, 1000*av), str(seed))
    print('PT11JG: verified 8 schools, 976 deployment records, including routes and weights')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report')
    parser.add_argument('archive', nargs='?')
    args = parser.parse_args()
    verify(args.report, args.archive)
