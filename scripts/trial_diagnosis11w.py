"""Blinded source diagnosis against independent numeric measurements."""
import json
import random
from time import perf_counter

import numpy as np
from lineage11w import main, compare, protected, require, digest, encode, memory_kib
from trial_relations11v import sample
from vibeweights.diagnosis11w import learn, naive

N, EXAM = 24, 48


def candidates(stage, x, gate, value):
    a, b, old, sign, size, limit, _ = x.T
    if stage == 0:
        return [a >= b, a > b, a <= b, np.ones(len(x), bool)]
    if stage == 1:
        return [np.where(gate, q, old) for q in
                (old + sign*size, old - sign*size, old + size, old)]
    return [np.where(gate, np.maximum(limit, value), old),
            np.where(gate, np.minimum(limit, value), old),
            np.where(gate, value, old), np.maximum(limit, value)]


def trace(xs, source, prior, patch=None):
    x = np.asarray(xs, dtype=float)
    g = candidates(0, x, None, None)[source[0]]
    if patch and patch['stage'] == 0:
        g = candidates(0, x, None, None)[patch['candidate']]
    values = candidates(1, x, g, None)
    v = np.asarray([prior.step(tuple(row[:5])+tuple(row[-1:]))[0] for row in xs]) if source[1] == 4 else values[source[1]]
    if patch and patch['stage'] == 1:
        v = values[patch['candidate']]
    finals = candidates(2, x, g, v)
    y = finals[source[2]]
    if patch and patch['stage'] == 2:
        y = finals[patch['candidate']]
    return [np.asarray(g), np.asarray(v), np.asarray(y)]


def records(xs, sources, prior, order, notices):
    x = np.asarray(xs, dtype=float)
    truth = trace(xs, (0, 0, 0), prior)
    out = {}
    for name, source in sources.items():
        obs = trace(xs, source, prior)
        stages = []
        for i in range(3):
            # Candidates at each actual source input, isolating the first fault.
            cs = candidates(i, x, obs[0], obs[1])
            stages.append(dict(observed=obs[i].tolist(), reference=truth[i].tolist(),
                               accused=notices[name] == i,
                               candidates=[cs[k].tolist() for k in order[name][i]]))
        out[name] = stages
    return out


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        prior = live.open.model
        rng = random.Random(seed)
        variants = [('healthy', (0, 0, 0)), ('misleading_accusation', (0, 0, 0)),
                    ('learned_prior', (0, 4, 0))]
        for fault in range(3):
            for operator in range(1, 4):
                bad = [0, 0, 0]
                bad[fault] = operator
                variants.append((f'fault_{fault}_{operator}', tuple(bad)))
        rng.shuffle(variants)
        sources = {f'source_{i}': v for i, (_, v) in enumerate(variants)}
        conditions = {f'source_{i}': label for i, (label, _) in enumerate(variants)}
        train = sample(f'w/{seed}/diag', 'train', N)
        # The naive arm receives 72 separate final-output measurements.
        control = sample(f'w/{seed}/naive', 'train', 3*N)
        exam = sample(f'w/{seed}/exam', 'shift', EXAM)
        order = {k: [rng.sample(range(4), 4) for _ in range(3)] for k in sources}
        notices = {k: (None if v == 'healthy' else rng.randrange(3))
                   for k, v in conditions.items()}
        data = records(train, sources, prior, order, notices)
        control_data = {k: v[2] for k, v in records(control, sources, prior, order, notices).items()}
        diagnosed, baseline = learn(data), naive(control_data)
        restored = json.loads(encode(data))
        require(learn(restored) == diagnosed, 'diagnosis restart drift')
        removed = sorted(data)[0]
        replay = {k: v for k, v in restored.items() if k != removed}
        fresh = records(train, {k: v for k, v in sources.items() if k != removed}, prior, order, notices)
        require(learn(replay) == learn(fresh), 'diagnosis withdrawal drift')
        proof.update(restart=True, withdrawal=True, removed=removed)
        # The assessor alone knows the reference on held-out cases.
        target = trace(exam, (0, 0, 0), prior)
        exam_records = records(exam, sources, prior, order, notices)
        # A stronger final-only control tries interventions at all stages.
        # It sees predictions from attempted patches, never the clean intermediates.
        proposals = {}
        for name, source in sources.items():
            row = control_data[name]
            choices = []
            for i in range(3):
                for k in order[name][i]:
                    patch = dict(stage=i, candidate=k)
                    y = trace(control, source, prior, patch)[2]
                    choices.append((int(np.sum(y != row['reference'])), patch))
            error, choice = min(choices, key=lambda a: a[0])
            unchanged = np.sum(np.asarray(row['observed']) != row['reference'])
            proposals[name] = choice if error < unchanged else None
        results = {}
        for name, source in sources.items():
            expected = next((i for i in range(3) if exam_records[name][i]['observed'] != exam_records[name][i]['reference']), None)
            item = dict(condition=conditions[name], notice=notices[name], expected=expected,
                        injected=int(conditions[name].split('_')[1])
                        if conditions[name].startswith('fault_') else None)
            for label, decisions in [('diagnosis', diagnosed), ('naive', baseline), ('search', proposals)]:
                choice = decisions[name]
                actual = None if choice is None else choice['stage']
                if choice and label != 'search':
                    choice = dict(choice, candidate=order[name][actual][choice['candidate']])
                prediction = trace(exam, source, prior, choice)[2]
                item[label] = dict(stage=actual, localized=actual == expected,
                    unnecessary=expected is None and choice is not None,
                    edits=int(choice is not None), correct=int(np.sum(prediction == target[2])))
            results[name] = item
        costs = dict(seconds=perf_counter()-start, peak_kib=memory_kib(),
                     measurements_per_source=3*N, max_candidate_evaluations_per_source=4*N,
                     search_evaluations=12*3*N)
    return dict(seed=seed, proof=proof, sources=results, measurements=3*N,
                receipt=digest(data), decisions=diagnosed), costs


def contrasts(rows):
    return {f'{metric}-{other}': compare(rows, lambda r: sum(
        int(v['diagnosis'][metric])-int(v[other][metric]) for v in r['sources'].values()))
        for metric in ('localized', 'correct') for other in ('naive', 'search')}


if __name__ == '__main__':
    main(run, contrasts)
