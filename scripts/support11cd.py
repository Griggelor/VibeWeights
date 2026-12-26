"""Cross the number of unlabelled calibration objects with the number of pairs."""
import argparse
import json
from pathlib import Path

import numpy as np
import separate11bz as bz
import permutations11cc as cc
from subspace11ca import intervention_frames

SEEDS = (51800, 101800)
ARMS = {'small': (12,12), 'observe': (72,12), 'pair': (12,72),
        'both': (72,72), 'shuffle': (72,12)}


def blocks(facts, held, rng):
    groups = [rng.permutation(np.flatnonzero((facts == i) & (held == j)))
              for i in range(4) for j in range(4) if j != i]
    order = np.array(groups).T.ravel()
    if len(order) != 96 or not np.array_equal(np.sort(order), np.arange(96)):
        raise ValueError('expected 12 balanced groups')
    return order[:72], order[72:]


def line(seed):
    facts, withheld, seen, _ = bz.world(seed)
    closed = bz.examples(facts, np.full((bz.N,1), -1))
    opened = bz.examples(facts, seen)
    weights = bz.train(seed, closed, opened)
    cal, test = blocks(facts, withheld, np.random.default_rng(seed+400000))
    frames = {}
    for n in (12,72):
        signals, directions = intervention_frames(weights, closed[0], opened[0], cal[:n], seed)
        frames[n] = signals, directions['protected']
    held = bz.examples(facts, withheld[:,None])
    result = {}
    for name, (m,n) in ARMS.items():
        result[name] = cc.assay(weights, facts, closed, held, cal[:n], test, frames[m][1],
                                frames[n][0], seed, shuffle=name=='shuffle')
    return result


def summarize(rows, start):
    reports = {arm: cc.summary([r[arm] for r in rows], start, n_test=24) for arm in ARMS}
    for r in rows:
        if len({a['model'] for a in r.values()}) != 1:
            raise ValueError('unpaired donors')
    def hits(row):
        return sum(a['changed'] + a['untouched'] for k,a in row['counts'].items()
                   if cc.oracle(tuple(map(int, k))) < 4)
    contrasts = {}
    for a,b in [('observe','small'), ('both','pair'), ('pair','small'), ('both','observe'),
                ('observe','shuffle')]:
        diff = [hits(r[a])-hits(r[b]) for r in rows]
        if sum(diff) != reports[a]['hits']-reports[b]['hits']:
            raise AssertionError('paired comparison drift')
        contrasts[a+'_'+b] = diff
    success = (reports['observe']['passed'] and sum(contrasts['observe_small']) >= 3840
               and sum(contrasts['both_observe']) <= 2304)
    return dict(observation_target=success, contrasts=contrasts, arms=reports)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    reports = {}
    for start in SEEDS:
        report = summarize([line(s) for s in range(start, start+10)], start)
        reports[start] = report
        print(start, report['observation_target'], {k:v['hits'] for k,v in report['arms'].items()}, flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(reports, out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
