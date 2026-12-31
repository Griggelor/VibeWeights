"""Fresh, non-overlapping image schools and exact short-circuit consent."""
import json
from random import Random
import sys

import numpy as np

import benefit11kp as study
import panels11ji
from vibeweights import purchase11jr as jr

jg, wire, kp, stamp = study.jg, study.wire, study.kp, study.stamp
START = {'fashion': 28400, 'kmnist': 28408}
# Prefix, Fashion start, offset, number of examples, number of draws.
PREVIOUS = (('jd', 27624, 1000, 93, 8), ('jd', 27648, 1000, 93, 8),
            ('jg', 27708, 0, 83, 8), ('jh', 27732, 1000, 93, 8),
            ('jr', 27824, 0, 83, 8), ('kb', 28008, 0, 83, 8),
            ('ke', 28032, 0, 83, 8), ('kp', 28208, 0, 760, 1))


def reserve(name, labels):
    if name not in START or labels.shape != (60000,) or labels.dtype.kind not in 'iu':
        raise ValueError('LC requires the complete JI training split')
    fresh, sizes = [], []
    for k in range(10):
        ids = np.flatnonzero(labels == k).tolist()
        if len(ids) != 6000:
            raise ValueError('LC missing class positions')
        blocked = set(ids[:1000])
        for prefix, start, offset, count, repeats in PREVIOUS:
            for i in range(repeats):
                seed = start + i + (8 if name == 'kmnist' else 0)
                blocked.update(Random(f'{prefix}-{seed}-{k}').sample(ids[offset:], count))
        available = [i for i in ids if i not in blocked]
        sizes.append(len(available))
        fresh.append(Random(f'lc-{name}-{k}').sample(available, 1560))
    indices = np.asarray(fresh).reshape(10, 8, 195).transpose(1, 0, 2)
    return sizes, indices


def selective(packet, images):
    """KE consent without computing unrequested margins or votes after a veto."""
    own, tasks, banks, _, _ = kp.ke.decode(packet)
    x = wire.pixels(images)
    if len(banks) != 2 or np.array_equal(*banks) or x.shape[1]+1 != own.shape[1]:
        raise ValueError('LC requires two separate compatible banks')
    lookup = {(a, mask.bit_length()-1): i for i, (a, mask) in enumerate(tasks)}
    local = x @ own[:, :-1].T + own[:, -1]
    ranks = np.argsort(-local, axis=1, kind='stable')[:, :3]
    answer = ranks[:, 0].astype('u1')
    work = dict(local=local.size, first=0, left=0, right=0)

    def margin(which, task, image):
        weights = banks[which][task]
        return int(weights[:-1] @ image + weights[-1])

    for i, (image, (best, second, third)) in enumerate(zip(x, ranks, strict=True)):
        pair = tuple(sorted((best, second)))
        if pair in lookup:
            j = lookup[pair]
            value = margin(0, j, image) + margin(1, j, image)
            work['first'] += 2
            best = pair[int(value < 0)]
        answer[i] = best
        pair = tuple(sorted((best, third)))
        if pair not in lookup:
            continue
        j = lookup[pair]
        work['left'] += 1
        if pair[int(margin(0, j, image) < 0)] == third:
            work['right'] += 1
            if pair[int(margin(1, j, image) < 0)] == third:
                answer[i] = third
    return answer, work


def school(seed, block):
    def part(start, end):
        return block[:, start:end].reshape(-1, 196), np.repeat(np.arange(10), end-start)

    early, confusion = jg.observe(part(48, 51), part(51, 71))
    tasks = jr.rankings(seed, confusion)['ranked'][:10]
    query = wire.encode(b'JG1Q', 196, tasks)
    offers = tuple(jg.teach(query, group) for group in (block[:, :24], block[:, 24:48]))
    receiver = jg.Receiver(query, offers)
    counts, commits = kp.EMPTY, []
    for n in range(71, 95, 4):
        packet = kp.encode(jg.local(*part(48, n)), offers, counts)
        images, labels = part(n, n+4)
        counts, _, signature = kp.teach(packet, images, counts, lambda _: labels)
        commits.append(signature)

    own = jg.local(*part(48, 95))
    local = receiver.without(0).without(0).fuse(own)[0]
    if local != wire.encode(b'JG1D', 196, (), own):
        raise ArithmeticError('LC incomplete withdrawal')
    compact = receiver.fuse(own)[0]
    agree = kp.ke.encode(own, offers, (0, 0))
    learned = kp.encode(own, offers, counts)
    exam, truth = part(95, 195)
    lazy, work = selective(agree, exam)
    base = wire.apply(local, exam)[:, 0]
    two = wire.apply(compact, exam)[:, 4]
    dense = kp.ke.apply(agree, exam)[:, 7]
    trace = study.isolated([learned], exam)[0]
    if not (np.array_equal(lazy, dense) and np.array_equal(dense, trace[:, 3])
            and np.array_equal(two, trace[:, 1]) and np.array_equal(base, trace[:, 0])):
        raise ArithmeticError('LC differing decisions')
    paired = {}
    for key, choice in zip(kp.NAMES, trace.T, strict=True):
        paired[key] = [int(((choice == truth) & (two != truth)).sum()),
                       int(((choice != truth) & (two == truth)).sum())]
    packets = [local, compact, agree, learned]
    return dict(seed=seed, early=stamp(early.tobytes()), tasks=tasks, commits=commits,
                packets=list(map(stamp, (query, *offers))), transfer=2*len(query)+sum(map(len, offers)),
                uses=len(offers)*len(tasks)*48, order_dots=10*len(early), kp_lesson_dots=6*40*30,
                heads=list(map(stamp, packets)), sizes=list(map(len, packets)),
                dots=[len(exam)*n for n in (10, 20, 30, 30)], selective=work,
                paired=paired, **study.metrics(trace, truth))


def run(folder):
    name, x, y, _, _ = panels11ji.inputs(folder)
    sizes, indices = reserve(name, y)
    blocks = x[indices]
    if len(set(map(bytes, blocks.reshape(-1, 196)))) != 15600:
        raise ValueError('LC duplicate on the deployed representation')
    return dict(schema='vw-images-1', published=0, name=name, available=sizes,
                split=stamp(indices.astype('<i4').tobytes()), exam=stamp(blocks[:, :, 95:].tobytes()),
                schools=[school(i, b) for i, b in enumerate(blocks, START[name])])


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: images11lc.py IMAGE_DIRECTORY')
    print(json.dumps(run(sys.argv[1]), sort_keys=True, separators=(',', ':')))
