"""Preregistered visual questions and source-linked calibration withdrawal."""
import json
import numpy as np
from .action11ah import feature, Readout
from .questions11ai import episodes, variant

ARMS = ('direct', 'window', 'sensor', 'take', 'abstain')
COST = {'direct': 0., 'window': .02, 'sensor': .08, 'take': .15, 'abstain': 0.}


def prediction(scores):
    order = np.argsort(-np.asarray(scores), kind='stable')
    a, b = map(int, order[:2])
    return {'first': a, 'alternative': b, 'threshold': float(scores[a] - scores[b]), 'gaps': [float(scores[a] - v) for v in scores]}


def changes_pair(plan, extra):
    """The observation must exceed the recorded gap to reverse this pair."""
    return float(extra[plan['alternative']] - extra[plan['first']]) > plan['threshold']


def changes_prediction(plan, extra):
    relative = np.asarray(extra) - np.asarray(plan['gaps'])
    return int(np.argmax(relative)) != plan['first']


def fit_policy(records):
    if not records:
        raise ValueError('no calibration records')
    def values(rs):
        return [float(np.mean([r['rewards'][i] for r in rs])) - COST[a] for i, a in enumerate(ARMS)]
    return {'fallback': values(records), 'table': {str(k): values([r for r in records if r['context'] == k]) for k in sorted({r['context'] for r in records})}}


def choose(policy, context):
    return ARMS[int(np.argmax(policy['table'].get(str(context), policy['fallback'])))]


def withdraw(records, sources):
    """Remove every dependent observation for each withdrawn scene source."""
    sources = set(sources)
    return [r for r in records if not sources.intersection(r['sources'])]


class Experiment:
    def __init__(self, train, nlabels):
        self.vectors, targets = [], []
        for label, person, a, b in train:
            for frames in (a, b):
                self.vectors.append(feature(frames[:20])[0]); targets.append(label)
        self.vectors = np.stack(self.vectors)
        self.head = Readout().fit(self.vectors, np.eye(nlabels)[targets])
        # Retrieval uses only input features and training statistics, never the target.
        self.bank = self.head._normalize(self.vectors)
        self.bank_scores = self.head.scores(self.vectors)

    def record(self, scene, scene_id, coarse, blocked):
        label, person, first, second = scene
        initial_vector = feature(variant(first[:20], coarse, blocked))[0]
        initial = self.head.scores(initial_vector[None, :])[0]
        plan = prediction(initial)  # fixed before any supplemental observation
        window = self.head.scores(feature(variant(first[4:24], coarse, blocked))[0][None, :])[0]
        sensor = self.head.scores(feature(second[:20])[0][None, :])[0]
        query = self.head._normalize(initial_vector[None, :])[0]
        index = int(np.argmin(((self.bank - query) ** 2).sum(axis=1)))
        take = self.bank_scores[index]
        extras = [window, sensor, take]
        answers = [plan['first']] + [int(np.argmax(initial + x)) for x in extras] + [-1]
        rewards = [0 if a == -1 else (1 if a == label else -1) for a in answers]
        return {'scene': scene_id, 'sources': [f'scene:{scene_id}', f'window:{scene_id}', f'sensor:{scene_id}', f'take:{index}'],
                'person': person, 'coarse': int(coarse), 'blocked': int(blocked),
                'margin': plan['threshold'], 'plan': plan, 'answers': answers, 'rewards': rewards,
                'pair_changes': [bool(changes_pair(plan, x)) for x in extras],
                'predicted_changes': [bool(changes_prediction(plan, x)) for x in extras]}


    def lazy(self, scene, coarse, blocked, threshold, policy):
        """Preregister and choose before extracting the selected observation."""
        _, _, first, second = scene
        initial_vector = feature(variant(first[:20], coarse, blocked))[0]
        initial = self.head.scores(initial_vector[None, :])[0]
        plan = prediction(initial)
        context = int(coarse) * 2 + int(plan['threshold'] >= threshold / 2)
        arm = choose(policy, context)
        calls, lookups = 1, 0
        if arm == 'window':
            extra = self.head.scores(feature(variant(first[4:24], coarse, blocked))[0][None, :])[0]
            calls += 1
        elif arm == 'sensor':
            extra = self.head.scores(feature(second[:20])[0][None, :])[0]
            calls += 1
        elif arm == 'take':
            query = self.head._normalize(initial_vector[None, :])[0]
            index = int(np.argmin(((self.bank - query) ** 2).sum(axis=1)))
            extra = self.bank_scores[index]
            lookups += 1
        else:
            return arm, -1 if arm == 'abstain' else plan['first'], calls, lookups
        return arm, int(np.argmax(initial + extra)), calls, lookups


def make_records(exp, scenes):
    return [exp.record(scene, i, coarse, blocked) for i, scene in enumerate(scenes)
            for coarse in (False, True) for blocked in (False, True)]


def evaluate(records, policy, arm):
    selected = [choose(policy, r['context']) if arm == 'learned' else arm for r in records]
    counts = {a: selected.count(a) for a in ARMS}
    rewards = [r['rewards'][ARMS.index(a)] for r, a in zip(records, selected)]
    return {'n': len(records), 'correct': sum(x == 1 for x in rewards), 'wrong': sum(x == -1 for x in rewards),
            'abstained': sum(x == 0 for x in rewards),
            'utility': round(sum(x - COST[a] for x, a in zip(rewards, selected)), 4), 'choices': counts,
            'logical_feature_calls': len(records) + sum(counts[a] for a in ('window', 'sensor')),
            'bank_lookups': counts['take']}


def configure(records, threshold):
    out = json.loads(json.dumps(records))
    for r in out:
        r['context'] = r['coarse'] * 2 + int(r['margin'] >= threshold / 2)
    return out


def lazy_check(exp, scenes, records, policy, threshold):
    counts = {a: 0 for a in ARMS}
    features = lookups = mismatches = 0
    for r in records:
        arm, answer, n, b = exp.lazy(scenes[r['scene']], bool(r['coarse']), bool(r['blocked']), threshold, policy)
        expected = choose(policy, r['context'])
        mismatches += int(arm != expected or answer != r['answers'][ARMS.index(expected)])
        counts[arm] += 1
        features += n
        lookups += b
    expected = evaluate(records, policy, 'learned')
    if mismatches or counts != expected['choices'] or features != expected['logical_feature_calls'] or lookups != expected['bank_lookups']:
        raise AssertionError('lazy execution differs from fixed comparison')
    return {'matched': True, 'features': features, 'bank_lookups': lookups}


def run(rows, pairs, labels):
    groups = episodes(rows, pairs)
    exp = Experiment(groups['train'], len(labels))
    cal_all = make_records(exp, groups['cal'])
    test_all = make_records(exp, groups['test'])
    threshold = float(np.median([r['margin'] for r in cal_all]))
    cal = [r for r in configure(cal_all, threshold) if r['margin'] <= threshold]
    test = [r for r in configure(test_all, threshold) if r['margin'] <= threshold]
    if not cal or not test:
        raise ValueError('no uncertain cases')
    conflicts = sorted({r['scene'] for r in cal if r['rewards'][0] == -1 and 1 in r['rewards'][1:4]})
    if len(conflicts) < 2:
        raise ValueError('need at least two contradictory calibration scenes')
    removed = [f'scene:{x}' for x in conflicts[:2]]
    remaining_all = withdraw(cal_all, removed)
    def rebuild(raw):
        limit = float(np.median([r['margin'] for r in raw]))
        retained = [r for r in configure(raw, limit) if r['margin'] <= limit]
        return limit, retained, fit_policy(retained)
    new_threshold, reduced, rebuilt = rebuild(remaining_all)
    loaded_threshold, loaded_records, loaded = rebuild(json.loads(json.dumps(remaining_all)))
    after_test = configure(test, new_threshold)  # paired pre-withdrawal exam cases
    reloaded_test = configure(test, loaded_threshold)
    policy = fit_policy(cal)
    strategies = {a: evaluate(test, policy, a) for a in ('learned', *ARMS)}
    natural = [r for r in test if not r['coarse'] and not r['blocked']]
    main_lazy = lazy_check(exp, groups['test'], test, policy, threshold)
    after_lazy = lazy_check(exp, groups['test'], after_test, rebuilt, new_threshold)
    reload_lazy = lazy_check(exp, groups['test'], reloaded_test, loaded, loaded_threshold)
    contexts = sorted({r['context'] for r in cal})
    return {'actors': {k: sorted({e[1] for e in v}) for k, v in groups.items()},
            'scenes': {k: len(v) for k, v in groups.items()}, 'classes': len(labels),
            'uncertainty_threshold': threshold, 'calibration_cases': len(cal), 'test_cases': len(test),
            'costs': COST, 'strategies': strategies,
            'natural_uncertain': {a: evaluate(natural, policy, a) for a in ('learned', *ARMS)},
            'lazy': main_lazy,
            'preregistration': {'cases': len(test), 'pair_reversals': {a: sum(r['pair_changes'][i] for r in test) for i, a in enumerate(ARMS[1:4])},
                                'answer_changes': {a: sum(r['answers'][i+1] != r['answers'][0] for r in test) for i, a in enumerate(ARMS[1:4])},
                                'rule_disagreements': {a: sum(r['predicted_changes'][i] != (r['answers'][i+1] != r['answers'][0]) for r in test) for i, a in enumerate(ARMS[1:4])}},
            'calibration_computed_features': len(cal_all) * 3, 'test_computed_features': len(test_all) * 3,
            'withdrawal': {'sources': removed, 'removed_all_variants': len(cal_all) - len(remaining_all), 'remaining_cases': len(reduced),
                           'threshold': new_threshold,
                           'changed_contexts': sum(choose(policy, k) != choose(rebuilt, k) for k in contexts),
                           'reload_policy_equal': rebuilt == loaded and new_threshold == loaded_threshold and reduced == loaded_records,
                           'reload_test_equal': evaluate(after_test, rebuilt, 'learned') == evaluate(reloaded_test, loaded, 'learned'),
                           'after_lazy': after_lazy, 'reload_lazy': reload_lazy,
                           'after': evaluate(after_test, rebuilt, 'learned')}}
