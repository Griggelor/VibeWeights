"""PT11AK: hypothetical discovery, independent confirmation and copy-only pruning."""
import copy

from switch11aj import _net, _target, _updated


def _consolidate(book, x, old, discovery, challenge_y, extend, require):
    """Try pruning the final path in a copy, challenge every route, then restore."""
    import numpy as np
    saved = copy.deepcopy(book)
    trial = copy.deepcopy(book)
    paths = trial['state']['paths']
    if not paths:
        return {'tried': 0, 'refuted': 0, 'restored': 1, 'cases': 0, 'differences': 0}
    # The last route has no descendants. Pick its surrogate without challenge labels.
    full = extend(x, old, paths)
    last = full.shape[1] - 1
    if last == 0:
        return {'tried': 0, 'refuted': 0, 'restored': 1, 'cases': 0, 'differences': 0}
    replacement = int(np.argmin(((discovery[:, :last] - discovery[:, last, None])**2).sum(axis=0)))
    paths.pop()
    reduced = extend(x, old, paths)
    retained_changed = int(np.count_nonzero(reduced != full[:, :last]))
    route_changed = int(np.count_nonzero(reduced[:, replacement] != full[:, last]))
    # Count also lost correct answers, even when differences cancel in the aggregate.
    loss = int((((full[:, last] >= .5) == challenge_y) &
                ((reduced[:, replacement] >= .5) != challenge_y)).sum())
    refuted = bool(retained_changed or route_changed or loss)
    trial = copy.deepcopy(saved)
    require(trial == saved and np.array_equal(extend(x, old, trial['state']['paths']), full),
            'consolidation rollback failed')
    require(book == saved, 'live book changed during consolidation')
    return {'tried': 1, 'refuted': int(refuted), 'restored': 1,
            'cases': len(challenge_y), 'differences': retained_changed + route_changed}


def run(t, first, prior, book):
    import numpy as np
    from teach11af import TARGETS, text, draw, paid, extend, tokens, require
    from vibeweights.recall11af import observe, estimate, pick

    tasks = [('stable', k, first) for k in TARGETS] + [('revised', k, prior) for k in range(36, 40)]
    require(len({k for _, k, _ in tasks}) == len(tasks), 'overlapping task groups')
    arms = ('fixed', 'open', 'representative', 'dream')
    pairs = ('dream_representative', 'dream_fixed', 'dream_open', 'representative_fixed', 'representative_open')
    def group():
        return {'tasks': 0, 'applications': 0, 'hits': {a: 0 for a in arms},
                'paired': {p: {'gains': 0, 'losses': 0} for p in pairs},
                'decisions': {a: {'proposals': 0, 'confirmed': 0, 'returned': 0}
                              for a in ('representative', 'dream')},
                'cost': {'initial_per_arm': 0, 'discovery_per_arm': 0,
                         'confirmation_per_arm': 0, 'fresh_labels_shared': 0,
                         'consolidation_labels_shared': 0, 'prediction_rows_shared': 0,
                         'reduced_prediction_rows_shared': 0, 'dream_ranked_rows': 0},
                'consolidation': {'tried': 0, 'refuted': 0, 'restored': 0,
                                  'cases': 0, 'differences': 0}}
    totals = {g: group() for g in ('stable', 'revised')}
    for pos in np.random.default_rng(110121).permutation(len(tasks)):
        group_name, k, previous = tasks[int(pos)]
        prompt = text(t, k)
        key = tokens(prompt)[2]
        x, old, y = draw(t, k, 272, f'ak/initial/{k}')
        p = extend(x, old, book['state']['paths'])
        width = old.shape[1] + len(previous['state']['paths'])
        require(np.array_equal(p[:, :width], extend(x, old, previous['state']['paths'])), 'route prefix changed')
        memory = {key: copy.deepcopy(previous['full'][key])}
        reply, ids = paid(y)
        initial = np.asarray(reply(list(range(48))))
        require(len(ids) == 48, 'wrong initial price')
        observe(memory, prompt, p[:48], initial)
        losses = estimate(memory[key], p.shape[1])
        provisional, incumbent = pick(losses), pick(losses[:width])
        xd, od, yd = draw(t, k, 272, f'ak/discovery/{k}')
        d = extend(xd, od, book['state']['paths'])
        xc, oc, yc = draw(t, k, 272, f'ak/confirmation/{k}')
        c = extend(xc, oc, book['state']['paths'])
        selected = {'representative': list(range(48)), 'dream': _target(d, incumbent, provisional, 48)}
        answers = {}
        for arm in arms:
            index = selected.get(arm, selected['representative'])
            reply, ids = paid(yd)
            discovery_y = np.asarray(reply(index))
            require(len(ids) == 48, 'wrong discovery price')
            reply, ids = paid(yc)
            confirm_y = np.asarray(reply(list(range(48))))
            require(len(ids) == 48, 'wrong confirmation price')
            answers[arm] = (index, discovery_y, confirm_y)
        routes = {}
        row = totals[group_name]
        for arm in arms:
            index, dy, cy = answers[arm]
            evidence = np.vstack((d[index], c[:48]))
            observed = np.r_[dy, cy]
            fallback, _ = _updated(memory, key, prompt, evidence, observed, width, observe, estimate, pick)
            if arm == 'fixed':
                routes[arm] = fallback
            elif arm == 'open':
                routes[arm], _ = _updated(memory, key, prompt, evidence, observed, p.shape[1], observe, estimate, pick)
            else:
                proposal, _ = _updated(memory, key, prompt, d[index], dy, p.shape[1], observe, estimate, pick)
                base, _ = _updated(memory, key, prompt, d[index], dy, width, observe, estimate, pick)
                proposed = proposal >= width
                confirmed = proposed and _net(c[:48, base], c[:48, proposal], cy) >= 4
                routes[arm] = proposal if confirmed else fallback
                stat = row['decisions'][arm]
                stat['proposals'] += int(proposed)
                stat['confirmed'] += int(confirmed)
                stat['returned'] += int(proposed and not confirmed)
        xf, of, yf = draw(t, k, 128, f'ak/fresh/{k}')
        f = extend(xf, of, book['state']['paths'])
        truth = np.asarray(yf, dtype=bool)
        require(len(truth) == 128, 'wrong fresh size')
        correct = {a: (f[:, routes[a]] >= .5) == truth for a in arms}
        for a in arms:
            row['hits'][a] += int(correct[a].sum())
        for name, result in row['paired'].items():
            a, b = (correct[v] for v in name.split('_'))
            result['gains'] += int((a & ~b).sum())
            result['losses'] += int((~a & b).sum())
        xg, og, yg = draw(t, k, 128, f'ak/consolidation/{k}')
        reply, ids = paid(yg)
        guard_y = np.asarray(reply(list(range(128))), dtype=bool)
        require(len(ids) == 128, 'wrong consolidation price')
        guard = _consolidate(book, xg, og, d[selected['representative']], guard_y, extend, require)
        for field, value in guard.items():
            row['consolidation'][field] += value
        row['tasks'] += 1
        row['applications'] += 128
        for field, value in (('initial_per_arm', 48), ('discovery_per_arm', 48),
                             ('confirmation_per_arm', 48), ('fresh_labels_shared', 128),
                             ('consolidation_labels_shared', 128), ('prediction_rows_shared', 944 + 256 * guard['tried']),
                             ('reduced_prediction_rows_shared', 128 * guard['tried']),
                             ('dream_ranked_rows', 272)):
            row['cost'][field] += value
    return {'primary': 'fresh_dream_minus_representative_paired_net', 'groups': totals}
