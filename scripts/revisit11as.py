"""Additional, prospective one-observation diagnosis on fresh worlds."""
from collections import defaultdict
import numpy as np
from life11as import Head, grade, play, target, require, digest


def collisions(weights):
    p = Head(weights).probabilities().reshape(2, 4, 4)
    for op in range(2):
        groups = defaultdict(list)
        for x, row in enumerate(p[op]):
            if row.max() >= .9:
                groups[int(row.argmax())].append(4*op+x)
        for rows in groups.values():
            if len(rows) > 1:
                yield from rows


def expectation(older):
    views = [w for w in older.values() if (Head(w).probabilities().max(1) >= .9).all()]
    hits = sum(bool(list(collisions(w))) for w in views)
    return hits, len(views)


def plan(older, new):
    # Estimate frequency from internally predicted complete worlds alone.
    hits, total = expectation(older)
    requests = []
    for i, weights in new['library'].items():
        candidates = set(collisions(weights))
        if total and hits*2 < total and candidates:
            seen = {row: j for j, (row, _) in enumerate(new['ledger'][i])}
            oldest = lambda rows: min(rows, key=lambda a: (seen.get(a, -1), a))
            requests.append([i, sorted(candidates), oldest(candidates), oldest(range(8))])
    return requests


def revisit(seed, previous):
    carried = previous['policy']
    before = digest(carried)
    run = play(seed, {}, start=48, policy=carried)
    require(before == digest(carried), 'source policy changed')
    ids = list(run['library'])
    require(ids == list(range(48, 96)), 'wrong panel')
    requests = plan(previous['library'], run)
    # Reveal outcomes only after every request is committed.
    initial = grade(list(run['library'].values()), ids, True)
    duplicate, oldest = initial.copy(), initial.copy()
    random = initial.astype(float)
    rows = []
    for i, candidates, a, b in requests:
        branches = []
        for j in range(8):
            model = Head(run['library'][i])
            model.observe(j, int(target(i, True)[j]))
            branches.append(model.save())
        values = grade(branches, [i]*8, True)
        duplicate[i-48], oldest[i-48], random[i-48] = values[a], values[b], values.mean(0)
        rows.append([i, candidates, a, b, values.tolist()])
    return dict(seed=seed, source=before, frequency=list(expectation(previous['library'])),
                trace=digest(run['trace']), proposed=requests, trials=rows, baseline=initial.tolist(),
                arms={k: v.sum(0).tolist() for k, v in [('none', initial), ('oldest', oldest),
                                                       ('random', random), ('conflict', duplicate)]})


def reset_control(seed):
    """Exploratory paired contrast: same new schedules and exploration random stream."""
    from life11as import Agency
    obj = Agency(seed)
    # Use the same state of the exploration generator as after the original course.
    # Selecting a check uses one sample from the same number of accessible rows
    # because there is no guest in the new environments.
    return obj


def compare_history(seed, previous):
    carried = previous['policy']
    reset = reset_control(seed)
    reset.rng.bit_generator.state = carried['rng']
    result = {}
    schedules = []
    for arm, initial in [('retained', carried), ('reset', reset.save())]:
        run = play(seed, {}, start=48, policy=initial)
        ids = list(run['library'])
        schedules.append([(t['access'], t['explore']) for t in run['trace']])
        result[arm] = dict(final=grade(list(run['library'].values()), ids, True).sum(0).tolist(),
                           actions=sum(int(t['accepted']) for t in run['trace']),
                           corrections=sum(int(t['corrected']) for t in run['trace']),
                           trace=digest(run['trace']))
    require(schedules[0] == schedules[1], 'unpaired schedules')
    return result
