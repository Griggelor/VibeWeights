"""Fresh worlds and every permutation of the four stored positions."""
import argparse
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

import numpy as np
import separate11bz as bz
from subspace11ca import intervention_frames, partners
from vibeweights.subspace11ca import mapping, edit

SEEDS = (41800, 91800)
ALL = tuple(permutations(range(4)))


def split(facts, held, rng):
    first = [rng.choice(np.flatnonzero((facts == i) & (held == j)))
             for i in range(4) for j in range(4) if j != i]
    return np.array(first), np.setdiff1d(np.arange(bz.N), first)


def oracle(permutation):
    offsets = (np.asarray(permutation) - np.arange(4)) % 4
    return int(np.bincount(offsets).max())


def line(seed):
    facts, withheld, seen, _ = bz.world(seed)
    closed = bz.examples(facts, np.full((bz.N,1), -1))
    opened = bz.examples(facts, seen)
    weights = bz.train(seed, closed, opened)
    cal, test = split(facts, withheld, np.random.default_rng(seed+400000))
    objects, frames = intervention_frames(weights, closed[0], opened[0], cal, seed)
    frame = frames['protected']
    held = bz.examples(facts, withheld[:,None])
    return assay(weights, facts, closed, held, cal, test, frame, objects, seed)


def assay(weights, facts, closed, held, cal, test, frame, objects, seed, *, shuffle=False, anonymous=None):
    """Compare all permutations on one frozen evaluation block."""
    if (len(np.unique(np.r_[cal, test])) != len(cal)+len(test)
            or len(objects) != len(cal) or len(held[1]) != 16*bz.N):
        raise ValueError('inconsistent pairs or overlapping assay')
    given = held[0].reshape(bz.N,16,-1)[test].reshape(-1,bz.WIDTH)
    known = closed[0].reshape(bz.N,16,-1)[test].reshape(-1,bz.WIDTH)
    explicit = held[1].reshape(bz.N,16)[test].ravel()
    original = closed[1].reshape(bz.N,16)[test]
    if anonymous is None:
        raw, index = np.unique(given[:, bz.N:], axis=0, return_index=True)
        anon = np.pad(raw, ((0,0),(bz.N,0)))
        anonymous_labels = explicit[index]
    else:
        anon, anonymous_labels = anonymous
    inputs = np.vstack((known, given, anon))
    if len(known) != 16*len(test) or len(anon) != 64 or anonymous_labels.shape != (64,):
        raise AssertionError('missing conditions')

    def predict(model):
        return (bz.hidden(model, inputs) @ model[2] + model[3]).argmax(1)

    base = predict(weights)
    counts = {}
    for perm in ALL:
        pairs = partners(facts[cal], perm)
        if shuffle:
            pairs = np.random.default_rng(seed+600000).permutation(pairs)
        transform = mapping(frame, objects, objects[pairs])
        response = predict(edit(weights, frame, transform))
        memory, override, empty = np.split(response, [len(known), 2*len(known)])
        # Only the scoring side sees intended properties of evaluation objects.
        shifts = np.asarray(perm)[facts[test]] - facts[test]
        correct = memory.reshape(-1,16) == (original + shifts[:,None]) % 4
        counts[''.join(map(str,perm))] = dict(
            changed=int(correct[shifts != 0].sum()), untouched=int(correct[shifts == 0].sum()),
            explicit=int((override == explicit).sum()), anonymous=int((empty == anonymous_labels).sum()),
            altered=int((response != base).sum()))
    return dict(seed=seed, model=sha256(b''.join(p.tobytes() for p in weights)).hexdigest(),
                counts=counts, original=int((base[:len(known)] == original.ravel()).sum()),
                explicit=int((base[len(known):2*len(known)] == explicit).sum()))


def summary(rows, start, *, n_test=84):
    if [r['seed'] for r in rows] != list(range(start,start+10)):
        raise ValueError('incomplete or duplicated series')
    unit = n_test*16*len(rows)//4
    totals = {}
    for perm in ALL:
        key = ''.join(map(str,perm))
        values = [r['counts'][key] for r in rows]
        changed = sum(a != b for a,b in enumerate(perm))
        totals[key] = dict(changed_n=unit*changed, untouched_n=unit*(4-changed),
                           rotation=unit*oracle(perm),
                           **{name: sum(row[name] for row in values) for name in values[0]})
    other = [r for r in totals.values() if r['rotation'] < 4*unit]
    swaps = [r for r in totals.values() if r['changed_n'] == 2*unit]
    if len(other) != 20 or len(swaps) != 6:
        raise AssertionError('permutation partition')
    hits = [r['changed']+r['untouched'] for r in other]
    optimum = sum(r['rotation'] for r in other)
    explicit = sum(r['explicit'] for r in other)
    changed = sum(r['changed'] for r in swaps)
    untouched = sum(r['untouched'] for r in swaps)
    all_n, swap_n = 4*unit*len(other), 2*unit*len(swaps)
    passed = (10*sum(hits) >= 9*all_n and 4*(sum(hits)-optimum) >= all_n
              and 20*explicit >= 19*all_n and 10*changed >= 9*swap_n and 20*untouched >= 19*swap_n)
    return dict(passed=passed, hits=sum(hits), rotation=optimum, explicit=explicit,
                lowest=min(hits), swap_changed=changed, swap_untouched=untouched,
                anonymous=sum(r['anonymous'] for r in other), totals=totals, rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    reports = {}
    for start in SEEDS:
        report = summary([line(s) for s in range(start, start+10)], start)
        reports[start] = report
        print(start, {k:v for k,v in report.items() if k not in ('rows', 'totals')}, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(reports, out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
