"""PT11AM reversible specialist consolidation and experienced risk forecast."""
import copy
import json
import numpy as np
import switch11al as al


def _features(v, w, b):
    return np.column_stack((np.ones(len(v)), np.tanh(v @ w + b)))


def _ridge(a, y, penalty=.05):
    return np.linalg.solve(a.T @ a + penalty * np.eye(a.shape[1]), a.T @ y)


def _fit(x, old, target, seed):
    """First learn private nonlinear specialists, then a shared network and residuals."""
    v = np.column_stack((x, old)).astype(float)
    mean, scale = v.mean(0), np.maximum(v.std(0), 1e-6)
    v = np.clip((v - mean) / scale, -8, 8)
    rng = np.random.default_rng(seed)
    def weights(n):
        return rng.normal(0, 1 / np.sqrt(v.shape[1]), (v.shape[1], n)), rng.normal(0, .3, n)
    specialists = []
    for i in range(2):
        w, b = weights(24)
        specialists.append(_features(v, w, b) @ _ridge(_features(v, w, b), target[:, i]))
    sw, sb = weights(32)
    sh = _features(v, sw, sb)
    out = _ridge(sh, np.column_stack(specialists))
    shared = sh @ out
    private = []
    for i in range(2):
        w, b = weights(12)
        h = _features(v, w, b)
        private.append((w, b, _ridge(h, target[:, i] - shared[:, i])))
    return dict(mean=mean, scale=scale, w=sw, b=sb, out=out, private=private)


def _predict(model, x, old):
    v = np.column_stack((x, old)).astype(float)
    v = np.clip((v - model['mean']) / model['scale'], -8, 8)
    p = _features(v, model['w'], model['b']) @ model['out']
    for i, (w, b, out) in enumerate(model['private']):
        p[:, i] += _features(v, w, b) @ out
    return np.clip(p, 0, 1)


def _calibrate(pred, truth):
    """Forecast mismatch rates by route and confidence from observed past errors."""
    bins = np.minimum((np.abs(pred - .5) * 8).astype(int), 3)
    errors = (pred >= .5) != (truth >= .5)
    rates = np.empty((2, 4))
    counts = np.zeros((2, 4), dtype=int)
    for route in range(2):
        for b in range(4):
            selected = bins[:, route] == b
            counts[route, b] = selected.sum()
            rates[route, b] = (errors[selected, route].sum() + 1) / (selected.sum() + 2)
    return rates, counts


def _forecast(pred, rates):
    bins = np.minimum((np.abs(pred - .5) * 8).astype(int), 3)
    return np.column_stack([rates[i, bins[:, i]] for i in range(2)])


def _decision(sets):
    if any(sum(v['mismatch']) for v in sets.values()):
        return 'reject'
    return 'pass' if sets['rare']['cases'] >= 8 else 'insufficient_rare'


def run(t, first, prior, book):
    from teach11af import TARGETS, text, draw, extend, tokens, require
    from vibeweights.recall11af import estimate, pick
    snapshots = [al._encode(b) for b in (first, prior, book)]
    tasks = [('stable', k, first) for k in TARGETS] + [('revised', k, prior) for k in range(36, 40)]
    require(len({k for _, k, _ in tasks}) == len(tasks), 'overlapping task groups')
    def blank():
        return {'tasks': 0, 'eligible': 0, 'missing_newest': 0, 'no_distinct_route': 0,
                'pass': 0, 'reject': 0, 'insufficient_rare': 0, 'restored': 0,
                'sets': {n: {'cases': 0, 'mismatch': [0, 0], 'prior_mismatch': [0, 0],
                             'predicted_errors': [0., 0.], 'prior_predicted_errors': [0., 0.],
                             'brier_sum': 0., 'prior_brier_sum': 0.} for n in ('challenge', 'representative', 'rare')},
                'cost': {'train_rows': 0, 'experience_rows': 0, 'challenge_pool_rows': 0,
                         'representative_rows': 0, 'rare_pool_rows': 0, 'audit_rows': 0}}
    groups = {g: blank() for g in ('stable', 'revised')}
    for group, k, previous in tasks:
        stat = groups[group]
        stat['tasks'] += 1
        key = tokens(text(t, k))[2]
        if key not in book['newest']:
            stat['missing_newest'] += 1
            continue
        x, old, _ = draw(t, k, 512, f'am/train/{k}')
        full = extend(x, old, book['state']['paths'])
        width = old.shape[1] + len(previous['state']['paths'])
        require(np.array_equal(full[:, :width], extend(x, old, previous['state']['paths'])), 'route prefix changed')
        newest = int(book['newest'][key])
        require(0 <= newest < full.shape[1], 'bad newest route')
        losses = np.asarray(estimate(previous['full'][key], width), dtype=float).copy()
        require(len(losses) == width, 'bad prior route estimates')
        if newest < width:
            losses[newest] = np.inf
        if not np.any(np.isfinite(losses)):
            stat['no_distinct_route'] += 1
            continue
        other = int(pick(losses))
        require(other != newest and 0 <= other < width, 'routes must be distinct')
        routes = [other, newest]
        stat['eligible'] += 1
        seed = int(getattr(t, 'seed', 0)) * 1000 + k
        model = _fit(x, old, full[:, routes], seed)
        baseline = al._fit(x, old, full[:, routes], seed)
        trial = copy.deepcopy(book)
        trial['_pt11am_trial'] = {'routes': routes, 'candidate': model, 'prior': baseline}
        def batch(name, count):
            xx, oo, _ = draw(t, k, count, f'am/{name}/{k}')
            return xx, oo, extend(xx, oo, book['state']['paths'])[:, routes]
        ex, eo, et = batch('experience', 512)
        rates, _ = _calibrate(_predict(model, ex, eo), et)
        base_rates, _ = _calibrate(al._predict(baseline, ex, eo), et)
        cx, co, ct = batch('challenge_pool', 512)
        # Disagreement selects questions without inspecting their teacher answers.
        difference = np.max(np.abs(_predict(model, cx, co) - al._predict(baseline, cx, co)), axis=1)
        chosen = np.argsort(-difference, kind='stable')[:64]
        rx, ro, rt = batch('representative', 128)
        qx, qo, qt = batch('rare_pool', 1024)
        rare = np.flatnonzero((qt[:, 0] >= .5) != (qt[:, 1] >= .5))[:64]
        batches = {'challenge': (cx[chosen], co[chosen], ct[chosen]),
                   'representative': (rx, ro, rt), 'rare': (qx[rare], qo[rare], qt[rare])}
        results = {}
        for name, (xx, oo, truth) in batches.items():
            p, bp = _predict(model, xx, oo), al._predict(baseline, xx, oo)
            pred, bpred = _forecast(p, rates), _forecast(bp, base_rates)
            err, berr = (p >= .5) != (truth >= .5), (bp >= .5) != (truth >= .5)
            results[name] = {'cases': len(xx), 'mismatch': err.sum(0).astype(int).tolist()}
            s = stat['sets'][name]
            s['cases'] += len(xx)
            for i in range(2):
                s['mismatch'][i] += int(err[:, i].sum())
                s['prior_mismatch'][i] += int(berr[:, i].sum())
                s['predicted_errors'][i] += float(pred[:, i].sum())
                s['prior_predicted_errors'][i] += float(bpred[:, i].sum())
            s['brier_sum'] += float(np.square(pred - err).sum())
            s['prior_brier_sum'] += float(np.square(bpred - berr).sum())
        stat[_decision(results)] += 1
        for name, count in (('train_rows', 512), ('experience_rows', 512), ('challenge_pool_rows', 512),
                            ('representative_rows', 128), ('rare_pool_rows', 1024), ('audit_rows', 128)):
            stat['cost'][name] += count
        ax, ao, _ = draw(t, k, 128, f'am/audit/{k}')
        before = extend(ax, ao, book['state']['paths'])
        del trial['_pt11am_trial']
        require(al._encode(trial) == snapshots[2] and np.array_equal(extend(ax, ao, trial['state']['paths']), before), 'copy restoration failed')
        require([al._encode(b) for b in (first, prior, book)] == snapshots, 'source book changed')
        stat['restored'] += 1
    require([al._encode(b) for b in (first, prior, book)] == snapshots, 'source book changed')
    return {'criterion': 'zero_mismatch_both_routes_all_sets_and_at_least_8_rare', 'groups': groups}
