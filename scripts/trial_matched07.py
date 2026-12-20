#!/usr/bin/env python3
"""PT07 matched-movement control; calibration never reads evaluation examples."""
import argparse
import copy
import importlib.util
import json
import math
from pathlib import Path
import statistics
import sys
import time

spec = importlib.util.spec_from_file_location('rates07', Path(__file__).with_name('trial_rates07.py'))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
STYLES = ('long', 'short', 'mixed')
CALIBRATION_SEEDS = (20, 21, 22)
TEST_SEEDS = tuple(range(3, 11))
CANDIDATES = tuple(i / 10 for i in range(1, 11))


def total_movement(start, end):
    groups = base.distance(start, end)
    return math.sqrt(groups['shared'] ** 2 + math.fsum(x*x for x in groups['heads'].values()))


def train(start, schedules, rates):
    model = copy.deepcopy(start)
    for schedule in schedules:
        for subject, row in schedule:
            base.step(model, subject, row, *rates)
    return model


def make_schedules(seed):
    return {(style, order): [base.schedule(seed, order, style, epoch) for epoch in range(2)]
            for style in STYLES for order in range(3)}


def calibrate(seeds=CALIBRATION_SEEDS):
    # The only selection statistic is mean total parameter displacement.
    moves = {factor: [] for factor in CANDIDATES}
    target = []
    for seed in seeds:
        start = base.pretrain(seed)
        schedules = make_schedules(seed)
        for order in range(3):
            for style in STYLES:
                rows = schedules[style, order]
                target.append(total_movement(start, train(start, rows, (.1, 1.))))
                for factor in CANDIDATES:
                    moves[factor].append(total_movement(start, train(start, rows, (factor, factor))))
    mean_target = statistics.fmean(target)
    means = {factor: statistics.fmean(values) for factor, values in moves.items()}
    selected = min(CANDIDATES, key=lambda x: (abs(means[x] - mean_target), x))
    return {'selected': selected, 'target_mean': mean_target,
            'candidate_means': {str(factor): means[factor] for factor in CANDIDATES}}


def predictions(model, subject, examples):
    return [(base.forward(model, subject, x)[1] >= .5) == bool(y) for x, y in examples]


def describe(values, include_values=False):
    # One value per independent start, each already averaged over order.
    result = {'mean': round(statistics.fmean(values), 6),
              'sd': round(statistics.stdev(values), 6),
              'min': round(min(values), 6), 'max': round(max(values), 6)}
    if include_values:
        result['per_seed'] = [round(x, 6) for x in values]
    return result


def experiment():
    calibration = calibrate()
    factor = calibration['selected']
    variants = dict(base.RATES)
    variants['matched'] = (factor, factor)
    trained = {}
    starts = {}
    controls_ok = True
    # All training is complete before even generating the final split.
    for seed in TEST_SEEDS:
        start = base.pretrain(seed)
        starts[seed] = start
        snapshot = copy.deepcopy(start)
        for (style, order), schedules in make_schedules(seed).items():
            for name, rates in variants.items():
                model = train(start, schedules, rates)
                restored = json.loads(json.dumps(model, sort_keys=True, allow_nan=False))
                continued = copy.deepcopy(model)
                subject, row = schedules[0][0]
                base.step(restored, subject, row, *rates)
                base.step(continued, subject, row, *rates)
                controls_ok &= (start == snapshot and restored == continued and
                                model['heads']['omitted'] == start['heads']['omitted'])
                trained[seed, style, order, name] = model
    assert controls_ok
    records = {}
    development = {}
    for seed in TEST_SEEDS:
        dev = {s: base.examples(s, 'development', 96, seed) for s in base.SUBJECTS}
        for style in STYLES:
            for order in range(3):
                for name in variants:
                    development[seed, style, order, name] = base.evaluate(trained[seed, style, order, name], dev)['new']['accuracy']
    # The final split is generated only after all training and development checks.
    for seed in TEST_SEEDS:
        final = {s: base.examples(s, 'final', 96, seed) for s in base.SUBJECTS}
        before = {s: predictions(starts[seed], s, final[s]) for s in base.SUBJECTS}
        for style in STYLES:
            for order in range(3):
                for name in variants:
                    model = trained[seed, style, order, name]
                    per_subject = {}
                    losses = base.evaluate(model, final)
                    for subject in base.SUBJECTS:
                        after = predictions(model, subject, final[subject])
                        original = before[subject]
                        per_subject[subject] = {
                            'before': sum(original)/len(original),
                            'after': sum(after)/len(after),
                            'loss': losses[subject]['loss'],
                            'lost': sum(a and not b for a,b in zip(original, after))/len(after),
                            'gained': sum(not a and b for a,b in zip(original, after))/len(after)}
                    records[seed, style, order, name] = {'subjects': per_subject,
                        'movement': total_movement(starts[seed], model),
                        'dev_new': development[seed, style, order, name],
                        'worst': min(x['after'] for x in per_subject.values())}
    # Aggregate the three dependent orders before any across-start statistics.
    def per_seed(style, name, getter):
        return [statistics.fmean(getter(records[seed, style, order, name]) for order in range(3))
                for seed in TEST_SEEDS]
    summary, paired = {}, {}
    for style in STYLES:
        for name in variants:
            entry = {'movement': describe(per_seed(style, name, lambda r: r['movement'])),
                     'worst': describe(per_seed(style, name, lambda r: r['worst'])),
                     'dev_new': describe(per_seed(style, name, lambda r: r['dev_new'])), 'subjects': {}}
            for subject in base.SUBJECTS:
                entry['subjects'][subject] = {metric: describe(per_seed(style, name,
                    lambda r, s=subject, m=metric: r['subjects'][s][m]))
                    for metric in ('before', 'after', 'loss', 'lost', 'gained')}
            summary[style + ':' + name] = entry
        for control in ('1/1', '.1/.1', '0/1', 'matched'):
            entry = {}
            for subject in base.SUBJECTS:
                entry[subject] = {}
                for metric in ('after', 'lost', 'gained'):
                    left = per_seed(style, '.1/1', lambda r, s=subject, m=metric: r['subjects'][s][m])
                    right = per_seed(style, control, lambda r, s=subject, m=metric: r['subjects'][s][m])
                    entry[subject][metric] = describe([a-b for a,b in zip(left, right)], metric == 'after')
            paired[style + ':.1/1-' + control] = entry
    return {'protocol': {'calibration_seeds': CALIBRATION_SEEDS, 'test_seeds': TEST_SEEDS,
                         'orders_per_start': 3, 'examples_per_final_subject': 96,
                         'equivalence_tolerance': .05, 'development_target': .75,
                         'rounding': 'output rounded to 6 decimals, selection unrounded'},
            'calibration': calibration, 'controls': {'start_unchanged_omitted_head_unchanged_and_restart_equal': controls_ok}, 'summary': summary, 'paired_final_differences': paired}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--timing', action='store_true')
    args = parser.parse_args()
    start = time.perf_counter()
    result = experiment()
    print(json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False))
    if args.timing:
        print(json.dumps({'elapsed_seconds': round(time.perf_counter()-start, 3)}), file=sys.stderr)


if __name__ == '__main__':
    main()
