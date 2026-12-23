"""Actor-disjoint question utility with teacher-routed independent performances."""
import json
import numpy as np
from . import questions11aj as aj, questions11ak as ak
from .questions11ai import episodes

ARMS = ('direct', 'sensor', 'confirm')
COST = {'direct': 0., 'sensor': .08, 'confirm': .15}


def links(scenes):
    """Teacher uses the documented action instruction key, never given to the pupil.

    The archive class is the instruction key. The matched recording is another
    actor's performance, not another view or an observation of the same event.
    """
    out = {}
    for i, (key, actor, _, _) in enumerate(scenes):
        options = [j for j, (k, p, _, _) in enumerate(scenes) if k == key and p != actor]
        if options:
            out[i] = min(options)
    return out


def records(exp, scenes, instruction=True):
    matches = links(scenes) if instruction else {}
    cache = {}
    def score(i, cam):
        key = (i, cam)
        if key not in cache:
            cache[key] = exp.head.scores(aj.feature(scenes[i][cam][:20])[0][None, :])[0]
        return cache[key]
    result = []
    for i, scene in enumerate(scenes):
        for coarse in (False, True):
            for blocked in (False, True):
                _, initial = ak.initial(exp, scene, coarse, blocked)
                pred = int(np.argmax(initial))
                sensor = int(np.argmax(initial + score(i, 3)))
                match = matches.get(i)
                confirm = None if match is None else int(np.argmax(initial + score(match, 2)))
                result.append({'scene': i, 'partner': match, 'sources': [f'scene:{i}'] + ([f'scene:{match}'] if match is not None else []),
                    'margin': aj.prediction(initial)['threshold'], 'coarse': int(coarse),
                    'truth': scene[0], 'answers': [pred, sensor, confirm]})
    return result


def configure(raw, threshold, membership=None):
    limit = threshold if membership is None else membership
    return [dict(r, context=2*r['coarse'] + int(r['margin'] >= threshold/2)) for r in raw if r['margin'] <= limit]


def estimates(rs, arms):
    n = len(rs)
    if not n:
        raise ValueError('empty calibration')
    error = sum(r['answers'][0] != r['truth'] for r in rs)
    base = error / n
    values = {}
    for arm in arms:
        index = ARMS.index(arm)
        bad = [r for r in rs if r['answers'][0] != r['truth']]
        good = [r for r in rs if r['answers'][0] == r['truth']]
        correction = sum(r['answers'][index] == r['truth'] for r in bad) / len(bad) if bad else 0.
        harm = sum(r['answers'][index] != r['truth'] for r in good) / len(good) if good else 0.
        values[arm] = {'error_probability': base, 'correction_given_error': correction,
                       'harm_given_correct': harm,
                       'utility': 1 - 2*base + 2*(base*correction-(1-base)*harm) - COST[arm]}
    return values


def fit(rs, arms):
    return {'fallback': estimates(rs, arms), 'table': {str(k): estimates([r for r in rs if r['context'] == k], arms)
            for k in sorted({r['context'] for r in rs})}}


def choose(policy, context):
    estimates_ = policy['table'].get(str(context), policy['fallback'])
    return max(estimates_, key=lambda a: estimates_[a]['utility'])


def evaluate(rs, policy, arms):
    results = {}
    for coverage in ak.COVERAGES:
        rows = [r for i, r in enumerate(rs) if ak.selected(i, coverage)]
        strategies = {}
        for strategy in ('learned', *arms):
            stats = {'n': len(rows), 'correct': 0, 'wrong': 0, 'improved': 0, 'harmed': 0,
                     'cost': 0., 'utility': 0., 'teacher_requests': 0,
                     'camera_reads': 0, 'confirmation_reads': 0, 'choices': {a: 0 for a in arms}}
            for r in rows:
                arm = choose(policy, r['context']) if strategy == 'learned' else strategy
                answer = r['answers'][ARMS.index(arm)]
                truth = r['truth']; initial = r['answers'][0]
                stats['correct'] += int(answer == truth); stats['wrong'] += int(answer != truth)
                stats['improved'] += int(initial != truth and answer == truth)
                stats['harmed'] += int(initial == truth and answer != truth)
                stats['cost'] += COST[arm]; stats['utility'] += (1 if answer == truth else -1) - COST[arm]
                stats['teacher_requests'] += int(arm == 'confirm')
                stats['camera_reads'] += int(arm == 'sensor')
                stats['confirmation_reads'] += int(arm == 'confirm')
                stats['choices'][arm] += 1
            stats['cost'] = round(stats['cost'], 4); stats['utility'] = round(stats['utility'], 4)
            strategies[strategy] = stats
        strategies['learned_minus_sensor'] = round(strategies['learned']['utility'] - strategies['sensor']['utility'], 4)
        results[str(coverage)] = strategies
    return results


def run(rows, pairs, labels):
    groups = episodes(rows, pairs)
    exp = aj.Experiment(groups['train'], len(labels))
    output = {'actors': {k: sorted({e[1] for e in v}) for k, v in groups.items()},
              'scenes': {k: len(v) for k, v in groups.items()}, 'costs': COST,
              'instruction_key': 'archive action class, visible only to teacher for routing', 'conditions': {}}
    for instruction in (True, False):
        arms = ARMS if instruction else ARMS[:2]
        raw = records(exp, groups['cal'], instruction)
        test = records(exp, groups['test'], instruction)
        if instruction:
            raw = [r for r in raw if r['partner'] is not None]
            test = [r for r in test if r['partner'] is not None]
        threshold = float(np.median([r['margin'] for r in raw]))
        cal = configure(raw, threshold); exam = configure(test, threshold)
        policy = fit(cal, arms)
        conflict = next((r for r in cal if r['answers'][0] != r['truth'] and r['answers'][1] == r['truth']), None)
        if conflict is None:
            raise ValueError('no contradictory calibration source')
        removed = f"scene:{conflict['scene']}"
        remaining = aj.withdraw(raw, [removed])
        new_threshold = float(np.median([r['margin'] for r in remaining]))
        reduced = configure(remaining, new_threshold)
        rebuilt = fit(reduced, arms)
        restored = fit(configure(json.loads(json.dumps(remaining)), new_threshold), arms)
        after = evaluate(configure(test, new_threshold, threshold), rebuilt, arms)
        output['conditions']['instruction' if instruction else 'no_instruction'] = {
            'threshold': threshold, 'calibration_cases': len(cal), 'examined_uncertain': len(exam),
            'teacher_matched_scenes': len({r['scene'] for r in test if r['partner'] is not None}),
            'policy': policy, 'before': evaluate(exam, policy, arms),
            'withdrawal': {'source': removed, 'removed_records': len(raw)-len(remaining),
                'removed_dependent_records': sum(removed in r['sources'][1:] for r in raw),
                'retained_source_references': sum(removed in r['sources'] for r in remaining),
                'threshold': new_threshold, 'reload_equal': rebuilt == restored,
                'reload_test_equal': after == evaluate(configure(test, new_threshold, threshold), restored, arms),
                'after': after}}
    return output
