"""PT11AL shared neural route distillation, tested only in reversible copies."""
import copy
import json

import numpy as np


def _encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _fit(x, old, target, seed):
    """Train one shared nonlinear representation and two route-conditioned outputs."""
    v = np.column_stack((x, old)).astype(float)
    mean, scale = v.mean(axis=0), v.std(axis=0)
    scale = np.maximum(scale, 1e-6)
    v = np.clip((v - mean) / scale, -8, 8)
    y = np.asarray(target, dtype=float)
    rng = np.random.default_rng(seed)
    w = rng.normal(0, 1 / np.sqrt(v.shape[1]), (v.shape[1], 48))
    b = np.zeros(48)
    out = rng.normal(0, .1, (48, 2))
    bias = np.zeros(2)
    params = [w, b, out, bias]
    m = [np.zeros_like(p) for p in params]
    q = [np.zeros_like(p) for p in params]
    for step in range(1, 301):
        h = np.tanh(v @ w + b)
        z = np.clip(h @ out + bias, -30, 30)
        pred = 1 / (1 + np.exp(-z))
        dz = 2 * (pred - y) * pred * (1 - pred) / len(v)
        dh = (dz @ out.T) * (1 - h*h)
        grads = [v.T @ dh, dh.sum(axis=0), h.T @ dz, dz.sum(axis=0)]
        for p, g, a, s in zip(params, grads, m, q):
            a *= .9
            a += .1*g
            s *= .999
            s += .001*g*g
            p -= .01*(a/(1-.9**step))/(np.sqrt(s/(1-.999**step))+1e-8)
    return dict(mean=mean.tolist(), scale=scale.tolist(), w=w.tolist(), b=b.tolist(),
                out=out.tolist(), bias=bias.tolist())


def _predict(model, x, old):
    v = np.column_stack((x, old)).astype(float)
    v = np.clip((v - model['mean']) / model['scale'], -8, 8)
    h = np.tanh(v @ np.asarray(model['w']) + model['b'])
    z = np.clip(h @ np.asarray(model['out']) + model['bias'], -30, 30)
    return 1 / (1 + np.exp(-z))


def _mismatch(pred, teacher):
    return np.count_nonzero((pred >= .5) != (teacher >= .5), axis=0).astype(int).tolist()


def _evaluate(model, batches, rare_min=8):
    """Apply the fixed gate without tuning on any evaluation batch."""
    result = {}
    for name in ('challenge', 'representative', 'rare'):
        x, old, teacher = batches[name]
        result[name] = {'cases': len(x), 'mismatch': _mismatch(_predict(model, x, old), teacher)}
    enough = result['rare']['cases'] >= rare_min
    errors = sum(sum(result[n]['mismatch']) for n in result)
    result['decision'] = 'reject' if errors else ('pass' if enough else 'insufficient_rare')
    return result


def run(t, first, prior, book):
    from teach11af import TARGETS, text, draw, extend, tokens, require
    from vibeweights.recall11af import estimate, pick

    snapshots = [_encode(b) for b in (first, prior, book)]
    tasks = [('stable', k, first) for k in TARGETS] + [('revised', k, prior) for k in range(36, 40)]
    require(len({k for _, k, _ in tasks}) == len(tasks), 'overlapping task groups')

    def blank():
        return {'tasks': 0, 'eligible': 0, 'missing_newest': 0, 'no_distinct_route': 0,
                'pass': 0, 'reject': 0, 'insufficient_rare': 0, 'restored': 0,
                'sets': {name: {'cases': 0, 'mismatch': [0, 0]} for name in
                         ('challenge', 'representative', 'rare')},
                'cost': {'train_rows': 0, 'challenge_pool_rows': 0,
                         'representative_rows': 0, 'rare_pool_rows': 0, 'audit_rows': 0}}

    groups = {g: blank() for g in ('stable', 'revised')}
    for group, k, previous in tasks:
        stat = groups[group]
        stat['tasks'] += 1
        key = tokens(text(t, k))[2]
        if key not in book['newest']:
            stat['missing_newest'] += 1
            continue
        x, old, _ = draw(t, k, 512, f'al/train/{k}')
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
        model = _fit(x, old, full[:, routes], int(getattr(t, 'seed', 0)) * 1000 + k)
        # The trial holds a shared model alongside the untouched routes. It is never promoted.
        trial = copy.deepcopy(book)
        trial['_pt11al_trial'] = {'routes': routes, 'model': model}

        def batch(name, count):
            xx, oo, _ = draw(t, k, count, f'al/{name}/{k}')
            return xx, oo, extend(xx, oo, book['state']['paths'])[:, routes]

        cx, co, ct = batch('challenge_pool', 512)
        cp = _predict(model, cx, co)
        # Targeted questions rank teacher student discrepancy, without using confirmation data.
        score = np.max(np.abs(cp - ct), axis=1)
        chosen = np.argsort(-score, kind='stable')[:64]
        rx, ro, rt = batch('representative', 128)
        qx, qo, qt = batch('rare_pool', 1024)
        rare = np.flatnonzero((qt[:, 0] >= .5) != (qt[:, 1] >= .5))[:64]
        sets = {'challenge': (cx[chosen], co[chosen], ct[chosen]),
                'representative': (rx, ro, rt), 'rare': (qx[rare], qo[rare], qt[rare])}
        result = _evaluate(trial['_pt11al_trial']['model'], sets)
        stat[result['decision']] += 1
        for name in stat['sets']:
            stat['sets'][name]['cases'] += result[name]['cases']
            for i in range(2):
                stat['sets'][name]['mismatch'][i] += result[name]['mismatch'][i]
        for name, count in (('train_rows', 512), ('challenge_pool_rows', 512),
                            ('representative_rows', 128), ('rare_pool_rows', 1024), ('audit_rows', 128)):
            stat['cost'][name] += count
        ax, ao, _ = draw(t, k, 128, f'al/audit/{k}')
        before = extend(ax, ao, book['state']['paths'])
        del trial['_pt11al_trial']
        require(_encode(trial) == snapshots[2] and np.array_equal(extend(ax, ao, trial['state']['paths']), before),
                'copy restoration failed')
        require([_encode(b) for b in (first, prior, book)] == snapshots, 'source book changed')
        stat['restored'] += 1
    require([_encode(b) for b in (first, prior, book)] == snapshots, 'source book changed')
    return {'criterion': 'zero_mismatch_both_routes_all_sets_and_at_least_8_rare', 'groups': groups}
