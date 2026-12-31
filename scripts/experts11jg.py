"""Research CLI. Use pinned UCI data by default or pass the AV digits.npz."""
import argparse
import gzip
from hashlib import sha256
import importlib.util
import io
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from vibeweights import experts11jg as lab, portable11jg as portable

UCI = '6ebb3d2fee246a4e99363262ddf8a00a3c41bee6014c373ed9d9216ba7f651b8'
AV = '3401d35f7b9df67d62c63d52859a4fbbd4df06795a8138352240008a4893ab92'


def digest(data):
    return sha256(data).hexdigest()


def load(path):
    if path is None:
        spec = importlib.util.find_spec('sklearn')
        if spec is None:
            raise RuntimeError('scikit-learn data needed for UCI')
        raw = gzip.decompress((Path(spec.origin).parent/'datasets/data/digits.csv.gz').read_bytes())
        if digest(raw) != UCI:
            raise ValueError('wrong UCI data')
        table = np.loadtxt(io.BytesIO(raw), delimiter=',', dtype=np.int64)
        return table[:1100, :-1], table[:1100, -1], table[1100:, :-1], table[1100:, -1]
    raw = Path(path).read_bytes()
    if digest(raw) != AV:
        raise ValueError('wrong AV release')
    with np.load(io.BytesIO(raw), allow_pickle=False) as data:
        x, y, exam, truth = (data[key].astype(np.int64)
                             for key in ('trainx', 'trainy', 't10kx', 't10ky'))
    ids = sorted(i for k in range(10) for i in np.flatnonzero(truth == k)[700:800])
    if len(ids) != 1000:
        raise ValueError('incomplete panel')
    return x.reshape(len(x), -1), y, exam[ids].reshape(1000, -1), truth[ids]


def split(seed, x, y, offset, exam):
    indices = [Random(f'jg-{seed}-{k}').sample(np.flatnonzero(y == k).tolist()[offset:], 83)
               for k in range(10)]
    block = x[indices]
    if len(np.unique(np.vstack((block.reshape(830, -1), exam)), axis=0)) != 830 + len(exam):
        raise ValueError('duplicate examples')
    def part(lo, hi):
        return block[:, lo:hi].reshape(-1, x.shape[1]), np.repeat(np.arange(10), hi-lo)
    related = np.concatenate((block[:, :18], block[:, 48:54]), axis=1)
    return (block[:, :24], block[:, 24:48], related), part(54, 57), part(57, 77), part(77, 83)


def isolated(packets, exam):
    """No examiner labels or training material sent to this process."""
    with TemporaryDirectory() as root:
        path = Path(root)
        shutil.copyfile(portable.__file__, path/'apply.py')
        np.save(path/'exam.npy', exam, allow_pickle=False)
        frames = b''.join(len(data).to_bytes(4, 'little') + data for data in packets)
        raw = subprocess.check_output(
            [sys.executable, '-I', '-B', '-W', 'error', 'apply.py', str(len(packets))],
            cwd=root, input=frames, timeout=90)
    result = np.frombuffer(raw, np.uint8).reshape(len(packets), len(exam), 5)
    for packet, route in zip(packets, result, strict=True):
        if not np.array_equal(route, portable.apply(packet, exam)):
            raise ArithmeticError('isolated classifier differs')
    return result


def metrics(truth, route, confusion):
    first, second, used, switch, chosen = route.T
    wrong = first != truth
    possible = wrong & (second == truth)
    routed = used > 0
    recurrence = (confusion + confusion.T)[truth, first] > 0
    count = lambda mask: int(mask.sum())
    return {
        'hit': count(chosen == truth),
        'errors': np.bincount(truth[chosen != truth], minlength=10).tolist(),
        'outside': count(wrong & ~possible),
        'missed': count(possible & ~routed),
        'failed': count(possible & routed & (chosen != truth)),
        'gain': count(wrong & (chosen == truth)),
        'loss': count(~wrong & (chosen != truth)),
        'routes': count(routed),
        'tied': count(routed & (switch*2 == used)),
        'votes': count(used),
        'repeated': count(wrong & recurrence),
        'trace': digest(route.tobytes()),
    }


def agreement(offers, exam):
    signs = []
    for packet in offers:
        _, _, rows = portable.decode(packet, b'JG1A')
        signs.append(exam @ rows[:, :-1].T + rows[:, -1] >= 0)
    return [int(np.sum(signs[0] == other)) for other in signs[1:]]


def school(seed, x, y, exam, truth, offset):
    donors, start, experiences, late = split(seed, x, y, offset, exam)
    decisions, confusion = lab.observe(start, experiences)
    own = tuple(np.concatenate(pair) for pair in zip(start, experiences, strict=True))
    earlier = lab.local(*own)
    packets, records, updates = [], [], []

    def queue(packet, record, name):
        packets.append(packet)
        record[name] = {'bytes': len(packet), 'head': digest(packet)}
        records.append(record[name])

    result = {'seed': seed, 'confusion': confusion.tolist(), 'first': digest(decisions.tobytes()),
              'arms': {}}
    d = x.shape[1]
    queue(portable.encode(b'JG1D', d, (), earlier), result, 'before')
    for arm, tasks in lab.requests(confusion).items():
        query = portable.encode(b'JG1Q', d, tasks)
        a, b, near = (lab.teach(query, group) for group in donors)
        unseen = sum(confusion[i, j]+confusion[j, i] == 0
                     for i, mask in tasks for j in range(10) if mask & (1 << j))
        row = result['arms'][arm] = {
            'tasks': tasks, 'unseen': int(unseen), 'agreement': agreement((a, b, near), exam),
            'offer': len(a), 'request': len(query), 'conditions': {},
        }
        for state, offers in (('clean', (a, b)), ('near', (a, b, near)),
                              ('copy', (a, b, a)), ('naive', (a, b, a))):
            receiver = lab.Receiver(query, offers)
            prior, unique = receiver.fuse(earlier, deduplicate=state != 'naive')
            if state == 'clean':
                baseline = prior
            if state == 'copy' and prior != baseline:
                raise ArithmeticError('copy bias before learning')
            prediction = portable.apply(prior, late[0])
            rec = row['conditions'][state] = {
                'distinct': unique, 'transfer': len(offers)*len(query)+sum(map(len, offers)),
                'late': digest(prediction.tobytes()), 'late_hit': int(sum(prediction[:, 4] == late[1])),
            }
            queue(prior, rec, 'before')
            updates.append((state, rec, receiver))

    # No later labels are used for estimation prior to this point.
    revised = lab.local(*(np.concatenate(pair) for pair in zip(own, late, strict=True)))
    fallback = portable.encode(b'JG1D', d, (), revised)
    queue(fallback, result, 'after')
    for state, rec, receiver in updates:
        offers = receiver.offers
        mask = state != 'naive'
        after = receiver.fuse(revised, deduplicate=mask)[0]
        if state == 'clean':
            baseline = after
        if state == 'copy' and after != baseline:
            raise ArithmeticError('copy bias after learning')
        queue(after, rec, 'after')
        empty = receiver
        while empty.offers:
            empty = empty.without(0)
        for name, kept, expected in (
                ('single', receiver.without(0), offers[1:]),
                ('group', receiver.without(0, copies=True), tuple(v for v in offers if v != offers[0])),
                ('none', empty, ())):
            actual = kept.fuse(revised, deduplicate=mask)[0]
            rebuilt = lab.Receiver(receiver.request, expected[::-1]).fuse(revised, deduplicate=mask)[0]
            if actual != rebuilt or (name == 'none' and actual != fallback):
                raise ArithmeticError('residual contribution')
            queue(actual, rec, name)
        reverse = lab.Receiver(receiver.request, offers[::-1])
        if reverse.fuse(revised, deduplicate=mask)[0] != after:
            raise ArithmeticError('order dependence')
    routes = isolated(packets, exam)
    for record, route in zip(records, routes, strict=True):
        record.update(metrics(truth, route, confusion))
    return result


def run(path=None):
    data = load(path)
    first, skip = (27800, 0) if path is None else (27808, 1000)
    return {'version': 1, 'data': UCI if path is None else AV, 'size': len(data[2]),
            'schools': [school(seed, *data, skip) for seed in range(first, first+8)]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', nargs='?', type=Path)
    print(json.dumps(run(parser.parse_args().archive), sort_keys=True, separators=(',', ':')))
