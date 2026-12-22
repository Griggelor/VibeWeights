"""Actor-disjoint question selection with separately metered, lazy interventions."""
import json
import numpy as np
from .action11ah import feature, Readout

ACTIONS = ('direct', 'window', 'sensor', 'clarify', 'abstain')
PRICES = (0.02, 0.08, 0.25)


def episodes(rows, pairs):
    """Recover scene identity from capture's paired array views, not label adjacency."""
    lookup = {}
    for group in ('train', 'cal', 'test'):
        for label, person, camera, frames in rows[group]:
            if camera in (1, 5):
                lookup[id(frames)] = (label, person, camera, frames)
    result = {k: [] for k in ('train', 'cal', 'test')}
    for group in ('train', 'cal', 'test'):
        for label, a, b in pairs[group]:
            # capture() constructs these slices directly from the arrays in rows.
            ra, rb = lookup.get(id(a.base)), lookup.get(id(b.base))
            if ra is None or rb is None or ra[:2] != rb[:2] or ra[0] != label or (ra[2], rb[2]) != (1, 5):
                raise ValueError('paired views cannot be traced to rows')
            person = ra[1]
            split = 'train' if person < 3 else 'cal' if person < 5 else 'test'
            result[split].append((label, person, ra[3], rb[3]))
    people = [set(x[1] for x in result[k]) for k in result]
    if list(map(len, people)) != [3, 2, 2] or any(not result[k] for k in result):
        raise ValueError('expected complete pairs for seven actors')
    return result


def variant(frames, coarse, blocked):
    f = frames.copy()
    if coarse:
        f = f[:, ::2, ::2].repeat(2, 1).repeat(2, 2)
    if blocked:
        f[:, 6:42, 16:48] = 128
    return f


def context(scores, coarse, contrast, ambiguous, direction):
    s = np.sort(scores)
    # The direction is hidden when the instruction is ambiguous.
    return '%d%d%d%d%d' % (coarse, contrast < 1., s[-1] - s[-2] >= .15, ambiguous, 0 if ambiguous else direction)


class Experiment:
    def __init__(self, train, labels):
        self.grouping = np.array([int(a in (3, 4, 7, 9, 10, 12)) for a in labels])
        x, y = [], []
        for label, _, a, b in train:
            for frames in (a, b):
                x.append(feature(frames[:20])[0]); y.append(label)
        self.head = Readout().fit(np.stack(x), np.eye(len(labels))[y])

    def score(self, frames, counts):
        counts['features'] += 1
        return self.head.scores(feature(frames)[0][None, :])[0]

    def attempt(self, episode, coarse, blocked, ambiguous, direction, choice, counts):
        label, _, first, second = episode
        visible = variant(first[:20], coarse, blocked)
        initial = self.score(visible, counts)
        contrast = float(np.std(visible[:, 16:32, 24:40]))
        key = context(initial, coarse, contrast, ambiguous, direction)
        assumed_direction = 0 if ambiguous else direction
        action = choice(key) if callable(choice) else choice
        counts[action] += 1
        if action == 'direct': answer = int(self.grouping[initial.argmax()]) ^ assumed_direction
        elif action == 'window':
            answer = int(self.grouping[(initial + self.score(variant(first[4:24], coarse, blocked), counts)).argmax()]) ^ assumed_direction
        elif action == 'sensor':
            answer = int(self.grouping[(initial + self.score(second[:20], counts)).argmax()]) ^ assumed_direction
        elif action == 'clarify': answer = int(self.grouping[initial.argmax()]) ^ direction
        elif action == 'abstain': answer = -1
        else: raise ValueError('unknown action')
        return key, answer


def fit_policy(records, price):
    table = {}
    for key in sorted({r['key'] for r in records}):
        selected = [r for r in records if r['key'] == key]
        table[key] = [float(np.mean([r['rewards'][i] for r in selected])) - (price if i in (1, 2, 3) else 0.) for i in range(5)]
    fallback = [float(np.mean([r['rewards'][i] for r in records])) - (price if i in (1, 2, 3) else 0.) for i in range(5)]
    return {'table': table, 'fallback': fallback}


def choose(policy, key):
    return ACTIONS[int(np.argmax(policy['table'].get(key, policy['fallback'])))]


def calibrate(exp, scenes):
    records, counts = [], {k: 0 for k in (*ACTIONS, 'features')}
    for scene_id, episode in enumerate(scenes):
        for coarse in (False, True):
            for blocked in (False, True):
                for ambiguous in (False, True):
                    for direction in (0, 1):
                        truth = int(exp.grouping[episode[0]]) ^ direction
                        rewards = []
                        for action in ACTIONS:
                            key, answer = exp.attempt(episode, coarse, blocked, ambiguous, direction, action, counts)
                            rewards.append(0 if answer == -1 else (1 if answer == truth else -1))
                        records.append({'scene': scene_id, 'key': key, 'rewards': rewards})
    return records, counts


def evaluate(exp, scenes, policy, price, strategy):
    counts = {k: 0 for k in (*ACTIONS, 'features')}
    reward = 0.; correct = 0; total = 0
    for episode in scenes:
        for coarse in (False, True):
            for blocked in (False, True):
                for ambiguous in (False, True):
                    for direction in (0, 1):
                        truth = int(exp.grouping[episode[0]]) ^ direction
                        action = (lambda key: choose(policy, key)) if strategy == 'learned' else strategy
                        before = counts.copy()
                        _, answer = exp.attempt(episode, coarse, blocked, ambiguous, direction, action, counts)
                        selected = next(k for k in ACTIONS if counts[k] > before[k])
                        correct += answer == truth
                        reward += (0 if answer == -1 else 1 if answer == truth else -1) - (price if selected in ('window', 'sensor', 'clarify') else 0)
                        total += 1
    return {'n': total, 'correct': int(correct), 'utility': round(reward, 4), 'calls': counts}


def run(rows, pairs, labels):
    groups = episodes(rows, pairs)
    exp = Experiment(groups['train'], labels)
    records, calibration_calls = calibrate(exp, groups['cal'])
    # A real contradiction: direct is wrong, while another observation is right.
    conflict = next((r['scene'] for r in records if r['rewards'][0] == -1 and max(r['rewards'][1:3]) == 1), None)
    if conflict is None:
        raise ValueError('no contradictory calibration scene')
    reduced = [r for r in records if r['scene'] != conflict]
    results = {}
    for price in PRICES:
        policy = fit_policy(records, price)
        rebuilt = fit_policy(reduced, price)
        restarted = fit_policy(json.loads(json.dumps(reduced)), price)
        keys = sorted(set(r['key'] for r in records))
        results[str(price)] = {'strategies': {s: evaluate(exp, groups['test'], policy, price, s) for s in ('learned', *ACTIONS)},
            'revocation': {'removed_variants': len(records)-len(reduced), 'restart_equal': rebuilt == restarted,
                'changed_contexts': sum(choose(policy, k) != choose(rebuilt, k) for k in keys),
                'test': evaluate(exp, groups['test'], rebuilt, price, 'learned'),
                'restart_test_equal': evaluate(exp, groups['test'], rebuilt, price, 'learned') == evaluate(exp, groups['test'], restarted, price, 'learned')}}
    return {'actors': {k: sorted({e[1] for e in v}) for k, v in groups.items()},
            'scenes': {k: len(v) for k, v in groups.items()}, 'labels': len(labels),
            'calibration_calls': calibration_calls, 'contradictory_scene': conflict, 'prices': results}
