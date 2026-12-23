"""Selective paired IXMAS camera use with actor-disjoint calibration."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import numpy as np
from episodes11ah import capture
from vibeweights.questions11ai import episodes
from vibeweights import questions11aj as aj

PRICE = .08


def score(exp, frames):
    return exp.head.scores(aj.feature(frames[:20])[0][None, :])[0]


def context(scores, threshold):
    return int(aj.prediction(scores)['threshold'] >= threshold)


def fit(records):
    def delta(rows):
        return sum(2*(int(r['combined'] == r['truth'])-int(r['first'] == r['truth']))-PRICE for r in rows)/len(rows)
    if not records:
        raise ValueError('empty calibration')
    return {'fallback': delta(records), 'table': {str(c): delta([r for r in records if r['context'] == c])
            for c in sorted({r['context'] for r in records})}}


def choose(policy, ctx):
    return policy['table'].get(str(ctx), policy['fallback']) > 0


def run(rows, pairs, labels):
    groups = episodes(rows, pairs)
    exp = aj.Experiment(groups['train'], len(labels))
    calibration = []
    for scene in groups['cal']:
        a, b = score(exp, scene[2]), score(exp, scene[3])
        calibration.append({'truth': scene[0], 'first': int(a.argmax()), 'combined': int((a+b).argmax()),
                            'margin': aj.prediction(a)['threshold']})
    threshold = float(np.median([r['margin'] for r in calibration]))
    for r in calibration:
        r['context'] = int(r['margin'] >= threshold)
    policy = fit(calibration)
    stats = {k: {'n': 0, 'correct': 0, 'wrong': 0, 'camera1_reads': 0, 'camera5_reads': 0,
                 'extra_reads': 0, 'utility': 0.} for k in ('learned', 'camera1', 'camera5', 'both', 'teacher')}
    # Each strategy is actually executed separately. The learned path reads camera 5
    # only after the decision. Teacher is an oracle upper bound and pays its read.
    for scene in groups['test']:
        truth = scene[0]
        for name, result in stats.items():
            a = score(exp, scene[2]) if name != 'camera5' else None
            use = name in ('camera5', 'both', 'teacher') or (name == 'learned' and choose(policy, context(a, threshold)))
            b = score(exp, scene[3]) if use else None
            if name == 'camera5': answer = int(b.argmax())
            elif name == 'teacher':
                choices = [int(a.argmax()), int(b.argmax()), int((a+b).argmax())]
                answer = truth if truth in choices else choices[0]
            else: answer = int((a+b).argmax()) if use else int(a.argmax())
            extra = int(use and name != 'camera5')
            result['n'] += 1; result['correct'] += int(answer == truth); result['wrong'] += int(answer != truth)
            result['camera1_reads'] += int(a is not None); result['camera5_reads'] += int(b is not None)
            result['extra_reads'] += extra
            result['utility'] += (1 if answer == truth else -1) - PRICE*extra
    for result in stats.values(): result['utility'] = round(result['utility'], 4)
    return {'setup': {'actors': {k: sorted({e[1] for e in v}) for k, v in groups.items()},
                      'scenes': {k: len(v) for k, v in groups.items()}, 'threshold': threshold,
                      'price_second_camera': PRICE, 'policy': policy,
                      'teacher': 'oracle chooses among first, second, fused after reading both'},
            'results': stats}


def main(path):
    rows, pairs, labels = capture(path)
    result = run(rows, pairs, labels)
    records = [{'key': 'setup', **result['setup']}] + [{'key': k, **v} for k, v in result['results'].items()]
    for record in records:
        line = 'PT11AM ASK '+json.dumps(record, sort_keys=True, separators=(',', ':'), allow_nan=False)
        if len(line.encode()) >= 7000: raise ValueError('PT11AM output exceeds limit')
        print(line, flush=True)

if __name__ == '__main__':
    main(sys.argv[1])
