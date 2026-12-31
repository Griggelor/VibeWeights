"""Reconstruct KB from raw data, primal reference fits and independent pair tables."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import runpy
import struct

import numpy as np

HERE = Path(__file__).resolve().parent
JR = runpy.run_path(str(HERE.parent/'transfer11ji'/'verify_jr.py'))
G = JR['REF']
PAIRS = list(combinations(range(10), 2))
SIZES = [1, 3, 5, 10, 20, 45]


def stamp(blob):
    return sha256(blob).hexdigest()


def binary(rows):
    # Independent JN01 bit string, little-endian across signed fields.
    stream = b'JN01'+bytes([45])+(rows.shape[1]-1).to_bytes(2, 'little')
    for row in rows.tolist():
        data, last = row[:-1], row[-1]
        width = next(k for k in range(1, 65)
                     if -(1 << (k-1)) <= min(data) and max(data) < (1 << (k-1)))
        stream += bytes([width])+last.to_bytes(8, 'little', signed=True)
        words = ''.join(format(v % (2**width), f'0{width}b') for v in data[::-1])
        stream += int(words, 2).to_bytes((len(words)+7)//8, 'little')
    return stream + sha256(stream).digest()


def deployment(own, pairs, rows):
    blob = struct.pack('<4sHH', b'JG1D', own.shape[1]-1, len(pairs))
    blob += b''.join(struct.pack('<BH', i, 2**j) for i, j in pairs)
    blob += own.astype('<i4').tobytes()+rows.astype('<i4').tobytes()
    return blob + sha256(blob).digest()


def contests(own, pairs, rows, images):
    rank = np.argsort(-G['margins'](own, images), axis=1, kind='stable')[:, :4]
    # Build a per-example directed lookup: 10 denotes no paid relationship.
    lookup = np.full((len(images), 10, 10), 10, 'u1')
    signs = G['margins'](rows, images).T < 0
    for (a, b), neg in zip(pairs, signs, strict=True):
        lookup[:, a, b] = lookup[:, b, a] = np.where(neg, b, a)
    trace = rank.tolist()
    for i, path in enumerate(trace):
        incumbent = path[0]
        used = 0
        for contender in path[1:4]:
            vote = lookup[i, contender, incumbent]
            if vote < 10:
                incumbent = vote
                used += 1
            path.extend([incumbent, used])
    if len(pairs) == 45:
        return np.column_stack((trace, signs[[pairs.index(p) for p in PAIRS]].T)).astype('u1')
    return np.array(trace, dtype='u1')


def result(trace, pred, used, truth):
    won = pred == truth
    return dict(hit=int(won.sum()), gain=int(np.count_nonzero(won & (trace[:, 0] != truth))),
                loss=int(np.count_nonzero(~won & (trace[:, 0] == truth))),
                beyond=int(np.count_nonzero(won & (trace[:, 0] != truth) & (trace[:, 1] != truth))),
                plus=int(np.count_nonzero(won & (trace[:, 4] != truth))),
                minus=int(np.count_nonzero(~won & (trace[:, 4] == truth))),
                prediction=stamp(pred.tobytes()), used=int(used))


def packed_vote(rows, exam, truth, traces):
    divisors = np.maximum(1, np.gcd.reduce(np.abs(rows[:, :-1]), axis=1))
    shortened = np.floor_divide(rows, divisors[:, None])
    out = {}
    for key, weights in [('raw', rows), ('reduced', shortened)]:
        blob = binary(weights)
        signs = G['margins'](weights, exam) < 0
        winners = np.where(signs, np.array(PAIRS)[:, 1], np.array(PAIRS)[:, 0])
        decision = np.stack([(winners == j).sum(1) for j in range(10)]).argmax(0).astype('u1')
        ballot = np.column_stack((decision, signs)).astype('u1')
        out[key] = dict(head=stamp(blob), bytes=len(blob), dots=signs.size, trace=stamp(ballot.tobytes()))
        for stage, trace in traces.items():
            if not np.array_equal(signs, trace[:, 10:]):
                raise ArithmeticError('vote drift')
            out[stage] = result(trace, decision, signs.size, truth)
    return out


def reconstruct(seed, x, y, exam, truth):
    buckets = [[] for _ in range(10)]
    for i, cls in enumerate(y):
        buckets[cls].append(i)
    block = np.stack([x[Random(f'kb-{seed}-{j}').sample(pool, 83)] for j, pool in enumerate(buckets)])
    if len(np.unique(np.vstack((block.reshape(830, -1), exam)), axis=0)) != len(exam)+830:
        raise ValueError('reused training or test image')
    duties = [(a, [b]) for a, b in PAIRS]
    donors = [G['train_teacher'](t, duties) for t in (block[:, :24], block[:, 24:48])]
    fused, _ = G['combine'](donors, True)

    def student(n):
        return G['fit'](block[:, 54:54+n].reshape(n*10, -1), np.eye(10).repeat(n, 0))

    initial, final = student(3), student(29)
    cuts = {}
    for n in (14, 20, 23):
        until = 57+n
        early = G['margins'](initial, block[:, 57:until].reshape(n*10, -1)).argmax(1)
        errors = Counter(tuple(sorted((i//n, k))) for i, k in enumerate(early))
        ranking = sorted(PAIRS, key=lambda p: -errors[p])
        indices = [PAIRS.index(p) for p in ranking]
        later = block[:, until:].reshape((26-n)*10, -1)
        labels = np.repeat(np.arange(10), 26-n)
        before = student(3+n)
        initial_hit = int((G['margins'](before, later).argmax(1) == labels).sum())
        cut = dict(early=stamp(early.astype('u1').tobytes()), order=[[a, 2**b] for a, b in ranking],
                   arms={}, curve={})
        cuts[str(n*10)] = cut
        for size in SIZES:
            path = contests(final, ranking[:size], fused[indices[:size]], exam)
            cut['curve'][str(size)] = [int((path[:, i] == truth).sum()) for i in [4, 6]]
        for arm, steps in [('ten', [10]), ('full', [45]), ('jr', SIZES)]:
            last, old = 0, initial_hit
            details = []
            for size in steps:
                batch = ranking[last:size]
                frames = [JR['wire'](batch, x.shape[1])]
                for weights in donors:
                    frames.append(JR['wire'](batch, x.shape[1], weights[indices[last:size]]))
                trace = G['infer'](before, [duties[i] for i in indices[:size]], fused[indices[:size]], later)
                if last == 0:
                    first = stamp(trace[:, 4].tobytes())
                hit = int((trace[:, 4] == labels).sum())
                details.append(dict(count=size, sent=[stamp(b) for b in frames], hit=hit, delta=hit-old,
                                    route=stamp(trace.tobytes()), bytes=sum(map(len, frames))+len(frames[0])))
                if hit < old:
                    break
                last, old = size, hit
            rec = dict(first=first, steps=details, count=size, uses=2*48*size,
                       cost=sum(d['bytes'] for d in details))
            cut['arms'][arm] = rec
            traces = {}
            for state, local, bank in [('before', before, fused), ('after', final, fused),
                                       ('single', final, donors[1]), ('none', final, fused)]:
                count = 0 if state == 'none' else size
                pairs = ranking[:count]
                rows = bank[indices[:count]]
                blob = deployment(local, pairs, rows)
                path = contests(local, pairs, rows, exam)
                record = dict(head=stamp(blob), trace=stamp(path.tobytes()),
                              bytes=len(blob), dots=(len(rows)+10)*len(exam))
                for width, k in enumerate([4, 6, 8], 2):
                    record[str(width)] = result(path, path[:, k], path[:, k+1].sum(), truth)
                rec[state] = record
                if state in ('before', 'after'):
                    traces[state] = path
            if arm == 'full':
                cut['jn'] = packed_vote(fused, exam, truth, traces)
    return dict(seed=seed, splits=cuts)


def allocation(schools, cut):
    rows = [s['splits'][cut] for s in schools]
    sizes = [r['arms']['jr']['count'] for r in rows]

    def enumerate_totals(left, index, subtotal):
        if not left:
            yield subtotal
        for n in sorted(set(left)):
            remaining = left.copy()
            remaining.remove(n)
            add = rows[index]['curve'][str(n)]
            yield from enumerate_totals(remaining, index+1, (subtotal[0]+add[0], subtotal[1]+add[1]))

    totals = list(enumerate_totals(sizes, 0, (0, 0)))
    output = {}
    for i in range(2):
        actual = sum(row['curve'][str(n)][i] for row, n in zip(rows, sizes, strict=True))
        output[str(i+2)] = dict(actual=actual, count=len(totals), total=sum(v[i] for v in totals),
                                at_least=sum(v[i] >= actual for v in totals))
    return output


def verify(record, folder=None):
    if folder is None:
        name, data = 'uci', G['read'](None)
    else:
        raw = runpy.run_path(str(HERE.parent/'transfer11ji'/'verify_inputs.py'))['read'](folder)
        name, x, y, images, labels = raw
        ids, seen = [], [0]*10
        for i, k in enumerate(labels):
            if 800 <= seen[k] < 900:
                ids.append(i)
            seen[k] += 1
        if min(seen) < 900 or min(np.bincount(y, minlength=10)) < 5000:
            raise ValueError('incomplete panel')
        data = x, y, images[ids], labels[ids]
    content = Path(record).read_bytes()
    doc = json.loads(content)
    if content != (json.dumps(doc, sort_keys=True, separators=(',', ':'))+'\n').encode():
        raise ValueError('noncanonical record')
    seed = {'uci': 28000, 'fashion': 28008, 'kmnist': 28016}[name]
    schools = [reconstruct(i, *data) for i in range(seed, seed+8)]
    expected = dict(name=name, version=1, size=len(data[-1]), schools=schools,
                    panel=stamp(bytes(data[2].astype('u1'))+bytes(data[3].astype('u1'))),
                    allocation={k: allocation(schools, k) for k in ['140', '200', '230']})
    G['compare'](doc, expected, 'PT11KB')
    print('PT11KB verified', name, '8 schools, 24 splits, 72 purchases, 288 JR and 48 JN records')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('record')
    parser.add_argument('folder', nargs='?')
    args = parser.parse_args()
    verify(args.record, args.folder)
