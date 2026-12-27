"""Short-text native R2 depth comparison with an independent FP64 attention check."""
import argparse
from pathlib import Path
import sys
import time

import numpy as np

import depth11cy as lab
from matching11df import emit
import oracle11di
from vibeweights import full11di
from vibeweights.tensor11cn import parse_json


# PT11CY before starting DI. No fourth-block readout entered this inventory.
PREVIOUS = {
    '1': 'bdb3da4750d629641d4d6cdcb7166f599e790f69d1706d93e6be2e438b5919a0',
    '2': 'ac44de1b19aa158a6acf8208c56e4c02e844f40e9abae84a8234755b6f91b7ba',
    '3': 'cdd05c69dee7b1b47932129e1e57b6ec4cd8a7ce39c29eb1b37b1f4dec237479',
    'ngrams': '9983b708f53d0814e71bffe0a0c1bebb9566f1e7cbe335d11cccf146dc64af66',
}
CORPUS = '04e6606b390731f07ea929af2913ab0f9c7eb18b7e967dbe84f6a576fc3d8b51'


def verify(front, root, record, lookup):
    first = lab.first
    controls = lab.verify(front, root, record, lookup)

    def inputs(ids):
        x = front.start(ids)
        for i in range(3):
            if i == 1:
                x = lab.pe.ple(x, ids, front.weights[1], front.cfg, lookup)
            x = front.block(x[None], i, augmented=i == 1)[1][0]
        return x

    short = inputs(lab.PRIMARY)
    long = inputs(lab.LONG)
    if first.digest(front.read(short[None])) != controls['final']:
        raise ArithmeticError('three-layer input drift')
    a, primary = first.verify(front, root, record, 3, short, reference=oracle11di.reference)
    b, extended = first.verify(front, root, record, 3, long, reference=oracle11di.reference)
    error = first.relative(b[:len(a)], a)

    def branch(**kwargs):
        return full11di.context(long[None], front.weights[3], front.cfg, **kwargs)['branch']

    baseline = branch()
    position = first.relative(branch(rotary=False), baseline)
    history = first.relative(branch(diagonal=True), baseline)
    if not (error < 1e-4 and position > 1e-6 and history > 1e-6):
        raise ArithmeticError(f'causality or intervention failed {error}, {position}, {history}')
    return dict(previous=controls, primary=primary, extended=extended,
                prefix_error=error, rotary_effect=position, history_effect=history)


def compare(results):
    arms = results['features']
    if set(arms) != {'1', '2', '3', '4', 'pre'}:
        raise ArithmeticError('incomplete depth controls')
    for row in [*arms.values(), results['ngrams']]:
        groups = row['by_split']
        if (set(groups) != set(lab.cz.SPLITS)
                or any(type(n) is not int or not 0 <= n <= 64 for n in groups.values())
                or type(row['correct']) is not int or sum(groups.values()) != row['correct']
                or type(row['unsupported']) is not int or not 0 <= row['unsupported'] <= 192-row['correct']):
            raise ArithmeticError('inconsistent CZ subgroup or result totals')
    checks = {key: arms[key] for key in '123'}
    checks['ngrams'] = results['ngrams']
    if (results['data_sha256'] != CORPUS
            or {k: v['pred_sha256'] for k, v in checks.items()} != PREVIOUS):
        raise ArithmeticError('changed CZ corpus or earlier predictions')
    checks['pre'] = arms['pre']
    full = arms['4']
    return all(full['correct'] > v['correct'] and full['unsupported'] <= v['unsupported']
               and all(full['by_split'][k] >= v['by_split'][k] for k in full['by_split'])
               for v in checks.values())


def study(front, lookup):
    stats = dict(routed_macs=[0]*4)
    experts = [set() for _ in range(4)]

    def transform(x, ids):
        states = {}
        for i in range(4):
            if i == 1:
                x = np.stack([lab.pe.ple(row, seq, front.weights[1], front.cfg, lookup)
                              for row, seq in zip(x, ids, strict=True)])
            pre, x, trace = front.block(x, i, augmented=i == 1)
            stats['routed_macs'][i] += int(trace.macs)
            experts[i].update(trace.experts_executed)
            if i == 3:
                states['pre'] = front.read(pre['residual'])
            states[str(i+1)] = front.read(x)
        return states

    results = lab.cz.run(lambda texts: lab.first.select(texts, front, transform, stats))
    stats['distinct_experts'] = [len(v) for v in experts]
    results['work'] = stats
    results['accepted'] = compare(results)
    return results


def run(root, replay):
    start = time.perf_counter()
    meta = parse_json((root/'recipe.json').read_bytes())
    record = meta['record']
    front = lab.cy.Front(root, record)
    if front.depth != 4:
        raise ValueError('expected first four R2 blocks')
    lookup = lab.load_rows(root/'rows.vw', meta['table'], lab.plan(front))
    technical = verify(front, root, record, lookup)
    print('VWINFO verified fourth block', technical, flush=True)
    results = study(front, lookup)
    emit(root/'report.json', dict(**meta, technical=technical, relations=results), replay)
    if sys.platform.startswith('linux'):
        import resource
        print('VWINFO timing', round(time.perf_counter()-start, 3),
              'peak_rss_kib', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--model-dir', type=Path)
    modes.add_argument('--run', action='store_true')
    modes.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    if args.model_dir:
        record = lab.cy.export(args.model_dir, args.out, depth=4)
        lab.prepare(args.out, record, (args.model_dir/name for name in lab.store.SHARDS))
    else:
        run(args.out, args.replay)
