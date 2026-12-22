"""PT11AJ: reversible path candidates, targeted questions and independent checks."""
import copy


def _target(pool, baseline, candidate, n):
    import numpy as np
    # The incumbent prediction is only a hypothesis for ordering questions.
    imagined = (pool[:, baseline] >= .5).astype(float)
    separation = (pool[:, candidate] - imagined)**2 - (pool[:, baseline] - imagined)**2
    return np.argsort(-separation, kind='stable')[:n].tolist()


def _net(a, b, y):
    import numpy as np
    a, b, y = np.asarray(a) >= .5, np.asarray(b) >= .5, np.asarray(y, dtype=bool)
    return int(((b == y) & (a != y)).sum()) - int(((a == y) & (b != y)).sum())


def _updated(memory, key, prompt, outputs, answers, n, observe, estimate, pick):
    rows = {key: copy.deepcopy(memory[key])}
    rows[key]['mass'] = rows[key]['mass'][:n]
    rows[key]['error'] = rows[key]['error'][:n]
    observe(rows, prompt, outputs[:, :n], answers)
    loss = estimate(rows[key], n)
    return pick(loss), loss


def _route(confirmed, fixed, candidate, fixed_fallback, loss, pick):
    if not confirmed:
        return fixed_fallback
    return (fixed, candidate)[pick(loss[[fixed, candidate]])]


def expand(x, y, seed):
    """Fit a disposable nonlinear expert to only the 48 purchased replies."""
    import numpy as np
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(x.shape[1], 96))/np.sqrt(x.shape[1])
    offset = rng.normal(0, .5, 96)
    def features(v):
        return np.column_stack((np.tanh(v@w+offset), np.ones(len(v))))
    z = features(x)
    readout = z.T@np.linalg.solve(z@z.T+np.eye(len(z)), np.asarray(y)-.5)
    return lambda v: np.clip(.5+features(v)@readout, 0., 1.)


def run(t, first, prior, book):
    import numpy as np
    from teach11af import TARGETS, text, draw, paid, extend, tokens, require
    from vibeweights.recall11af import observe, estimate, pick

    tasks = [('stable', k, first) for k in TARGETS] + [('revised', k, prior) for k in range(36, 40)]
    require(len({k for _, k, _ in tasks}) == len(tasks), 'overlapping task groups')
    arms = ('old', 'latest', 'fixed', 'open', 'uniform', 'targeted', 'holdback')
    comparisons = ('uniform_fixed', 'uniform_open', 'targeted_fixed', 'targeted_open', 'holdback_fixed', 'holdback_open')
    def group():
        return {'tasks': 0, 'applications': 0, 'paid_per_arm': 0,
                'hits': {a: 0 for a in arms},
                'decisions': {a: {'proposals': 0, 'confirmed': 0, 'returns': 0} for a in ('uniform', 'targeted', 'holdback')},
                'paired': {a: {'gains': 0, 'losses': 0} for a in comparisons},
                'expansion': {'tried':0,'accepted':0,'alone':0,'guarded':0,'restored':0},
                'selection_bias': {a: {'cases': 0, 'net': 0} for a in ('targeted', 'independent', 'fresh')}}
    totals = {g: group() for g in ('stable', 'revised')}
    for pos in np.random.default_rng(110120).permutation(len(tasks)):
        g, k, previous = tasks[int(pos)]
        prompt = text(t, k)
        key = tokens(prompt)[2]
        x, old, y = draw(t, k, 272, f'aj/select/{k}')
        p = extend(x, old, book['state']['paths'])
        width = old.shape[1] + len(previous['state']['paths'])
        require(np.array_equal(p[:, :width], extend(x, old, previous['state']['paths'])), 'route prefix changed')
        initial = copy.deepcopy(previous['full'][key])
        incumbent = pick(estimate(initial, width))
        reply, ids = paid(y)
        sample = list(range(48))
        answer = np.asarray(reply(sample))
        require(len(ids) == 48, 'wrong selection price')
        memory = {key: initial}
        observe(memory, prompt, p[sample], answer)
        losses = estimate(memory[key], p.shape[1])
        candidate, fixed_first = pick(losses), pick(losses[:width])
        x2, old2, y2 = draw(t, k, 272, f'aj/control/{k}')
        q = extend(x2, old2, book['state']['paths'])
        xh, oldh, yh = draw(t, k, 272, f'aj/holdback/{k}')
        h = extend(xh, oldh, book['state']['paths'])
        ordinary = list(range(96))
        targeted = _target(q, fixed_first, candidate, 96)
        half = targeted[:48]
        hold = list(range(48))
        answers = {}
        for arm, indices in (('fixed', ordinary), ('open', ordinary), ('uniform', ordinary), ('targeted', targeted), ('holdback_target', half)):
            reply, ids = paid(y2)
            answers[arm] = np.asarray(reply(indices))
            require(len(ids) == len(indices), 'wrong control price')
        reply, ids = paid(yh)
        answers['holdback'] = np.asarray(reply(hold))
        require(len(ids) == 48, 'wrong holdback price')
        expert = expand(x[sample], answer, 110120+k)
        # Reuse the uniform arm's paid control answers as a paired diagnostic.
        accepted = _net(q[ordinary, fixed_first], expert(x2[ordinary]), answers['uniform']) >= 8
        routes = {'old': incumbent, 'latest': book['newest'].get(key, incumbent)}
        require(0 <= routes['latest'] < p.shape[1], 'bad latest route')
        routes['fixed'], _ = _updated(memory, key, prompt, q[ordinary], answers['fixed'], width, observe, estimate, pick)
        routes['open'], _ = _updated(memory, key, prompt, q[ordinary], answers['open'], p.shape[1], observe, estimate, pick)
        row = totals[g]
        for arm, data, indices, threshold in (('uniform', q, ordinary, 8), ('targeted', q, targeted, 8), ('holdback', h, hold, 4)):
            observed = answers[arm]
            proposal = candidate != fixed_first
            confirmed = proposal and _net(data[indices, fixed_first], data[indices, candidate], observed) >= threshold
            fallback, _ = _updated(memory, key, prompt, data[indices], observed, width, observe, estimate, pick)
            if confirmed:
                _, loss = _updated(memory, key, prompt, data[indices], observed, p.shape[1], observe, estimate, pick)
                routes[arm] = _route(True, fixed_first, candidate, fallback, loss, pick)
            else:
                routes[arm] = fallback
            row['decisions'][arm]['proposals'] += int(proposal)
            row['decisions'][arm]['confirmed'] += int(confirmed)
            row['decisions'][arm]['returns'] += int(proposal and not confirmed)
        x3, old3, y3 = draw(t, k, 128, f'aj/unseen/{k}')
        test = extend(x3, old3, book['state']['paths'])
        truth = np.asarray(y3, dtype=bool)
        require(len(truth) == 128, 'wrong test size')
        correct = {a: (test[:, i] >= .5) == truth for a, i in routes.items()}
        expansion = row['expansion']
        expanded = np.column_stack((test, expert(x3)))
        route = test.shape[1] if accepted else routes['fixed']
        expansion['tried'] += 1
        expansion['accepted'] += int(accepted)
        expansion['alone'] += int(((expanded[:, -1] >= .5) == truth).sum())
        expansion['guarded'] += int(((expanded[:, route] >= .5) == truth).sum())
        restored = expanded[:, :-1]
        require(np.array_equal(restored, test) and
                np.array_equal(restored[:, routes['fixed']], test[:, routes['fixed']]), 'failed reversion')
        expansion['restored'] += 1
        row['tasks'] += 1
        row['applications'] += 128
        row['paid_per_arm'] += 144
        for arm in arms:
            row['hits'][arm] += int(correct[arm].sum())
        for name, pair in row['paired'].items():
            a, b = (correct[v] for v in name.split('_'))
            pair['gains'] += int((a & ~b).sum())
            pair['losses'] += int((~a & b).sum())
        if candidate != fixed_first:
            for label, data, indices, observed in (('targeted', q, half, answers['holdback_target']), ('independent', h, hold, answers['holdback']), ('fresh', test, list(range(128)), truth)):
                stat = row['selection_bias'][label]
                stat['cases'] += len(indices)
                stat['net'] += _net(data[indices, fixed_first], data[indices, candidate], observed)
    return {'groups': totals}
