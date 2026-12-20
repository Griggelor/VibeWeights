"""Read-only diagnosis of recorded PT03 practice and local training statistics."""
import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / 'docs/evidence/transfer03'
CLASSES = {'kite': ('red', 'blue'), 'chest': ('gold', 'silver')}


def softplus(x):
    return max(x, 0.0) + math.log1p(math.exp(-abs(x)))


def read(folder, name):
    return json.loads((folder / (name + '.json')).read_text())


def paired_rows(score):
    """Reconstruct payload order from practice keys and expected target labels."""
    result = []
    for family, classes in CLASSES.items():
        details = score[family]['details']
        pairs = {}
        for key, row in details.items():
            if row['expected'] in classes:
                name, world = key.rsplit('-', 1)
                pairs.setdefault(name, []).append((world, key, row['expected']))
        if len(pairs) != 4:
            raise ValueError('expected four practice pairs per family')
        for name, members in sorted(pairs.items()):
            members.sort()
            if len(members) != 2 or {x[2] for x in members} != set(classes):
                raise ValueError('invalid opposing pair')
            result.append((family, name, members))
    return result


def diagnose(folder):
    training = read(folder, 'training')
    scores = {a: read(folder, 'practice-' + a + '-score') for a in ('parent', 'ce', 'contrast')}
    pairs = paired_rows(scores['ce'])
    if pairs != paired_rows(scores['contrast']):
        raise ValueError('practice targets differ between arms')
    result = {'decision': read(folder, 'decision'), 'pairs': [], 'arms': {}}
    for arm in ('ce', 'contrast'):
        t = training['arms'][arm]
        start, end = t['trajectory'][0], t['local_final']
        if len(start['odds']) != 16 or len(end['odds']) != 16:
            raise ValueError('unexpected odds layout')
        for stats in (start, end):
            o = stats['odds']
            within = sum(softplus(-x) for x in o) / 16
            flip = sum(softplus(-sum(o[i:i+2])) for i in range(0, 16, 2)) / 8
            if abs(within-stats['within']) > 1e-5 or abs(flip-stats['flip']) > 1e-5:
                raise ValueError('recorded objective does not match odds')
        result['arms'][arm] = {
            'local_ce_initial': start['ce'], 'local_ce_final': end['ce'],
            'merged_native_ce': t['merged_native_ce'],
            'merged_minus_local_ce': t['merged_native_ce'] - end['ce'],
            'within_final': end['within'], 'flip_final': end['flip'],
            'relative_cap': t['relative_cap'], 'relative_change': t['relative_change'],
            'steps_contracted': sum(x['step_scale'] < 1 for x in t['trajectory']),
            'min_step_scale': min(x['step_scale'] for x in t['trajectory']),
            'rounding_contractions': t['rounding_contractions'],
            'practice': {f: {k: scores[arm][f][k] for k in ('singles', 'pairs', 'controls', 'gate')} for f in CLASSES},
        }
    for i, (family, name, members) in enumerate(pairs):
        row = {'family': family, 'pair': name, 'class_a': CLASSES[family][0], 'worlds': []}
        for j, (world, key, expected) in enumerate(members):
            v = {'world': world, 'key': key, 'expected': expected}
            for arm in ('ce', 'contrast'):
                t = training['arms'][arm]
                initial = t['trajectory'][0]['odds'][2*i+j]
                final = t['local_final']['odds'][2*i+j]
                v[arm] = {'initial': initial, 'final': final, 'delta': final-initial,
                          'generated': scores[arm][family]['details'][key]['actual']}
            row['worlds'].append(v)
        for arm in ('ce', 'contrast'):
            # Class-A vs class-B log odds; then symmetric and antisymmetric components.
            vals = []
            for w in row['worlds']:
                sign = 1 if w['expected'] == row['class_a'] else -1
                vals.append([sign*w[arm][k] for k in ('initial', 'final')])
            row[arm] = {stage: {'class_bias': (vals[0][j]+vals[1][j])/2,
                                'world_contrast': (vals[0][j]-vals[1][j])/2,
                                'both_positive': all(w[arm][stage] > 0 for w in row['worlds']),
                                'sum_positive': sum(w[arm][stage] for w in row['worlds']) > 0}
                        for j, stage in enumerate(('initial', 'final'))}
        result['pairs'].append(row)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=DEFAULT)
    args = parser.parse_args()
    print(json.dumps(diagnose(args.folder), indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
