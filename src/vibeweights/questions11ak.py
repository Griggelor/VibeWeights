"""PT11AK selective questions with online coverage and source withdrawal."""
import json
import numpy as np
from . import questions11aj as aj
from .questions11ai import episodes, variant

ARMS = ('direct', 'window', 'sensor', 'take')
COVERAGES = (50, 75, 100)


def selected(index, coverage):
    if coverage not in COVERAGES or index < 0:
        raise ValueError('invalid coverage or index')
    order = np.random.default_rng(116011 + index // 4).permutation(4)
    return bool(index % 4 in order[:{50: 2, 75: 3, 100: 4}[coverage]])


def fit(records):
    if not records:
        raise ValueError('no uncertain calibration cases')
    def values(rs):
        return [float(np.mean([r['rewards'][i] for r in rs])) - aj.COST[a]
                for i, a in enumerate(ARMS)]
    return {'fallback': values(records), 'table': {str(k): values([r for r in records if r['context'] == k])
            for k in sorted({r['context'] for r in records})}}


def choose(policy, context):
    return ARMS[int(np.argmax(policy['table'].get(str(context), policy['fallback'])))]


def rebuild(raw):
    if not raw:
        raise ValueError('no calibration records')
    threshold = float(np.median([r['margin'] for r in raw]))
    cases = [r for r in aj.configure(raw, threshold) if r['margin'] <= threshold]
    return threshold, cases, fit(cases)


def margin(scores):
    # Softmax is only a consistent score transformation, not calibrated probability.
    x = np.asarray(scores, dtype=float)
    p = np.exp(x - np.max(x))
    p /= p.sum()
    v = np.sort(p)
    return float(v[-1] - v[-2])


def initial(exp, scene, coarse, blocked):
    vec = aj.feature(variant(scene[2][:20], coarse, blocked))[0]
    return vec, exp.head.scores(vec[None, :])[0]


def answer(exp, scene, coarse, blocked, vec, scores, arm):
    if arm == 'direct':
        return int(np.argmax(scores)), margin(scores), 0, 0
    if arm == 'window':
        extra = exp.head.scores(aj.feature(variant(scene[2][4:24], coarse, blocked))[0][None, :])[0]
        calls, lookups = 1, 0
    elif arm == 'sensor':
        extra = exp.head.scores(aj.feature(scene[3][:20])[0][None, :])[0]
        calls, lookups = 1, 0
    elif arm == 'take':
        query = exp.head._normalize(vec[None, :])[0]
        idx = int(np.argmin(((exp.bank - query) ** 2).sum(axis=1)))
        extra = exp.bank_scores[idx]
        calls, lookups = 0, 1
    else:
        raise ValueError('unknown arm')
    combined = (scores + extra) / 2
    return int(np.argmax(combined)), margin(combined), calls, lookups


def blank():
    return {'answered': 0, 'correct': 0, 'wrong': 0, 'cost': 0., 'utility': 0.,
            'choices': {a: 0 for a in ARMS}, 'extra_features': 0, 'bank_lookups': 0,
            'answer_changes': 0, 'improved': 0, 'harmed': 0,
            'margin_increased': 0, 'margin_up_improved': 0, 'margin_up_harmed': 0}


def update(out, arm, result, baseline, base_margin, truth):
    pred, confidence, calls, lookups = result
    improved = baseline != truth and pred == truth
    harmed = baseline == truth and pred != truth
    increased = confidence > base_margin + 1e-12
    out['answered'] += 1
    out['correct'] += int(pred == truth)
    out['wrong'] += int(pred != truth)
    out['cost'] += aj.COST[arm]
    out['utility'] += (1 if pred == truth else -1) - aj.COST[arm]
    out['choices'][arm] += 1
    out['extra_features'] += calls
    out['bank_lookups'] += lookups
    out['answer_changes'] += int(pred != baseline)
    out['improved'] += int(improved)
    out['harmed'] += int(harmed)
    out['margin_increased'] += int(increased)
    out['margin_up_improved'] += int(increased and improved)
    out['margin_up_harmed'] += int(increased and harmed)


def evaluate(exp, scenes, threshold, policy, membership_threshold=None):
    """Stream test cases. The policy never accesses adjacent test observations."""
    membership_threshold = threshold if membership_threshold is None else membership_threshold
    results = {str(c): {a: blank() for a in ('learned', *ARMS)} for c in COVERAGES}
    examined = uncertain = first_calls = 0
    for scene in scenes:
        for coarse in (False, True):
            for blocked in (False, True):
                examined += 1
                vec, scores = initial(exp, scene, coarse, blocked)
                first_calls += 1
                plan = aj.prediction(scores)
                if plan['threshold'] > membership_threshold:
                    continue
                index = uncertain
                uncertain += 1
                context = int(coarse) * 2 + int(plan['threshold'] >= threshold / 2)
                action = choose(policy, context)
                base_margin = margin(scores)
                # Separate real lazy invocation per coverage. Only the chosen extra is read.
                for coverage in COVERAGES:
                    if not selected(index, coverage):
                        continue
                    target = results[str(coverage)]
                    for strategy in ('learned', *ARMS):
                        arm = action if strategy == 'learned' else strategy
                        value = answer(exp, scene, coarse, blocked, vec, scores, arm)
                        update(target[strategy], arm, value, plan['first'], base_margin, scene[0])
    if not uncertain:
        raise ValueError('no uncertain test cases')
    for coverage in COVERAGES:
        group = results[str(coverage)]
        for row in group.values():
            row['abstained'] = uncertain - row['answered']
            row['coverage'] = round(row['answered'] / uncertain, 6)
            row['cost'] = round(row['cost'], 4)
            row['utility'] = round(row['utility'], 4)
        best = max(group[a]['utility'] for a in ARMS)
        group['learned_minus_best_fixed_per_case'] = round((group['learned']['utility'] - best) / uncertain, 6)
    return {'examined': examined, 'uncertain': uncertain, 'initial_features': first_calls, 'coverages': results}


def run(rows, pairs, labels):
    if len(labels) != 11:
        raise ValueError('expected eleven classes')
    groups = episodes(rows, pairs)
    exp = aj.Experiment(groups['train'], len(labels))
    raw = aj.make_records(exp, groups['cal'])
    threshold, cal, policy = rebuild(raw)
    conflicts = sorted({r['scene'] for r in cal if r['rewards'][0] == -1 and 1 in r['rewards'][1:4]})
    if len(conflicts) < 2:
        raise ValueError('need two contradictory calibration scenes')
    removed = [f'scene:{i}' for i in conflicts[:2]]
    remaining = aj.withdraw(raw, removed)
    new_threshold, new_cal, new_policy = rebuild(remaining)
    loaded_threshold, loaded_cal, loaded_policy = rebuild(json.loads(json.dumps(remaining)))
    before = evaluate(exp, groups['test'], threshold, policy)
    after = evaluate(exp, groups['test'], new_threshold, new_policy, threshold)
    return {'actors': {k: sorted({e[1] for e in v}) for k, v in groups.items()},
            'scenes': {k: len(v) for k, v in groups.items()}, 'classes': len(labels),
            'threshold': threshold, 'calibration_cases': len(cal), 'calibration_features': len(raw) * 3,
            'costs': {a: aj.COST[a] for a in ARMS}, 'before': before,
            'withdrawal': {'sources': removed, 'removed_variants': len(raw) - len(remaining),
                'threshold': new_threshold, 'calibration_cases': len(new_cal),
                'changed_contexts': sum(choose(policy, k) != choose(new_policy, k) for k in range(4)),
                'reload_equal': (new_threshold, new_cal, new_policy) == (loaded_threshold, loaded_cal, loaded_policy),
                'after': after}}


def competing_views(rows, pairs):
    """Match disjoint windows of the same episode. Labels and person IDs are hidden."""
    from .action11ah import feature

    def vector(f):
        v = feature(f)[0]
        return v / max(np.linalg.norm(v), 1e-8)

    def match(group):
        if len(group) < 5:
            raise ValueError('insufficient competition')
        bank = np.stack([vector(a[15:29]) for _, _, a, _ in group])
        queries = np.stack([vector(a[:14]) for _, _, a, _ in group])
        scores = queries @ bank.T
        top = np.argsort(-scores, axis=1)[:, :4]
        gaps = np.take_along_axis(scores, top, axis=1)
        return scores, top, gaps[:, 0] - gaps[:, 1]

    groups = episodes(rows, pairs)
    limit = np.median(match(groups['cal'])[2])
    scenes = groups['test']
    scores, top, gaps = match(scenes)
    extra = {}
    def gallery(i):
        if i not in extra:
            extra[i] = vector(scenes[i][3][15:29])
        return extra[i]

    chosen = top[:, 0].copy()
    shuffle = chosen.copy()
    asked = np.flatnonzero(gaps <= limit)
    for i in asked:
        ids = top[i]
        q = vector(scenes[i][3][:14])
        other = np.stack([gallery(j) for j in ids]) @ q
        chosen[i] = ids[np.argmax(scores[i, ids] + other)]
        shuffle[i] = ids[np.argmax(scores[i, ids] + np.roll(other, 1))]
    actual = np.arange(len(scenes))
    first = top[:, 0] == actual
    later = chosen == actual
    return dict(cases=len(scenes), asked=len(asked), gallery_reads=len(extra), limit=float(limit),
                candidates=int(np.any(top == actual[:, None], axis=1).sum()),
                first=int(first.sum()), second=int(later.sum()), rotated=int((shuffle == actual).sum()),
                gains=int((later & ~first).sum()), losses=int((first & ~later).sum()))
