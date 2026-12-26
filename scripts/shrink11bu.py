"""One fixed off-diagonal shrinkage, same reference and isolation as BT."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import routing11bt as bt


def check(rows, source):
    reference = {(row['seed'], row['steps']): row for row in source['rows']}
    if not reference or len(reference) != len(source['rows']):
        raise ValueError('bad reference')
    for row in rows:
        if row['seed'] >= 57780:
            continue
        original = reference.pop((row['seed'], row['steps']))
        for arm in ('frozen', 'bo', 'bias', 'diagonal'):
            for field in ('sha256', 'counts', 'bytes'):
                if row['arms'][arm][field] != original['arms'][arm][field]:
                    raise ValueError('BT control drift')
    if reference:
        raise ValueError('unused reference rows')


def run(data, source):
    x, _ = bt.lab.bn.material(data)
    if source['features_sha256'] != sha256(x.tobytes()).hexdigest():
        raise ValueError('AY mismatch')
    seeds = (*bt.SEEDS, 57780)
    rows = [r for seed in seeds for i, old in enumerate(bt.lab.SPLITS)
            for r in bt.line(x, old, seed+i, None, shrink=True)]
    check(rows, source)
    report = bt.summarize(rows, seeds)
    report.update(features_sha256=source['features_sha256'], correlation_multiplier=.5)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--reference', type=Path,
                        default=Path('docs/evidence/pt11/routing11bt/routing.json'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    report = run(args.data, json.loads(args.reference.read_bytes()))
    report['seconds'] = perf_counter()-start
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(report, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
    print(report['passed'], report['better_than_bias'], report['seconds'])
