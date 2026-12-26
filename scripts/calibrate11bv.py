"""One fixed intervention on calibration data. The test and thresholds stay fixed."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import routing11bt as bt


def paired(rows, baseline):
    reference = {(row['seed'], row['steps']): row for row in baseline}
    if len(reference) != len(baseline) or not reference:
        raise ValueError('incomplete calibration reference')
    for row in rows:
        other = reference.pop((row['seed'], row['steps']))
        if (tuple(row['old']) != tuple(other['old']) or row['voices'] != other['voices']
                or any(row['arms'][a][k] != other['arms'][a][k]
                       for a in ('bo', 'frozen') for k in ('sha256', 'counts', 'bytes'))):
            raise ValueError('unpaired controls')
    if reference:
        raise ValueError('missing intervention')


def run(x, source):
    if (source['features_sha256'] != sha256(x.tobytes()).hexdigest()
            or source['correlation_multiplier'] != .5):
        raise ValueError('wrong material or strategy')
    seeds = (*bt.SEEDS, 57780, 67780)
    fresh = [r for i, old in enumerate(bt.lab.SPLITS)
             for r in bt.line(x, old, seeds[-1]+i, None, shrink=True)]
    rows = [r for seed in seeds for i, old in enumerate(bt.lab.SPLITS)
            for r in bt.line(x, old, seed+i, None, shrink=True, separate=True)]
    # Only use the reference for comparison, never to fit a threshold.
    baseline = source['rows'] + fresh
    paired(rows, baseline)
    report = bt.summarize(rows, seeds)
    report.update(baseline=bt.summarize(baseline, seeds)['groups'], fresh_controls=fresh,
                  features_sha256=source['features_sha256'], calibration=[20, 23, 26, 29])
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--reference', type=Path,
                        default=Path('docs/evidence/pt11/shrink11bu/shrink.json'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    report = run(bt.lab.bn.material(args.data)[0], json.loads(args.reference.read_bytes()))
    report['seconds'] = perf_counter()-start
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(report, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
    print(report['passed'], report['better_than_bias'], report['seconds'])
