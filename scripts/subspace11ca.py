"""PT11CA. Causal transformations on the independently rebuilt PT11BZ models."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import separate11bz as bz
from vibeweights.subspace11ca import identify, mapping, edit


def split(facts, held, rng):
    first, second = [], []
    for value in range(4):
        for other in range(4):
            if other == value:
                continue
            both = rng.permutation(np.flatnonzero((facts == value) & (held == other)))
            if len(both) != 8:
                raise ValueError('unbalanced calibration')
            first.extend(both[:4])
            second.extend(both[4:])
    return np.array(first), np.array(second)


def partners(values, permutation):
    """Return the paired objects without assuming an ordering of examples."""
    if (values.ndim != 1 or values.dtype.kind not in 'iu' or not len(values)
            or np.any(values < 0) or np.any(values >= 4)
            or sorted(permutation) != list(range(4))):
        raise ValueError('invalid classes')
    groups = [np.flatnonzero(values == i) for i in range(4)]
    if len(set(map(len, groups))) != 1:
        raise ValueError('expected balanced calibration')
    pairs = np.empty(len(values), int)
    for i, j in enumerate(permutation):
        pairs[groups[i]] = groups[j]
    return pairs


def intervention_frames(weights, closed, opened, calibration, seed):
    # All changes below use the original training inputs. No withheld values.
    a, b = weights[:2]
    x = closed.reshape(bz.N, 16, -1)[calibration]
    y = opened.reshape(bz.N, 16, 3, -1)[calibration]
    objects = x[:, 0] @ a + b
    moves = (x[0, 1:] - x[0, 0]) @ a
    supplied = (y[:, 0] - x[:, 0, None]).reshape(-1, a.shape[0]) @ a
    nuisance = np.vstack((moves, supplied))
    frames = {name: identify(objects, nuisance, protect=guard, random_seed=random) for name, guard, random in
              [('orthogonal', False, None), ('protected', True, None), ('random', False, seed)]}
    return objects, frames


def measure(weights, closed, held, test, source_facts, withheld, *, anonymous=False):
    a, b, w, d = weights
    n = len(test)
    x, y = closed
    inputs = x.reshape(bz.N,16,-1)[test].reshape(n*16,-1).copy()
    truth = y.reshape(bz.N,16)[test]
    challenge = held[0].reshape(bz.N,16,-1)[test].reshape(n*16,-1).copy()
    answer = held[1].reshape(bz.N,16)[test]
    external, ids = np.unique(challenge[:, bz.N:], axis=0, return_index=True)
    unknown = np.pad(external, ((0,0),(bz.N,0)))
    if len(unknown) != 64:
        raise AssertionError('missing operation')
    if anonymous:
        inputs[:, :bz.N] = 0
        challenge[:, :bz.N] = 0
    z = np.tanh(np.vstack((inputs, challenge, unknown)) @ a + b)
    prediction = (z @ w + d).argmax(1)
    memory = prediction[:n*16].reshape(n,16)
    given = prediction[n*16:2*n*16].reshape(n,16)
    against = (source_facts[test]+1) % 4 != withheld[test]
    # Pre-balanced groups in split() contain 4 objects per conflicting pair.
    folds = np.arange(n) % 4
    return dict(recall=int((memory == truth).sum()), direct=int((memory[:,0] == truth[:,0]).sum()),
                next=int((memory == (truth+1)%4).sum()), previous=int((memory == (truth-1)%4).sum()),
                override=int((given == answer).sum()), conflict_next=int((given[against] == answer[against]).sum()),
                anonymous=int((prediction[2*n*16:] == answer.ravel()[ids]).sum()),
                probe=bz.probe(z[:n*16:16], truth[:,0], folds))


def line(seed, reference):
    rng = np.random.default_rng(seed+400000)
    facts, withheld, seen, _ = bz.world(seed)
    closed = bz.examples(facts, np.full((bz.N,1), -1))
    opened = bz.examples(facts, seen)
    weights = bz.train(seed, closed, opened)
    digest = sha256(b''.join(p.tobytes() for p in weights)).hexdigest()
    if digest != reference:
        raise AssertionError('different BZ donor')
    cal, test = split(facts, withheld, rng)
    objects, frames = intervention_frames(weights, closed[0], opened[0], cal, seed)
    table = facts[cal]
    arms = {'full': weights, 'no_id': weights}
    for name, frame in frames.items():
        arms[name] = edit(weights, frame)
        for label, jump in [('next',1), ('previous',-1), ('shuffle',None)]:
            if jump is None:
                rows = np.random.default_rng(seed+500000).permutation(len(cal))
            else:
                rows = partners(table, (np.arange(4)+jump)%4)
            change = mapping(frame, objects, objects[rows])
            arms[name+'_'+label] = edit(weights, frame, change)
    held = bz.examples(facts, withheld[:,None])
    scores = {key: measure(w, closed, held, test, facts, withheld, anonymous=key=='no_id')
              for key,w in arms.items()}
    return dict(seed=seed, model=digest, scores=scores)


def summary(rows, start):
    if [r['seed'] for r in rows] != list(range(start, start+10)):
        raise ValueError('incomplete or duplicated series')
    totals = {name: {metric: sum(r['scores'][name][metric] for r in rows) for metric in s}
              for name, s in rows[0]['scores'].items()}
    limits = dict(recall=7680, direct=480, next=7680, previous=7680, override=7680,
                  anonymous=640, conflict_next=5120, probe=480)

    def kept(arm):
        return all(20*arm[m] >= 19*limits[m] for m in ('override', 'anonymous'))

    def separated(arm):
        return (kept(arm) and all(10*arm[m] <= 3*limits[m] for m in ('recall', 'direct'))
                and 20*arm['probe'] <= 7*limits['probe'])

    def changed(arm, where):
        return kept(arm) and 10*arm[where] >= 9*limits[where]

    return dict(limits=limits, totals=totals, separated=separated(totals['protected']),
                changed=changed(totals['protected_next'], 'next'),
                inverse=changed(totals['protected_previous'], 'previous'), rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--source', type=Path, default=Path('docs/evidence/pt11/separate11bz/separate.json'))
    args = parser.parse_args()
    anchors = json.loads(args.source.read_text())
    results = {}
    for start in bz.SEEDS:
        baseline = anchors[str(start)]['rows']
        rows = [line(start+i, r['model']) for i,r in enumerate(baseline)]
        results[start] = summary(rows, start)
        print(start, {k:v for k,v in results[start].items() if k not in ('totals','rows')},
              results[start]['totals']['protected_next'], flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(results, out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
