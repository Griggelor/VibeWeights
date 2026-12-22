"""Select a rehearsal strategy on early experience; freeze it on later courses."""
import json
from random import Random
from time import perf_counter

import numpy as np
from host11s import batch, clone
from host11w import bank
from lineage11w import main, compare, protected, require, digest, encode, memory_kib
from tasks11r import _sample, partition, truth
from vibeweights.course11r import Model
from vibeweights.policy11w import POLICIES, evolve, exercise, score

DEV, LATER = 8, 32
TRIALS = tuple(k for k in POLICIES if k.startswith('trial_'))


def course(seed, norm):
    rng = Random(f'w/{seed}/course')
    blocks = []
    used = set()
    for j in range(DEV + LATER):
        world = rng.choice(('floor', 'cap'))
        def rows(split, n):
            result = []
            while len(result) < n:
                x = _sample(rng)
                if partition(x) == split and x not in used:
                    used.add(x)
                    result.append((x, truth(x, world)))
            return result
        check_split = 'probe' if j < DEV else 'boundary'
        wake, ordinary = rows('train', 32), rows(check_split, 32)
        rare = []
        while len(rare) < 16:
            goal = rng.randint(8, 20)
            if world == 'floor':
                old, sign = goal - rng.randint(2, 6), -1
            else:
                old, sign = goal + rng.randint(2, 6), 1
            a = (rng.randint(14, 25), rng.randint(3, 13), old, sign, rng.randint(1, 8), goal-1, goal)
            b = a[:5] + (goal+1, goal)
            # Different source/gate offsets provide distinct invariant partitions.
            offset = rng.randint(-7, 5)
            a = (a[0]+offset, a[1], *a[2:])
            b = (b[0]+offset, b[1], *b[2:])
            if (partition(a) == check_split and a not in used and b not in used
                    and truth(a, world)[0] != truth(b, world)[0]):
                used.update((a, b))
                rare.append(((a, truth(a, world)), (b, truth(b, world))))
        blocks.append(dict(wake=batch(wake, norm), ordinary=batch(ordinary, norm),
                           rare=batch([v for p in rare for v in p], norm)))
    return blocks


def develop(parent, blocks, omit=None, stop=None, state=None):
    """Retain all candidates and their accumulated, held-out development scores."""
    if state is None:
        nets = {k: clone(parent) for k in TRIALS}
        histories = {k: [] for k in TRIALS}
        scores = {k: 0 for k in TRIALS}
        begin = 0
    else:
        begin, nets, histories, scores = state
    for j in range(begin, DEV if stop is None else stop):
        if j == omit:
            continue
        for k, net in nets.items():
            exercise(net, blocks[j], histories[k], k)
            scores[k] += score(net, blocks[j]['ordinary']) + 2*score(net, blocks[j]['rare'], True)
    return (DEV if stop is None else stop), nets, histories, scores


def snapshot(state):
    begin, nets, histories, scores = state
    body = encode([begin, {k: v.state() for k, v in nets.items()},
                   {k: [[x.tolist(), y.tolist()] for x, y in h]
                    for k, h in histories.items()}, scores])
    return body, digest(body)


def restore(saved):
    body, receipt = saved
    require(digest(body) == receipt, 'damaged strategy checkpoint')
    begin, nets, histories, scores = json.loads(body)
    return (begin, {k: Model.restore(v) for k, v in nets.items()},
            {k: [tuple(map(np.asarray, xy)) for xy in h] for k, h in histories.items()}, scores)


def signature(state):
    return snapshot(state)[1]


def later_model(parent, blocks, policy):
    net, seen = clone(parent), []
    for block in blocks[DEV:]:
        exercise(net, block, seen, policy)
    return net


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parent = models[-1]
        baseline = digest([m.state() for m in models])
        t = perf_counter()
        blocks = course(seed, norm)
        costs['course_seconds'] = perf_counter()-t
        t = perf_counter()
        dev = develop(parent, blocks)
        costs['selection_seconds'] = perf_counter()-t
        selected = evolve(dev[3])
        # A matched selection-compute control uses the same candidate runs but
        # commits to the cyclic policy regardless of their validation outcomes.
        fixed = 'cyclic'
        t = perf_counter()
        first = develop(parent, blocks, stop=3)
        resumed = develop(parent, blocks, state=restore(snapshot(first)))
        require(signature(dev) == signature(resumed), 'restart drift')
        partial = develop(parent, blocks, stop=3)
        revised = develop(parent, blocks, omit=4, state=restore(snapshot(partial)))
        fresh = develop(parent, blocks, omit=4)
        require(signature(revised) == signature(fresh), 'withdrawal drift')
        revised_later = later_model(parent, blocks, evolve(revised[3]))
        fresh_later = later_model(parent, blocks, evolve(fresh[3]))
        require(revised_later.state() == fresh_later.state(), 'withdrawal downstream drift')
        proof.update(restart=True, withdrawal=True,
                     withdrawal_strategy=evolve(revised[3]),
                     strategy_changed=evolve(revised[3]) != selected,
                     withdrawal_matches_fresh=True, withdrawal_later_matches_fresh=True)
        costs['verification_seconds'] = perf_counter()-t
        outcomes, update_counts = {}, {}
        for name, policy in [('evolved', selected), ('cyclic', fixed),
                             *[(k, k) for k in ('early', 'late', 'bursts')]]:
            # Identical parent and training data for every frozen evaluation arm.
            net, seen = clone(parent), []
            t = perf_counter()
            ordinary = rare = 0
            for block in blocks[DEV:]:
                exercise(net, block, seen, policy,
                         selection_probe=(name == 'cyclic' and selected[1] == 'hard'))
                ordinary += score(net, block['ordinary'])
                rare += score(net, block['rare'], True)
            costs[name+'_seconds'] = perf_counter()-t
            outcomes[name] = dict(ordinary=ordinary, rare=rare)
            update_counts[name] = net.step-parent.step
            require(update_counts[name] == LATER*10, 'update budget drift')
        require(digest([m.state() for m in models]) == baseline, 'parent drift')
        costs['peak_kib'] = memory_kib()
        info = dict(selected=selected, development_scores=dev[3],
                    fixed_compute_control=fixed, updates=update_counts,
                    development_blocks=DEV, later_blocks=LATER,
                    validation_receipt=digest(dev[3]))
    return dict(seed=seed, proof=proof, lessons=lessons, policy=info, scores=outcomes), costs


def contrasts(rows):
    return {f'evolved-cyclic-{metric}': compare(rows, lambda r:
            r['scores']['evolved'][metric]-r['scores']['cyclic'][metric])
            for metric in ('rare', 'ordinary')}


if __name__ == '__main__':
    main(run, contrasts)
