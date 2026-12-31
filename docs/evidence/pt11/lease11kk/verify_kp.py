"""Reconstruct KP from images with independent KE votes and primal image fits."""
from collections import Counter
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
KE = runpy.run_path(str(HERE.parent/'utility11jy'/'verify_ke.py'))
KB, G, stamp = KE['KB'], KE['G'], KE['stamp']
KEYS = ('own', 'two', 'three', 'agree', 'learned', 'price4', 'pooled')


def choose(table):
    def mask(price, pooled):
        accepted = []
        for k in range(4):
            good, bad = table[k]
            if pooled:
                good += table[k ^ 1][0]
                bad += table[k ^ 1][1]
            if good > price*bad or (good == price*bad and k in (2, 3)):
                accepted.append(2**k)
        return sum(accepted)
    return [mask(1, False), mask(4, False), mask(1, True)]


def assess(own, offers, tasks, packets, images, labels, table, teach):
    size = len(offers)
    local = KB['deployment'](own, [], np.empty((0, own.shape[1]), int))
    masks = choose(table) if size else []
    base = packet = local
    if size:
        payload = b'KE01'+bytes([size, 0, 0])+local+b''.join(packets[-size:])
        base = payload + bytes.fromhex(stamp(payload))
        payload = b'KP01' + bytes(masks) + base
        packet = payload + bytes.fromhex(stamp(payload))
    prior = KE['replay'](own, tasks if size else [], offers, images)
    margins = G['margins'](own, images)
    routes, groups = [], []
    for row, scores in zip(prior.tolist(), margins.tolist(), strict=True):
        first, two, three, both = row[0], row[1], row[2], row[7]
        group = 0
        if two != three:
            group = 2 if both == three else 0
            if (max(scores)-scores[three])*4 <= max(scores)-min(scores):
                group += 1
        groups.append(group)
        choices = [three if (mask >> group) % 2 else two for mask in masks] if size else [first]*3
        routes.append([first, two, three, both, *choices])

    out = np.array(routes, 'u1')
    stats = {}
    local_hits, agree_hits = out[:, 0] == labels, out[:, 3] == labels
    for name, preds in zip(KEYS, out.T, strict=True):
        good = preds == labels
        stats[name] = [int(v.sum()) for v in (good, good & ~local_hits, local_hits & ~good,
                                               good & ~agree_hits, agree_hits & ~good,
                                               preds != out[:, 3])]
    report = dict(arms=stats, trace=stamp(bytes(out)), dots=(1+size)*10*len(images), masks=masks)
    if teach:
        for i, label in enumerate(labels):
            two, three = routes[i][1:3]
            if two != three and label in (two, three):
                table[groups[i]][int(label == two)] += 1
        report.update(commit=stamp(packet+bytes(out)+bytes(groups)), counts=[r[:] for r in table])
    else:
        report.update(head=stamp(packet), bytes=len(packet), agree_bytes=len(base),
                      compact=len(local)+(30+4*own.size if size else 0))
    return report


def rebuild(seed, block, exam, truth):
    if len(np.unique(np.vstack([block.reshape(950, -1), exam]), axis=0)) != 950+len(exam):
        raise ValueError('KP repeated image')

    def student(n):
        return G['fit'](block[:, 48:48+n].reshape(n*10, -1), np.eye(10).repeat(n, 0))

    early = G['margins'](student(3), block[:, 51:71].reshape(200, -1)).argmax(1)
    mistakes = Counter(tuple(sorted((i//20, label))) for i, label in enumerate(early))
    tasks = sorted(KB['PAIRS'], key=lambda p: -mistakes[p])[:10]
    duties = [(a, [b]) for a, b in tasks]
    teachers = [G['train_teacher'](t, duties) for t in (block[:, :24], block[:, 24:48])]
    frames = [KE['wire'](tasks, exam.shape[1])]
    frames.extend(KE['wire'](tasks, exam.shape[1], matrix) for matrix in teachers)
    result = dict(seed=seed, early=stamp(early.astype('u1').tobytes()), tasks=G['masks'](duties),
                  transfer=sum(map(len, frames))+len(frames[0]), uses=960, packets=list(map(stamp, frames)))
    students = [student(n) for n in range(23, 48, 4)]
    tables = [[[0, 0] for _ in range(4)] for _ in range(3)]
    result['before'] = assess(students[0], teachers, tasks, frames, exam, truth, tables[0], False)
    for count, path, state in [(1, 'refit', 'single'), (2, 'lessons', 'after')]:
        lines = []
        for i, batch in enumerate(np.split(block[:, 71:], 6, axis=1)):
            data = batch.reshape(40, -1)
            lines.append(assess(students[i], teachers[-count:], tasks, frames, data,
                                np.arange(40)//4, tables[count], True))
        result[path] = lines
        result[state] = assess(students[-1], teachers[-count:], tasks, frames,
                               exam, truth, tables[count], False)
    result['none'] = assess(students[-1], [], tasks, frames, exam, truth, tables[0], False)
    return result


def expected(folder=None):
    if folder is None:
        name = 'uci'
        x, y, exam, truth = G['read'](None)
    else:
        read = runpy.run_path(str(HERE.parent/'transfer11ji'/'verify_inputs.py'))['read']
        name, x, y, images, labels = read(folder)
        taken, indices = [0]*10, []
        for i, label in enumerate(labels):
            if 900 <= taken[label] < 1000:
                indices.append(i)
            taken[label] += 1
        if len(indices) != 1000:
            raise ValueError('incomplete KP test set')
        exam, truth = images[indices], labels[indices]
    start = {'uci': 28200, 'fashion': 28208, 'kmnist': 28216}[name]
    buckets = [[] for _ in range(10)]
    for i, label in enumerate(y):
        buckets[label].append(i)
    def draw(seed, n):
        return np.array([Random(f'kp-{seed}-{k}').sample(pool, n)
                         for k, pool in enumerate(buckets)])
    slices = ([draw(start+i, 95) for i in range(8)] if name == 'uci'
              else np.split(draw(start, 760), 8, axis=1))
    panel = stamp(bytes(exam.astype('u1'))+bytes(truth.astype('u1')))
    return dict(name=name, schema='vw-benefit-1', published=0, size=len(truth), panel=panel,
                schools=[rebuild(start+i, x[ids], exam, truth) for i, ids in enumerate(slices)])


def verify(raw, result):
    if raw != (json.dumps(result, sort_keys=True, separators=(',', ':'))+'\n').encode():
        G['compare'](json.loads(raw), result, 'PT11KP')
        raise ValueError('noncanonical KP archive')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        raise SystemExit('usage: verify_kp.py RECORD [DIRECTORY]')
    verify(Path(sys.argv[1]).read_bytes(), expected(*sys.argv[2:]))
    print('PT11KP OK: 8 schools, 96 committed batches, 32 deployments')
