"""Private teaching and test materials. Only the scorer sees switches and names."""
from collections import Counter
from random import Random

import numpy as np

from host11s import batch, hits
from lineage11u import digest, require
from tasks11r import _sample, partition, pairs, truth as earlier
from tasks11s import truth
from tasks11t import panel

WORLDS = ('classic', 'plus', 'floor', 'mirror')
OFFSETS = (0, 1, 4, 8)


def phases(seed, rounds, lengths):
    rng = Random(seed)
    previous = None
    for _ in range(rounds):
        names = list(WORLDS)
        while True:
            rng.shuffle(names)
            if names[0] != previous:
                break
        counts = list(lengths)
        rng.shuffle(counts)
        yield from zip(names, counts)
        previous = names[-1]


def blocks(key, plan, n, split, norm):
    rng, seen = Random(key), set()
    result, marks, receipts = [], [], []
    for w, count in plan:
        for i in range(count):
            examples = []
            while len(examples) < n:
                x = _sample(rng)
                if x not in seen and partition(x) == split:
                    seen.add(x)
                    examples.append((x, earlier(x, w) if w == 'plus' else truth(x, w)))
            result.append(batch(examples, norm))
            receipts.append(digest(examples))
            marks.append((w, i))
    return result, marks, digest(receipts)


def course(seed, norm):
    key = f'u/{seed}/course'
    train, _, seen = blocks(key, phases(key, 4, (7, 9, 11, 13)), 32, 'train', norm)
    stream, marks, test = blocks(key+'/test', phases(key+'/test', 3, (9, 11, 13, 15)),
                                 8, 'stream', norm)
    require(len(train) == 160 and len(stream) == 144, 'wrong length')
    probes = {}
    for j, (w, age) in enumerate(marks):
        if age == 8:
            label = f'{key}/probe/{j}'
            if w in ('floor', 'mirror'):
                rows = panel(label, w, 'separate', 32)
            else:
                rows = pairs(label, w, 'shift', 32)
            probes[j] = batch([r for p in rows for r in p], norm)
    return train, stream, marks, probes, [seen, test]


def evaluate(results, marks, probes):
    """The host scores decisions after the run. No metric is fed back."""
    stats = Counter()
    require(len(results) == len(marks), 'incomplete stream')
    for j, ((right, paired), (w, age)) in enumerate(zip(results, marks)):
        n = int(right.sum())
        stats.update(hits=n)
        if j != age and age in OFFSETS:
            stats['after_'+str(8*age)] += n
        if j in probes:
            stats[w] += int(paired.reshape(-1, 2).all(axis=1).sum())
    return stats


def judge(net, xy, probe=None):
    return hits(net, xy), hits(net, probe) if probe is not None else None


def size(net):
    return sum(v.nbytes for v in net.params.values())
