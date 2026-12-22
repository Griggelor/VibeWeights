"""PT11V: discover shared numerical programs from verified episodes.

Supervision includes the final numeric state, which is richer than the binary
outcomes in prior experiments. The simulator alone knows world semantics.
All training and probe episodes are distinct; invariant partitions separate
those from the held-out translation and boundary examinations.
"""
from collections import Counter
import random
from time import perf_counter

import numpy as np

from lineage11v import main, compare, protected, digest, require, encode, memory_kib
from tasks11r import partition, _sample, _translated
from tasks11t import guided
from vibeweights.relations11v import search, predict, unique_nodes, _fit

WORLDS = ('floor', 'mirror', 'reverse')
TRAIN, PROBE, EXAM = 80, 40, 64
DEPTH, BEAM, TERMS = 2, 10, 6


def observed(x, world):
    """Simulate a verified final value, in addition to the prior binary label."""
    source, gate, old, sign, size, boundary, _ = x
    if source < gate:
        return old
    step = old + sign * size
    if world == 'floor':
        return max(boundary, step)
    if world == 'mirror':
        return boundary - abs(step - boundary)
    if world == 'reverse':
        return old - sign * size
    raise ValueError('unknown world')


def sample(seed, part, n):
    rng = random.Random(seed)
    result, seen = [], set()
    while len(result) < n:
        x = _sample(rng)
        if partition(x) == part and x not in seen:
            seen.add(x)
            result.append(x)
    return result


def observations(xs, world):
    return [(x, observed(x, world)) for x in xs]


def fit_replay(train, probe, shared=True):
    """Fit solely from provided observations; deletion is a fresh replay."""
    if shared:
        return search(train, probe, DEPTH, BEAM, TERMS)
    return [search([a], [b], DEPTH, BEAM, TERMS) for a, b in zip(train, probe)]


def format_expression(e):
    if e[0] == 'x':
        return f'x{e[1]}'
    if e[0] == 'one':
        return '1'
    if e[0] in ('abs', 'pos', 'step'):
        return f'{e[0]}({format_expression(e[1])})'
    return f'({format_expression(e[1])}{e[0]}{format_expression(e[2])})'


def scores(model, xs, world):
    y = np.array([observed(x, world) for x in xs], dtype=float)
    guess = predict(model, xs)
    exact = np.isclose(guess, y, atol=1e-6, rtol=0)
    # The outcome uses the independently observed goal, just as in tasks11s.
    goal = np.array([x[6] for x in xs])
    return dict(n=len(xs), exact=int(exact.sum()), outcome=int(((guess >= goal) == (y >= goal)).sum()),
                mae=float(np.mean(np.abs(guess-y))),
                example=dict(input=xs[0], observed=float(y[0]), predicted=float(guess[0]),
                             observed_outcome=int(y[0] >= goal[0]),
                             predicted_outcome=int(guess[0] >= goal[0])))


def pair_scores(model, pairs, world):
    xs = [x for pair in pairs for x in pair]
    actual = np.asarray([observed(x, world) for x in xs], dtype=float).reshape(-1, 2)
    predicted = predict(model, xs).reshape(-1, 2)
    goals = np.asarray([x[6] for x in xs]).reshape(-1, 2)
    return dict(pairs=len(pairs), exact_pairs=int(np.isclose(predicted, actual, atol=1e-6, rtol=0).all(axis=1).sum()),
                outcome_pairs=int(((predicted >= goals) == (actual >= goals)).all(axis=1).sum()),
                example=dict(inputs=pairs[0], observed=actual[0].tolist(),
                             predicted=predicted[0].tolist()))


def used_subexpressions(model):
    found = set()
    def visit(e):
        if e[0] not in ('x', 'one'):
            found.add(e)
            for child in e[1:]:
                if isinstance(child, tuple):
                    visit(child)
    for e in model['expressions']:
        visit(e)
    return found


def experiment(seed):
    rng = f'v/{seed}'
    # Worlds share input examples; there is no duplication across partitions.
    tx = sample(rng+'/train', 'train', TRAIN)
    px = sample(rng+'/probe', 'probe', PROBE)
    hx = sample(rng+'/shift', 'shift', EXAM)
    bx = sample(rng+'/boundary', 'boundary', EXAM)
    exams = {'shift': hx + [_translated(x, 31) for x in hx] + [_translated(x, -31) for x in hx],
             'boundary': bx + [x[:5]+(x[5]+8,)+x[6:] for x in bx]}
    training = [observations(tx, w) for w in WORLDS]
    probes = [observations(px, w) for w in WORLDS]
    shared = fit_replay(training[:2], probes[:2])
    independent = fit_replay(training, probes, False)
    linear = search(training, probes, depth=0, beam=BEAM, terms=TERMS)
    # Freeze the discovered shared library before fitting the third task.
    x = np.asarray(tx, dtype=float)
    y = np.asarray([v for _, v in training[2]], dtype=float)
    expr, coef = _fit(shared['library'], x, y, TERMS)
    transfer = dict(expressions=expr, coefficients=coef)
    models = {'shared': shared['models'] + [transfer],
              'independent': [v['models'][0] for v in independent],
              'linear': linear['models']}
    contrasts = {w: guided(rng+'/distinguish/'+w, w, 'boundary', 32) for w in WORLDS[:2]}
    result = {}
    for arm, ms in models.items():
        result[arm] = dict(tasks={w: {k: scores(m, xs, w) for k, xs in exams.items()}
                                 for w, m in zip(WORLDS, ms)},
                           distinguishing={w: {str(delta): pair_scores(m, [(_translated(a, delta), _translated(b, delta))
                                                             for a, b in contrasts[w]], w)
                                               for delta in (0, 31, -31)}
                                           for w, m in zip(WORLDS[:2], ms[:2])},
                           unique_nodes=unique_nodes(ms[:2]),
                           shared_noninput_nodes=len(used_subexpressions(ms[0]) & used_subexpressions(ms[1])),
                           readout_terms=[len(m['expressions']) for m in ms],
                           expressions=[[dict(feature=format_expression(e), coefficient=c)
                                         for e, c in zip(m['expressions'], m['coefficients'])]
                                        for m in ms])
    return dict(arms=result, shared_stages=shared['stage_sizes'],
                selected_stages=shared['selected_stages'],
                observations=dict(train=TRAIN, probe=PROBE, per_task=True,
                                  final_numeric_value=True),
                held_out={k: len(v) for k, v in exams.items()}), (training, probes, shared)


def verify(train, probes, reference):
    # Serialize verified observations as a checkpoint, then rebuild from it.
    import json
    checkpoint = encode(dict(train=train, probes=probes))
    restored = json.loads(checkpoint)
    rebuilt = fit_replay(restored['train'][:2], restored['probes'][:2])
    require(encode(rebuilt) == encode(reference), 'restart drift')
    # Remove one verified episode, including its value, from both replay paths.
    reduced = [[r for i, r in enumerate(task) if i != 0] for task in train[:2]]
    restored_reduced = [[r for i, r in enumerate(task) if i != 0] for task in restored['train'][:2]]
    a = fit_replay(reduced, probes[:2])
    b = fit_replay(restored_reduced, restored['probes'][:2])
    require(encode(a) == encode(b), 'deletion replay drift')
    return dict(restart=True, withdrawal=True, deletion=True, removed_per_task=1,
                original_digest=digest(train[:2]), reduced_digest=digest(reduced),
                changed=encode(a) != encode(reference))


def run(seed, folder):
    costs = Counter()
    with protected(seed, folder) as (_, _, _, _, proof):
        start = perf_counter()
        result, (train, probes, shared) = experiment(seed)
        costs['experiment_seconds'] = perf_counter()-start
        start = perf_counter()
        proof.update(verify(train, probes, shared))
        costs['replay_seconds'] = perf_counter()-start
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, **result), dict(costs)


def contrasts(rows):
    return {f'{w}/{arm}': compare(rows, lambda r, w=w, arm=arm:
            r['arms']['shared']['tasks'][w]['shift']['exact'] -
            r['arms'][arm]['tasks'][w]['shift']['exact'])
            for w in WORLDS for arm in ('independent', 'linear')}


if __name__ == '__main__':
    main(run, contrasts)
