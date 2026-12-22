"""PT11AH: sealed, paired rediscovery experiment; no persistent writes."""
import copy
import numpy as np


def _sample(pool, incumbent, candidate, active):
    """48 distinct questions; active ranks disagreement, ties by row position."""
    if not active:
        return list(range(64, 80)) + list(range(240, 272))
    delta = np.abs(pool[:, incumbent] - pool[:, candidate])
    return np.argsort(-delta, kind='stable')[:48].tolist()


def _decision(a, b, y, margin=4):
    """Return to incumbent unless independently confirmed by four paired wins."""
    a, b = np.asarray(a) >= .5, np.asarray(b) >= .5
    y = np.asarray(y, dtype=bool)
    return int(np.sum((b == y) & (a != y))) - int(np.sum((a == y) & (b != y))) >= margin


def run(t, first, prior, book):
    # Imports deferred so the decision rule can be tested without course data.
    from teach11af import TARGETS, text, draw, paid, extend, tokens, require
    from vibeweights.recall11af import observe, estimate, pick

    tasks = [('stable', k, first) for k in TARGETS] + [
        ('revised', k, prior) for k in range(36, 40)]
    require(len({k for _, k, _ in tasks}) == len(tasks), 'overlapping task groups')
    order = np.random.default_rng(110118).permutation(len(tasks))
    totals = {g: {'tasks': 0, 'paid_per_arm': 0, 'applications': 0,
                  'hits': {a: 0 for a in ('old', 'latest', 'fixed', 'open', 'guard', 'active', 'protected')},
                  'guard_proposals': 0, 'guard_switches': 0, 'guard_returns': 0,
                  'active_proposals': 0, 'active_switches': 0, 'active_returns': 0,
                  'protected_proposals': 0, 'protected_switches': 0, 'protected_returns': 0,
                  'paired': {a: {'gains': 0, 'losses': 0} for a in ('guard_fixed', 'active_fixed', 'protected_fixed', 'guard_open', 'active_open', 'protected_open')}}
              for g in ('stable', 'revised')}
    for pos in order:
        group, k, previous = tasks[int(pos)]
        prompt = text(t, k)
        key = tokens(prompt)[2]
        # Same route prefix used in PT11AG; no group label enters a choice.
        x, old, y = draw(t, k, 272, f'ah/select/{k}', True)
        p = extend(x, old, book['state']['paths'])
        width = old.shape[1] + len(previous['state']['paths'])
        require(np.array_equal(p[:, :width], extend(x, old, previous['state']['paths'])), 'route prefix changed')
        initial = copy.deepcopy(previous['full'][key])
        incumbent = pick(estimate(initial, width))
        selection = _sample(p, incumbent, incumbent, False)
        reply, ids = paid(y)
        answer = np.asarray(reply(selection))
        require(len(ids) == 48, 'wrong selection price')
        memory = {key: copy.deepcopy(initial)}
        observe(memory, prompt, p[selection], answer)
        candidate = pick(estimate(memory[key], p.shape[1]))
        fixed_first = pick(estimate(memory[key], p.shape[1])[:width])

        x2, old2, y2 = draw(t, k, 272, f'ah/control/{k}', True)
        q = extend(x2, old2, book['state']['paths'])
        ordinary = _sample(q, incumbent, candidate, False)
        active = _sample(q, incumbent, candidate, True)
        # Each arm pays separately even where its selected questions overlap.
        answers = {}
        for arm, sample in [('fixed', ordinary), ('open', ordinary), ('guard', ordinary), ('active', active), ('protected', ordinary)]:
            reply2, ids2 = paid(y2)
            answers[arm] = np.asarray(reply2(sample))
            require(len(ids2) == 48, 'wrong control price')
        routes = {'old': incumbent, 'latest': book['newest'].get(key, incumbent)}
        require(0 <= routes['latest'] < p.shape[1], 'bad latest route')
        for arm, n in [('fixed', width), ('open', p.shape[1])]:
            rows = {key: copy.deepcopy(memory[key])}
            # Truncate the remembered record for the fixed route set.
            if arm == 'fixed':
                rows[key]['mass'] = rows[key]['mass'][:width]
                rows[key]['error'] = rows[key]['error'][:width]
            observe(rows, prompt, q[ordinary, :n], answers[arm])
            routes[arm] = pick(estimate(rows[key], n))
        row = totals[group]
        for arm, sample in [('guard', ordinary), ('active', active), ('protected', ordinary)]:
            baseline = fixed_first if arm == 'protected' else incumbent
            proposal = candidate != baseline
            confirmed = proposal and _decision(q[sample, baseline], q[sample, candidate], answers[arm])
            routes[arm] = candidate if confirmed else baseline
            row[arm+'_proposals'] += int(proposal)
            row[arm+'_switches'] += int(confirmed)
            row[arm+'_returns'] += int(proposal and not confirmed)
        x3, old3, y3 = draw(t, k, 128, f'ah/unseen/{k}')
        test = extend(x3, old3, book['state']['paths'])
        truth = np.asarray(y3, dtype=bool)
        require(len(truth) == 128, 'wrong test size')
        correct = {a: (test[:, i] >= .5) == truth for a, i in routes.items()}
        row['tasks'] += 1
        row['paid_per_arm'] += 96
        row['applications'] += 128
        for arm, valid in correct.items():
            row['hits'][arm] += int(valid.sum())
        for name, pair in [('guard_fixed', ('guard', 'fixed')), ('active_fixed', ('active', 'fixed')),
                           ('protected_fixed', ('protected', 'fixed')), ('guard_open', ('guard', 'open')),
                           ('active_open', ('active', 'open')), ('protected_open', ('protected', 'open'))]:
            a, b = (correct[v] for v in pair)
            row['paired'][name]['gains'] += int((a & ~b).sum())
            row['paired'][name]['losses'] += int((~a & b).sum())
    return {'groups': totals}
