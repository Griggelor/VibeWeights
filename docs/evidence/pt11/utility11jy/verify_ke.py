"""Recompute the KB contest and both individual opinions from bound images."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
KB = runpy.run_path(str(HERE/'verify_kb.py'))
G = KB['G']
stamp = KB['stamp']
wire = KB['JR']['wire']
NAMES = ['own', 'two', 'three', 'four', 'candidate', 'learned', 'matched',
         'agree', 'fixed_agree', 'fixed']


def replay(own, pairs, banks, images):
    fused = G['combine'](banks, True)[0] if banks else np.empty((0, own.shape[1]), int)
    base = KB['contests'](own, pairs, fused, images)
    margins = G['margins'](own, images).astype('i8').tolist()
    signs = [G['margins'](w, images) >= 0 for w in banks]
    routes = []
    for i, (path, scores) in enumerate(zip(base.tolist(), margins, strict=True)):
        local, third, two, three, four = [path[j] for j in (0, 2, 4, 6, 8)]
        consent = False
        if two != three and len(banks) == 2:
            index = pairs.index(tuple(sorted((two, three))))
            consent = all(pairs[index][0 if sign[i, index] else 1] == third for sign in signs)
        span = max(scores)-min(scores)
        delta = scores[local]-scores[third]
        rule = [delta <= span//den for den in [4, 2, 8]]+[True, False]
        dynamic = [three if ok else two for ok in rule]
        gated = dynamic if consent else [two]*5
        routes.append([local, two, three, four]+gated+dynamic)
    return np.array(routes, 'u1')


def fit(trace, labels, slots):
    scores = [sum(a == b for a, b in zip(col, labels.tolist(), strict=True)) for col in trace.T.tolist()[4:]]
    counts = [scores[:5], scores[5:]]
    return dict(hits=counts, selected=[x.index(max(x)) for x in counts], commitment=stamp(bytes(trace)),
                dots=600*(1+slots), comparisons=600)


def rebuild(seed, x, y, exam, truth):
    buckets = [[] for _ in range(10)]
    for i, cls in enumerate(y):
        buckets[cls].append(i)
    block = np.stack([x[Random(f'ke-{seed}-{j}').sample(pool, 83)] for j, pool in enumerate(buckets)])
    if len(np.unique(np.vstack((block.reshape(830, -1), exam)), axis=0)) != len(exam)+830:
        raise ValueError('reused training or test image')

    def student(n):
        return G['fit'](block[:, 54:54+n].reshape(n*10, -1), np.eye(10).repeat(n, 0))

    early = G['margins'](student(3), block[:, 57:77].reshape(200, -1)).argmax(1)
    errors = Counter(tuple(sorted((i//20, k))) for i, k in enumerate(early))
    tasks = sorted(KB['PAIRS'], key=lambda p: -errors[p])[:10]
    duties = [(a, [b]) for a, b in tasks]
    donors = [G['train_teacher'](t, duties) for t in (block[:, :24], block[:, 24:48])]
    frames = [wire(tasks, x.shape[1])]+[wire(tasks, x.shape[1], w) for w in donors]
    before, after = student(23), student(29)
    later = block[:, 77:].reshape(60, -1)
    labels = np.repeat(np.arange(10), 6)
    record = dict(seed=seed, early=stamp(early.astype('u1').tobytes()), tasks=G['masks'](duties),
                  packets=list(map(stamp, frames)), cost=sum(map(len, frames))+len(frames[0]), uses=2*10*48)
    record['fit'] = fit(replay(before, tasks, donors, later), labels, 2)
    record['refit'] = fit(replay(before, tasks, donors[1:], later), labels, 1)
    for name, slots in [('before', 2), ('after', 2), ('single', 1), ('none', 0)]:
        own = before if name == 'before' else after
        trace = replay(own, tasks if slots else [], donors[2-slots:], exam)
        ci, pi = record['refit' if slots == 1 else 'fit']['selected']
        output = trace[:, [0, 1, 2, 3, 4+ci, 9+pi, 9+ci, 7, 4, 9]]
        packet = KB['deployment'](own, [], np.empty((0, own.shape[1]), int))
        kb_bytes = len(packet)+(30+own.size*4 if slots else 0)
        if slots:
            body = b'KE01'+bytes([slots, ci, pi])+packet+b''.join(frames[-slots:])
            packet = body+sha256(body).digest()
        arms = {}
        for arm, pred in zip(NAMES, output.T, strict=True):
            good = pred == truth
            stats = dict(hit=int(good.sum()), changes=int((pred != output[:, 1]).sum()))
            for k, win, loss in [(0, 'gain', 'loss'), (1, 'plus', 'minus'), (2, 'saved', 'missed')]:
                stats[win] = int((output[good, k] != truth[good]).sum())
                stats[loss] = int((output[~good, k] == truth[~good]).sum())
            arms[arm] = stats
        record[name] = dict(head=stamp(packet), bytes=len(packet), kb_bytes=kb_bytes,
                            trace=stamp(output.tobytes()), dots=(1+slots)*10*len(exam), arms=arms)
    return record


def verify(record, folder=None):
    if folder is None:
        name, data = 'uci', G['read'](None)
    else:
        raw = runpy.run_path(str(HERE.parent/'transfer11ji'/'verify_inputs.py'))['read'](folder)
        name, x, y, images, labels = raw
        ids, seen = [], [0]*10
        for i, k in enumerate(labels):
            if 900 <= seen[k] < 1000:
                ids.append(i)
            seen[k] += 1
        if min(seen) < 1000 or min(np.bincount(y, minlength=10)) < 5000:
            raise ValueError('incomplete panel')
        data = x, y, images[ids], labels[ids]
    content = Path(record).read_bytes()
    doc = json.loads(content)
    if content != (json.dumps(doc, sort_keys=True, separators=(',', ':'))+'\n').encode():
        raise ValueError('noncanonical record')
    seed = {'uci': 28024, 'fashion': 28032, 'kmnist': 28040}[name]
    expected = dict(name=name, version=1, size=len(data[-1]),
                    panel=stamp(bytes(data[2].astype('u1'))+bytes(data[3].astype('u1'))),
                    schools=[rebuild(i, *data) for i in range(seed, seed+8)])
    G['compare'](doc, expected, 'PT11KE')
    print('PT11KE verified', name, '8 schools, 16 fits, 32 deployments')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('record')
    parser.add_argument('folder', nargs='?')
    args = parser.parse_args()
    verify(args.record, args.folder)
