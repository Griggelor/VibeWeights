"""Reconstruct the KF trial in feature space, without importing learner modules."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import struct
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
js = runpy.run_path(str(HERE.parent/'transfer11ji/verify_js.py'))
jo = js['jo']
wire = jo['wire']
FEATURES = 'jo-ascii-word4-trigram1-crc32-2048-l2-1024-v1'
CASES = {'partial':{'A':[0,7], 'B':[1,2,3,6,9,10,20,27,69]},
         'foreign':{'A':[7,11], 'B':[6,9,10,20,27,31,45,64,69]}}


def digest(raw):
    return sha256(raw).hexdigest()


def pack(rows):
    return struct.pack('<4sII', b'JO01', len(rows), 2048)+rows.astype('<i4').tobytes()


def envelope(name, content):
    data = dict(format=name, features=FEATURES, data=content)
    return wire(dict(data, sha256=digest(wire(data))))+b'\n'


def regression(blocks):
    x = np.concatenate(blocks).astype(float)
    gram = x.T@x
    gram.flat[::2049] += (x*x).sum()/len(x)
    rhs = np.stack([block.sum(axis=0) for block in blocks])
    coefficients = np.linalg.solve(gram, rhs.T).T
    return jo['normalize'](np.rint(coefficients*10**9).astype(np.int64))


def calibration(first, second):
    scores = first @ second.T
    positives, negatives = [], []
    for grid in (scores, scores.T):
        for i, row in enumerate(grid.tolist()):
            positives.append(row.pop(i))
            negatives.append(max(row))
    values = set(positives+negatives)
    def quality(t):
        return sum(x > t for x in positives)+sum(y <= t for y in negatives), t
    return max(0, max(values | {min(values)-1}, key=quality))


def evaluate(local, banks, questions, limit, *, diagnostic=False):
    def winner(vector, cutoff):
        scores = vector.tolist()
        highest = max(scores)
        return scores.index(highest) if highest > cutoff and scores.count(highest) == 1 else None
    own = local[0]
    seen = {tuple(row) for row in own}
    links = {}
    copies = comparisons = 0
    sums = own.copy()
    for key in sorted(banks):
        incoming = banks[key]
        links[key] = [-1]*len(own)
        common = set()
        for index, source in enumerate(local):
            scores = source @ incoming.T
            comparisons += scores.size
            found = set()
            cutoff = 0 if diagnostic and index else limit
            for pos, column in enumerate(scores.T):
                i = winner(column, cutoff)
                if i is not None and winner(scores[i], cutoff) == pos:
                    found.add((i, pos))
            common = common & found if index else found
        for i, pos in sorted(common):
            row = incoming[pos]
            if tuple(row) in seen:
                copies += 1
            else:
                links[key][i] = pos
                sums[i] += row
                seen.add(tuple(row))
    for k in range(len(own)):
        if any(slots[k] >= 0 for slots in links.values()):
            sums[k] = jo['normalize'](sums[k:k+1])[0]
    head = pack(sums)
    names = [f'c{k:02}' for k in range(5)]
    metadata = envelope('jv-classes-v1', dict(head=digest(head), names=names))
    return dict(links=links, copies=copies, products=comparisons, cutoff=limit,
                answers=(questions @ sums.T).argmax(axis=1).tolist(), head=digest(head),
                deploy_bytes=len(head)+len(metadata))


def school(train, questions, seed):
    chosen = sorted(set(range(5)) | {k for pair in CASES.values() for ids in pair.values() for k in ids})
    indices = {k:Random(f'kf-{seed}-{k}').sample(range(len(train[k])), 30) for k in chosen}
    blocks = [train[k][indices[k][:6+k]] for k in range(5)]
    own = regression(blocks)
    partitions = [sorted(group, key=lambda x:x.astype('<i2').tobytes()) for group in blocks]
    directions = [jo['normalize'](np.stack([np.sum(g[r::2], axis=0) for g in partitions]))
                  for r in range(2)]
    limit = calibration(*directions)
    second_limit = calibration(*(regression([np.stack(g[side::2]) for g in partitions])
                                 for side in range(2)))
    local = [own, *directions]
    cases = {}
    for case, sources in CASES.items():
        packets, matrices = {}, {}
        for line, ids in sources.items():
            start = 10 if line == 'A' else 20
            rows = regression([train[k][indices[k][start:start+8+k%3]] for k in ids])
            order = sorted(range(len(ids)), key=lambda i:rows[i].astype('<i4').tobytes())
            bank = rows[order]
            blob = envelope('jv-source-v1', b64encode(pack(bank)).decode())
            matrices[digest(blob)] = bank
            packets[line] = dict(key=digest(blob), size=len(blob), order=[ids[i] for i in order])
        heads = {}
        for mode in ('A', 'B', 'AB'):
            keys = [packets[line]['key'] for line in mode]
            banks = {key:matrices[key] for key in keys}
            heads[mode] = dict(guarded=evaluate(local, banks, questions, limit),
                               mutual=evaluate([own], banks, questions, 0),
                               regression=evaluate(local, banks, questions, second_limit, diagnostic=True))
        cases[case] = dict(heads=heads, packets=packets)
    return dict(seed=seed, split=digest(wire(indices)), local=evaluate(local, {}, questions, limit),
                cases=cases)


def compare(expected, raw):
    if wire(expected)+b'\n' != raw:
        raise ValueError('KF archive differs from independent reconstruction')


def verify(folder, path):
    train, exam = js['corpus'](folder)
    questions = np.concatenate([g[:16] for g in exam[:5]])
    expected = dict(schema='vw-banking-kf-1', files=js['FILES'],
                    schools=[school(train, questions, seed) for seed in range(82000, 82004)])
    raw = Path(path).read_bytes()
    compare(expected, raw)
    for field in ('answers', 'cutoff', 'links', 'copies', 'products', 'head', 'deploy_bytes', 'order'):
        trial = json.loads(raw)
        case = trial['schools'][0]['cases']['partial']
        state = case['heads']['AB']['regression']
        if field == 'answers':
            state[field][0] = (state[field][0]+1) % 5
        elif field == 'links':
            slots = next(iter(state[field].values()))
            slots[0] = (-1 if slots[0] >= 0 else 0)
        elif field == 'head':
            state[field] = '0'*64
        elif field == 'order':
            case['packets']['B']['order'].reverse()
        else:
            state[field] += 1
        try:
            compare(expected, wire(trial)+b'\n')
        except ValueError:
            continue
        raise RuntimeError(f'undetected KF change in {field}')
    print('KF: 76 archived heads, 6080 decisions, 8 changes detected')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        raise SystemExit('usage: verify_kf.py BANKING_DIRECTORY [ARCHIVE]')
    verify(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else HERE/'kf.json')
