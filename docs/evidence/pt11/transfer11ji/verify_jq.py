"""Rebuild open-set decisions independently from the original CLINC files."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
JO = runpy.run_path(str(HERE/'verify_jo.py'))
Q = 1000000
TOP = 2**63-1
NAMES = ['accept', 'reject', 'peak', 'gap', 'sum', 'two', 'six']


def digest(blob):
    return sha256(blob).hexdigest()


def describe(bank, x):
    normed = bank / np.sqrt(np.einsum('ij,ij->i', bank, bank))[:, None]
    queries = x / np.sqrt(np.einsum('ij,ij->i', x, x))[:, None]
    scores = np.round((queries @ normed.T)*Q).astype(np.int64)
    rank = np.argsort(-scores, kind='stable')
    features = []
    for row, order in zip(scores, rank, strict=True):
        top, second, third = order[:3]
        other = next(k for k in order if k//15 != top//15)
        mean = sum(row.tolist())//150
        a = row[top]
        features.append([a, a-row[second], a-row[third], a-row[other], mean,
                         sum(abs(y-mean) for y in row.tolist())//150, Q])
    return rank[:, 0], np.array(features, np.int64)


def estimate(design, labels, top, size):
    known = int((labels != -1).sum())
    x = design[:, :size]/Q
    target = np.where(labels == top, 1., -1.)
    weights = np.array([.5/known]*known + [.5/(len(x)-known)]*(len(x)-known))
    mean = np.average(x, axis=0, weights=weights)
    std = np.sqrt(np.average((x-mean)**2, axis=0, weights=weights))
    std[x.max(0) == x.min(0)] = 1.
    z = np.c_[(x-mean)/std, np.ones(len(x))]
    # Explicit intercept, augmented least squares with unpenalised bias.
    a = np.vstack([np.sqrt(weights)[:, None]*z, np.eye(size, size+1)*.1])
    b = np.r_[np.sqrt(weights)*target, np.zeros(size)]
    fit = np.linalg.lstsq(a, b, rcond=None)[0]
    result = np.zeros(7)
    result[:size] = fit[:-1]/std
    result[-1] = fit[-1]-result[:size] @ mean
    return np.round(result*Q).astype(np.int64)


def choose(s, labels, top):
    positive = labels >= 0
    known, unknown = int(positive.sum()), int((~positive).sum())
    correct = labels == top
    def key(t):
        accept = s >= t
        good = int(np.count_nonzero(accept & correct))
        bad = int(np.count_nonzero(accept & ~positive))
        return (good*unknown - bad*known, -bad, -int(accept.sum()))
    return max([TOP]+np.unique(s).tolist(), key=key)


def metrics(y, assignment, allowed):
    counts = dict(correct=0, wrong=0, lost=0, rejected=0, unknown_accepted=0, cross_topic=0)
    hits = [0]*150
    for truth, proposal, take in zip(y.tolist(), assignment.tolist(), allowed.tolist(), strict=True):
        if truth == -1:
            counts['unknown_accepted' if take else 'rejected'] += 1
        elif truth == proposal:
            counts['correct' if take else 'lost'] += 1
            hits[truth] += int(take)
        elif take:
            counts['wrong'] += 1
            counts['cross_topic'] += int(truth//15 != proposal//15)
    return dict(counts, empty=hits.count(0), topics=[sum(hits[i:i+15]) for i in range(0, 150, 15)],
                trace=digest(bytes(allowed.tolist())))


def panels(corpus, other, n):
    def flatten(part):
        return [v for topic in corpus[part] for v in corpus[part][topic]]
    raw = np.stack([g[:n] for g in flatten('train')])
    seen = {digest(row.tobytes()) for row in raw.reshape(-1, 2048)}
    repeats = [150*n-len(seen)]
    blocks = []
    for index, key in enumerate(('train', 'val', 'test')):
        labels, rows, flags = [], [], []
        for j, group in enumerate(flatten('test' if index == 2 else 'val')):
            for row in group[index*8:index*8+8]:
                d = digest(row.tobytes())
                flags.append(d not in seen)
                seen.add(d)
                labels.append(j)
                rows.append(row)
        repeats.append(flags.count(False))
        for row in other[key][:500]:
            d = digest(row.tobytes())
            if d not in seen:
                flags.append(True)
                seen.add(d)
                rows.append(row)
                labels.append(-1)
        blocks.append((np.stack(rows), np.array(labels)))
    return raw.sum(1), blocks, repeats, np.array(flags)


def rebuild(raw, blocks, repeats, novel, n, centered):
    bank = np.stack([row*150-raw.sum(0) for row in raw]) if centered else raw
    (fit, target), (cal, labels), (exam, truth) = blocks
    top, design = describe(bank, fit)
    rules = np.zeros((7, 7), np.int64)
    rules[2:5, :2] = np.array([[Q, 0], [0, Q], [Q, Q]])
    rules[5:] = [estimate(design, target, top, k) for k in (2, 6)]
    top, design = describe(bank, cal)
    cuts = [-TOP, TOP] + [choose(design@r, labels, top) for r in rules[2:]]
    layout = b'JQ01'+bank.astype('<i4').tobytes()+np.r_[rules.flatten(), cuts].astype('<i8').tobytes()
    packet = layout+sha256(layout).digest()
    top, design = describe(bank, exam)
    results, filtered = {}, {}
    for name, coefficients, threshold in zip(NAMES, rules, cuts, strict=True):
        mask = design@coefficients >= threshold
        results[name] = metrics(truth, top, mask)
        filtered[name] = metrics(truth[novel], top[novel], mask[novel])
    return dict(n=n, centered=centered, model=digest(packet), bytes=len(packet), cuts=cuts,
                rules=rules.tolist(), top=digest(bytes(top.tolist())), outside=[len(y)-1200 for _, y in blocks],
                repeats=repeats, clean=filtered, arms=results)


def compare(raw, expected):
    if (json.dumps(expected, sort_keys=True, separators=(',', ':'))+'\n').encode() != raw:
        raise ValueError('JQ reconstruction differs')


def verify(record, folder):
    groups, outside = JO['corpus'](folder), JO['outsiders'](folder)
    rows = []
    for n in (8, 64):
        data = panels(groups, outside, n)
        rows.extend(rebuild(*data, n, center) for center in (False, True))
    files = {'data_full.json': JO['RAW'], 'domains.json': JO['DOMAINS']}
    compare(Path(record).read_bytes(), dict(schema=1, files=files, rows=rows))
    print('PT11JQ verified 4 heads, 28 decisions per request')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('record', nargs='?', default=HERE/'jq.json')
    parser.add_argument('folder', nargs='?', default='.')
    args = parser.parse_args()
    verify(args.record, args.folder)
