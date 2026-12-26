"""Cross structured/dense encoding with calibration size on unstratified holdouts."""
import argparse
import json
from pathlib import Path

import numpy as np
import separate11bz as bz
import permutations11cc as cc
from vibeweights.subspace11ca import identify

SEEDS = (61800, 111800)
NAMES = ('original','mixed')
OTHER = tuple(''.join(map(str,p)) for p in cc.ALL if cc.oracle(p) < 4)
SWAPS = tuple(s for s in OTHER if sum(int(j)!=i for i,j in enumerate(s)) == 2)


def divide(facts, seed):
    rng = np.random.default_rng(seed+400000)
    anchors = np.concatenate([rng.choice(np.flatnonzero(facts == i), 3, replace=False)
                              for i in range(4)])
    reserve = rng.permutation(np.setdiff1d(np.arange(bz.N), anchors))
    return anchors, reserve[:60], reserve[60:]


def cases(seed, facts, seen, held, mixed):
    basis = None
    if mixed:
        rng = np.random.default_rng(seed+700000)
        basis = np.linalg.qr(rng.normal(size=(bz.WIDTH,bz.WIDTH)))[0]

    def encode(inputs, labels):
        return (inputs @ basis if mixed else inputs), labels

    closed = bz.examples(facts, np.full((bz.N,1), -1))
    opened = bz.examples(facts, seen)
    challenge = bz.examples(facts, held[:,None])
    # Anonymous inputs are constructed before mixing. Do not recover object
    # coordinates in the learner, the estimator, or the edited model.
    raw, index = np.unique(opened[0][:,bz.N:], axis=0, return_index=True)
    anon = np.pad(raw, ((0,0),(bz.N,0))), opened[1][index]
    return [encode(*block) for block in (closed, opened, challenge, anon)]


def line(seed, mixed):
    facts, held, seen, _ = bz.world(seed)
    anchors, extra, test = divide(facts, seed)
    closed, opened, challenge, anon = cases(seed, facts, seen, held, mixed)
    weights = bz.train(seed, closed, opened)
    a, b = weights[:2]
    recall = closed[0].reshape(bz.N,16,-1)
    variations = opened[0].reshape(bz.N,16,3,-1)[anchors,0] - recall[anchors,0,None]
    moves = recall[anchors[0],1:] - recall[anchors[0],0]
    nuisance = np.vstack((moves, variations.reshape(-1,bz.WIDTH))) @ a
    observed = recall[np.r_[anchors,extra],0] @ a + b
    frames = {n: identify(observed[:n], nuisance) for n in (12,72)}
    reports = {}
    for name in ('small','observe','shuffle'):
        reports[name] = cc.assay(weights, facts, closed, challenge, anchors, test,
                                 frames[12 if name=='small' else 72], observed[:12], seed,
                                 shuffle=name=='shuffle', anonymous=anon)
    if len({v['model'] for v in reports.values()}) != 1:
        raise AssertionError('unpaired controls')
    full = reports['small']
    return dict(seed=seed, model=full['model'], original=full['original'], explicit=full['explicit'],
                histogram=np.bincount(facts[test], minlength=4).tolist(),
                arms={k: v['counts'] for k,v in reports.items()})


def rotation(counts, key):
    return max(16*sum(counts[i] for i,j in enumerate(key) if (i+s)%4 == int(j)) for s in range(4))


def summary(rows, start):
    if [r['seed'] for r in rows] != list(range(start,start+10)):
        raise ValueError('incomplete or duplicated series')
    totals = {}
    for name in ('small','observe','shuffle'):
        data = [r['arms'][name] for r in rows]
        totals[name] = {m: sum(r[p][m] for p in OTHER for r in data) for m in ('explicit','anonymous')}
        totals[name]['hits'] = sum(r[p]['changed'] + r[p]['untouched'] for p in OTHER for r in data)
        for key in ('changed','untouched'):
            totals[name][key] = sum(r[p][key] for p in SWAPS for r in data)
    original = sum(r['original'] for r in rows)
    explicit = sum(r['explicit'] for r in rows)
    optimum = sum(rotation(r['histogram'], p) for r in rows for p in OTHER)
    t = totals['observe']
    criteria = dict(base=min(original,explicit) >= 3648, recall=t['hits'] >= 69120,
                    override=t['explicit'] >= 72960, changed=t['changed'] >= 10368,
                    protected=t['untouched'] >= 10944,
                    small=t['hits']-totals['small']['hits'] >= 3840,
                    shuffle=t['hits']-totals['shuffle']['hits'] >= 38400)
    return dict(passed=all(criteria.values()), criteria=criteria, original=original,
                explicit=explicit, rotation=optimum, totals=totals, rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    reports = {}
    for start in SEEDS:
        reports[start] = {}
        for name in NAMES:
            rows = [line(i, name=='mixed') for i in range(start, start+10)]
            report = summary(rows, start)
            reports[start][name] = report
            print(start, name, report['criteria'], report['totals'], flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(reports, out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
