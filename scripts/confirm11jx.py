"""Test selective row confirmation on unused CLINC validation positions."""
from random import Random
import sys
import numpy as np

from vibeweights.confirm11jx import confirm
if __package__:
    from . import guard11jw as jw
else:
    import guard11jw as jw

ju, jo, lab = jw.ju, jw.jo, jw.lab
MODES = ('all', 'half', 'tenth', 'one', 'alien', 'solo')


def reserve(path):
    corpus = jo.corpus(path)
    groups = {name: [block for topic in split.values() for block in topic]
              for name, split in corpus.items()}
    banned = {bytes(row) for part in ('train', 'test') for block in groups[part] for row in block}
    banned.update(bytes(row) for block in groups['val'] for row in block[:16])
    banned.update(bytes(row) for block in jo.outsiders(path).values() for row in block)
    banned.update(bytes(row) for split in ju.js.corpus(path) for block in split for row in block)
    exam, gold = [], []
    for label, block in enumerate(groups['val']):
        for row in block[16:]:
            key = bytes(row)
            if key not in banned:
                banned.add(key)
                exam.append(row)
                gold.append(label)
    if not exam:
        raise ValueError('no unused CLINC requests')
    return np.stack(exam), np.array(gold, dtype=np.int64)


def fit(seed, name, pool):
    batch = np.stack([block[Random(f'ju-{name}-{seed}-{i}').sample(range(len(block)), 32)]
                      for i, block in enumerate(pool)])
    return batch[:, 20:], [lab.unit(lab.ridge(batch[:, i:i+10])) for i in (0, 10)]


def receive(seed, mode, native, other):
    for i, (donor, alien) in enumerate(zip(native, other, strict=True)):
        rows, truth = jw.offer(seed, 'clinc', i, 'one' if mode == 'solo' else mode, donor, alien)
        if mode == 'solo':
            rows[1:] = 0
        yield rows, truth


def decide(local, own, rows, threshold, false):
    """Only incoming rows and previously collected local evidence are visible."""
    picked = lab.links(own, rows, threshold)['learned']
    empty = np.full_like(picked, -1)
    count, present = int((picked >= 0).sum()), int(rows.any(axis=1).sum())
    rules = dict(own=empty, learned=picked, **confirm(local, rows, picked))
    for arm in ('quarter', 'adaptive'):
        take = jw.gate.accept(arm, count, present, len(own), false)
        rules[arm] = picked if take else empty
    return rules


def school(seed, local, native, other, exam, gold):
    own = lab.unit(lab.ridge(local))
    threshold, false = jw.gate.background(*(lab.unit(lab.ridge(x))
                                           for x in np.split(local, 2, axis=1)))
    base = ju.predict(exam, own)[0] == gold

    def mark(head):
        pred, ties = ju.predict(exam, head)
        correct = pred == gold
        return dict(hits=int(correct.sum()), gain=int((correct & ~base).sum()),
                    loss=int((base & ~correct).sum()), ties=ties,
                    answers=jo.stamp(pred), weights=jo.stamp(head))

    cases, exports = {}, []
    for mode in MODES:
        rows, truth = zip(*receive(seed, mode, native, other), strict=True)
        choices = [decide(local, own, matrix, threshold, false) for matrix in rows]
        arms = {key: [choice[key] for choice in choices] for key in choices[0]}
        arms['oracle'] = truth
        scores = {}
        for arm, links in arms.items():
            head = lab.combine(own, rows, links)
            if arm == 'split':
                exports.append(head)
            scores[arm] = dict(**mark(head), used=sum(int((a >= 0).sum()) for a in links),
                               right=sum(int(((a >= 0) & (a == b)).sum())
                                         for a, b in zip(links, truth, strict=True)),
                               possible=sum(int((a >= 0).sum()) for a in truth),
                               assignment=[jo.stamp(a) for a in links])
        single = lab.combine(own, rows[1:], [decide(local, own, rows[1], threshold, false)['split']])
        last = lab.combine(own, [], [])
        if (not np.array_equal(last, own) or
                not np.array_equal(single, lab.combine(own, rows[1:], arms['split'][1:]))):
            raise ArithmeticError('withdrawal changed retained contributions')
        exports.extend([single, last])
        cases[mode] = dict(scores=scores, single=mark(single), none=mark(last))
    jo.isolated(exports, exam)
    return dict(seed=seed, threshold=threshold, false=false, cases=cases)


def run(path):
    pools = {name: train for name, (train, _, _) in ju.panels(path).items()}
    exam, gold = reserve(path)
    schools = []
    for seed in range(27848, 27852):
        local, native = fit(seed, 'clinc', pools['clinc'])
        _, other = fit(seed, 'bank', pools['bank'])
        schools.append(school(seed, local, native, other, exam, gold))
    return dict(schema='vw-confirm-1', published=0, size=len(gold),
                missing=sorted(set(range(150)) - set(gold.tolist())), schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: confirm11jx.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
