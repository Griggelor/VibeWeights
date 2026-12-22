"""PT11U/3: paid isolation after invented multi-field counterexamples.

Each arm receives 64 shared random Floor preparation rounds and 64 target
rounds. Every round purchases exactly three answers and performs one update.
The selector is fitted only during preparation and frozen during target study.
"""
from collections import Counter
import json
import random
from time import perf_counter

import numpy as np

from host11s import batch, clone, hits
from host11u import bank
from lineage11u import encode, main, protected, compare, digest, require, memory_kib
from panels11s import classic, teach
from tasks11r import partition, _sample
from tasks11s import truth
from tasks11t import guided
from tasks11u import panels
from vibeweights.course11r import Model, inputs
from vibeweights.invent11t import propose
from vibeweights.simplify11u import Selector, changed, isolate

ARMS = ('learned', 'no_prior', 'random', 'disagree', 'external')
WORLDS = ('floor', 'mirror', 'reverse')
ROUNDS = 64
POOL = 16


def candidates(key, seen):
    pairs, attempts = propose(key, [], lambda x: partition(x) == 'train' and x not in seen, POOL)
    eligible = []
    for a, b in pairs:
        fields = [i for i in changed(a, b) if partition(isolate(a, b, i)) == 'train'
                  and isolate(a, b, i) not in seen]
        if fields:
            eligible.append(((a, b), fields))
    require(bool(eligible), 'no eligible isolated interventions')
    return eligible, attempts


def external(key, world, seen):
    if world in ('floor', 'mirror'):
        for attempt in range(1000):
            a, b = guided(f'{key}/{attempt}', world, 'train', 1)[0]
            if a not in seen and b not in seen:
                return a, b
    else:
        rng = random.Random(key)
        for _ in range(200000):
            a = _sample(rng)
            b = a[:4] + (rng.randint(1, 8),) + a[5:]
            if a == b or a in seen or b in seen or partition(a) != 'train' or partition(b) != 'train':
                continue
            source, gate, old, sign, size, _, goal = a
            size2 = b[4]
            if source >= gate and ((old-sign*size >= goal) != (old-sign*size2 >= goal)) and \
                    ((old+sign*size >= goal) == (old+sign*size2 >= goal)):
                return a, b
    raise RuntimeError('external sampling limit')


def choose_pair(key, mode, pool, models, net, norm):
    if mode != 'disagree':
        return random.Random(key).randrange(len(pool))
    xs = [x for (a, b), _ in pool for x in (a, b)]
    z = inputs(xs, norm)
    votes = np.stack([m.predict(z) >= .5 for m in [*models, net]])
    p = votes.mean(axis=0).reshape(len(pool), 2, 2)
    return int(np.argmax((p * (1-p)).sum(axis=(1, 2))))


def round_(key, world, mode, models, net, norm, selector, seen, learn):
    pool, attempts = candidates(key+'/pool', seen)
    if mode == 'external':
        a, b = external(key+'/external', world, seen)
        # Third answer is a fresh, invented case, also used to teach the child.
        field = None
    else:
        pair, fields = pool[choose_pair(key+'/pair', mode, pool, models, net, norm)]
        a, b = pair
    require(a != b and all(partition(x) == 'train' and x not in seen for x in (a, b)),
            'invalid original pair')
    # Confirm the two original endpoints before selecting the intervention.
    first_answers = [truth(a, world), truth(b, world)]
    if mode == 'external':
        third = next(x for pair, _ in pool for x in pair if x not in (a, b))
    else:
        if mode == 'learned':
            field = selector.choose(fields)
        elif mode == 'no_prior':
            field = min(fields)
        elif mode == 'disagree':
            xs = [isolate(a, b, i) for i in fields]
            z = inputs([a, *xs], norm)
            votes = np.stack([m.predict(z) >= .5 for m in [*models, net]])
            # Prefer changes whose predictions differ from the original.
            differences = (votes[:, 1:] != votes[:, :1]).mean(axis=(0, 2))
            field = fields[int(np.argmax(differences))]
        else:
            field = random.Random(key+'/field').choice(fields)
        third = isolate(a, b, field)
    xs = (a, b, third)
    require(len(set(xs)) == 3 and all(partition(x) == 'train' and x not in seen for x in xs),
            'duplicate or non-training case')
    # Only the selected third case receives a further teacher confirmation.
    ys = first_answers + [truth(third, world)]
    seen.update(xs)
    if learn:
        selector.observe(field, *ys)
    teach(net, batch(list(zip(xs, ys)), norm), lr=.001, pair=0.)
    return dict(paid=3, attempts=attempts, inspected=len(pool),
                endpoint_flip=int(ys[0][0] != ys[1][0]),
                isolated_flip=int(ys[0][0] != ys[2][0]) if field is not None else 0,
                isolated_given_flip=int(ys[0][0] != ys[1][0] and ys[0][0] != ys[2][0]) if field is not None else 0,
                isolated_trials=int(field is not None), field=field, receipt=digest([xs, ys]))


def study(seed, world, mode, models, norm, *, start=None, stop=None, drop=None, record=False):
    net, selector, seen = clone(models[-1], reset=True), Selector(), set()
    stats, receipts, fields = Counter(), [], Counter()
    identity = [seed, world, mode, digest(models[-1].state())] if record else None
    begin, removed, decisions = 0, None, []
    if start:
        blob, ticket = start
        require(record and digest(blob) == ticket, 'invalid selector checkpoint')
        old, begin, state, rates, stored, receipts = json.loads(blob)
        require(old == identity and (drop is None or begin <= drop[0]), 'stale selector')
        seen = set(map(tuple, stored))
        net = Model.restore(state)
        selector.trials, selector.successes = rates['trials'], rates['successes']
    # Preparation is identical in all arms and incurs the same 192 answers.
    for phase in ('prepare', 'target'):
        for j in range(ROUNDS):
            if phase == 'prepare':
                if j < begin:
                    continue
                if stop == j:
                    blob = encode([identity, j, net.state(), selector.state(), sorted(seen), receipts])
                    return blob, digest(blob)
                if drop and j == drop[0]:
                    seen.update(drop[1])
                    continue
            before = seen.copy() if record and removed is None else None
            key = f'u/{seed}/{phase}/{j}' if phase == 'prepare' else f'u/{seed}/{world}/{phase}/{j}'
            row = round_(key, 'floor' if phase == 'prepare' else world,
                         'random' if phase == 'prepare' else mode,
                         models, net, norm, selector, seen, phase == 'prepare')
            if record and phase == 'prepare' and j >= 4 and removed is None and row['endpoint_flip']:
                removed = j, sorted(seen-before)
            receipts.append(row.pop('receipt'))
            field = row.pop('field')
            if phase == 'target' and field is not None:
                fields[field] += 1
                decisions.append(field)
            for k, v in row.items():
                stats[phase+'_'+k] += v
    if record:
        require(net.step == 2*ROUNDS-int(drop is not None), 'missing selection step')
        return net.state(), selector.state(), digest(receipts), decisions, removed
    require(net.step == 2*ROUNDS and stats['prepare_paid'] == stats['target_paid'] == 3*ROUNDS,
            'unequal teaching budget')
    return net, dict(counts=dict(stats), fields=dict(fields), selector=selector.state(),
                     receipt=digest(receipts))


def verify(seed, models, norm, reference):
    args = seed, 'mirror', 'learned', models, norm
    original = study(*args, record=True)
    require(original[2] == reference['receipt'], 'wrong transcript')
    first = study(*args, record=True, stop=4)
    require(study(*args, record=True, start=first) == original, 'selector restart drift')
    drop = original[-1]
    require(drop and len(drop[1]) == 3, 'missing informative round')
    corrected = study(*args, record=True, start=first, drop=drop)
    require(corrected == study(*args, record=True, drop=drop) and corrected[1] != original[1],
            'selector withdrawal drift')
    return dict(restart=True, withdrawal=True, removed=drop[0],
                changed=sum(a != b for a, b in zip(original[3], corrected[3])))


def score(net, checks):
    return {k: int(hits(net, xy).reshape(-1, 2).all(axis=1).sum()) for k, xy in checks.items()}


def run(seed, folder):
    costs, worlds = Counter(), {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        for world in WORLDS:
            exam = panels(f'u/{seed}/exam/{world}', world, live.pupil.meanings)
            checks = {k: batch([r for pair in v for r in pair], norm) for k, v in exam.items()}
            checks['old'] = classic(seed, norm)
            arms = {}
            for mode in ARMS:
                start = perf_counter()
                net, row = study(seed, world, mode, models, norm)
                row['scores'] = score(net, checks)
                arms[mode] = row
                costs[mode] += perf_counter()-start
            worlds[world] = dict(arms=arms, exam_pairs={k: len(v) for k, v in exam.items()})
        start = perf_counter()
        proof.update(verify(seed, models, norm, worlds['mirror']['arms']['learned']))
        costs['rebuild'] = perf_counter()-start
        require(before == [m.state() for m in models], 'archive changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=lessons, worlds=worlds), costs


def contrasts(rows):
    return {f'{w}/learned-{m}': compare(rows, lambda r, w=w, m=m:
            r['worlds'][w]['arms']['learned']['scores']['separate'] -
            r['worlds'][w]['arms'][m]['scores']['separate'])
            for w in WORLDS for m in ARMS[1:]}


if __name__ == '__main__':
    main(run, contrasts)
