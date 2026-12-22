"""PT11AI: independent confirmation followed by restricted re-estimation."""
import copy
import numpy as np


def _sample(pool, baseline, candidate, dreamed=False):
    if not dreamed:
        return list(range(64, 80)) + list(range(240, 272))
    # The incumbent's own hard prediction is a hypothesis, never an observation.
    imagined = (pool[:, baseline] >= .5).astype(float)
    separation = (pool[:, candidate] - imagined)**2 - (pool[:, baseline] - imagined)**2
    return np.argsort(-separation, kind='stable')[:48].tolist()


def _decision(a, b, y):
    a, b, y = np.asarray(a) >= .5, np.asarray(b) >= .5, np.asarray(y, dtype=bool)
    return int(((b == y) & (a != y)).sum()) - int(((a == y) & (b != y)).sum()) >= 4


def _updated(memory, key, prompt, outputs, answers, n, observe, estimate, pick):
    rows = {key: copy.deepcopy(memory[key])}
    rows[key]['mass'] = rows[key]['mass'][:n]
    rows[key]['error'] = rows[key]['error'][:n]
    observe(rows, prompt, outputs[:, :n], answers)
    return pick(estimate(rows[key], n)), estimate(rows[key], n)


def _route(confirmed, fixed96, fixed_first, candidate, loss, pick):
    if not confirmed:
        return fixed96
    return [fixed_first, candidate][pick(loss[[fixed_first, candidate]])]


def run(t, first, prior, book):
    from teach11af import TARGETS, text, draw, paid, extend, tokens, require
    from vibeweights.recall11af import observe, estimate, pick

    tasks = [('stable', k, first) for k in TARGETS] + [('revised', k, prior) for k in range(36, 40)]
    require(len({k for _, k, _ in tasks}) == len(tasks), 'overlapping task groups')
    arms = ('old', 'latest', 'fixed', 'open', 'protected', 'renewed', 'dream')
    totals = {g: {'tasks': 0, 'applications': 0, 'paid_per_arm': 0,
                  'hits': {a: 0 for a in arms},
                  'decisions': {a: {'proposals': 0, 'confirmed': 0, 'returns': 0} for a in ('protected', 'renewed', 'dream')},
                  'paired': {a: {'gains': 0, 'losses': 0} for a in ('renewed_fixed', 'renewed_open', 'dream_fixed', 'dream_open')}}
              for g in ('stable', 'revised')}
    for pos in np.random.default_rng(110119).permutation(len(tasks)):
        group, k, previous = tasks[int(pos)]
        prompt = text(t, k)
        key = tokens(prompt)[2]
        x, old, y = draw(t, k, 272, f'ai/select/{k}', True)
        p = extend(x, old, book['state']['paths'])
        width = old.shape[1] + len(previous['state']['paths'])
        require(np.array_equal(p[:, :width], extend(x, old, previous['state']['paths'])), 'route prefix changed')
        initial = copy.deepcopy(previous['full'][key])
        incumbent = pick(estimate(initial, width))
        sample = _sample(p, incumbent, incumbent)
        reply, ids = paid(y)
        answer = np.asarray(reply(sample))
        require(len(ids) == 48, 'wrong selection price')
        memory = {key: initial}
        observe(memory, prompt, p[sample], answer)
        candidate = pick(estimate(memory[key], p.shape[1]))
        fixed_first = pick(estimate(memory[key], p.shape[1])[:width])
        x2, old2, y2 = draw(t, k, 272, f'ai/control/{k}', True)
        q = extend(x2, old2, book['state']['paths'])
        ordinary = _sample(q, fixed_first, candidate)
        dream = _sample(q, fixed_first, candidate, True)
        answers = {}
        for arm in ('fixed', 'open', 'protected', 'renewed', 'dream'):
            reply, ids = paid(y2)
            answers[arm] = np.asarray(reply(dream if arm == 'dream' else ordinary))
            require(len(ids) == 48, 'wrong control price')
        routes = {'old': incumbent, 'latest': book['newest'].get(key, incumbent)}
        require(0 <= routes['latest'] < p.shape[1], 'bad latest route')
        routes['fixed'], _ = _updated(memory, key, prompt, q[ordinary], answers['fixed'], width, observe, estimate, pick)
        routes['open'], _ = _updated(memory, key, prompt, q[ordinary], answers['open'], p.shape[1], observe, estimate, pick)
        row = totals[group]
        for arm in ('protected', 'renewed', 'dream'):
            selected = dream if arm == 'dream' else ordinary
            proposal = candidate != fixed_first
            confirmed = proposal and _decision(q[selected, fixed_first], q[selected, candidate], answers[arm])
            fixed96, _ = _updated(memory, key, prompt, q[selected], answers[arm], width, observe, estimate, pick)
            if arm == 'protected':
                route = candidate if confirmed else fixed_first
            elif confirmed:
                _, loss = _updated(memory, key, prompt, q[selected], answers[arm], p.shape[1], observe, estimate, pick)
                # Only the two independently compared routes are eligible.
                route = _route(True, fixed96, fixed_first, candidate, loss, pick)
            else:
                route = _route(False, fixed96, fixed_first, candidate, None, pick)
            routes[arm] = route
            row['decisions'][arm]['proposals'] += int(proposal)
            row['decisions'][arm]['confirmed'] += int(confirmed)
            row['decisions'][arm]['returns'] += int(proposal and not confirmed)
        x3, old3, y3 = draw(t, k, 128, f'ai/unseen/{k}')
        test = extend(x3, old3, book['state']['paths'])
        truth = np.asarray(y3, dtype=bool)
        require(len(truth) == 128, 'wrong test size')
        correct = {a: (test[:, i] >= .5) == truth for a, i in routes.items()}
        row['tasks'] += 1
        row['applications'] += 128
        row['paid_per_arm'] += 96
        for arm in arms:
            row['hits'][arm] += int(correct[arm].sum())
        for name, pair in row['paired'].items():
            a, b = (correct[v] for v in name.split('_'))
            pair['gains'] += int((a & ~b).sum())
            pair['losses'] += int((~a & b).sum())
    return {'groups': totals}
