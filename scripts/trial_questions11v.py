"""PT11V: preregistered self-invented questions with delayed Floor reward.

All proposals and disjoint reward probes are registered before any labels.
Four teacher answers per round; two live training examples, one update.
A private child is compared to one repeated previously paid update. The two
reward labels never enter the live update. Strategy is frozen during transfer.
"""
from collections import Counter
import json
import random
from time import perf_counter

import numpy as np
from host11s import batch, clone, hits
from host11v import bank
from lineage11v import main, protected, compare, require, digest, encode, memory_kib
from panels11s import classic, teach
from tasks11r import partition, _sample
from tasks11s import truth
from tasks11u import panels
from trial_simplify11u import external
from vibeweights.course11r import Model, inputs
from vibeweights.questions11v import Strategy, features

ARMS = ('learned', 'random', 'disagree', 'external', 'untrained')
WORLDS = ('floor', 'mirror', 'reverse')
ROUNDS = 32
POOL = 16


def proposals(key, seen, n=POOL):
    rng = random.Random(key)
    result, rejected = [], 0
    for _ in range(10000):
        if len(result) == n:
            return result, rejected
        a = _sample(rng)
        field = rng.randrange(7)
        b = list(a)
        b[field] = (-a[field] if field == 3 else rng.randint(1, 8) if field == 4 else rng.randint(3, 25))
        b = tuple(b)
        if a == b or a in seen or b in seen or partition(a) != 'train' or partition(b) != 'train':
            rejected += 1
            continue
        result.append((a, b, field))
    raise RuntimeError('proposal sampling limit')


def reward_probe(key, a, b, field, seen):
    rng = random.Random(key)
    rejected = 0
    for _ in range(100000):
        c = list(_sample(rng))
        c[field] = a[field]
        d = c[:]
        d[field] = b[field]
        c, d = tuple(c), tuple(d)
        if (len({a, b, c, d}) == 4 and c not in seen and d not in seen and
                partition(c) == 'probe' and partition(d) == 'probe' and
                any(c[i] != a[i] for i in range(7) if i != field)):
            return c, d, rejected
        rejected += 1
    raise RuntimeError('reward probe sampling limit')


def describe(pool, models, net, norm):
    xs = [x for a, b, _ in pool for x in (a, b)]
    z = inputs(xs, norm)
    predictions = np.stack([m.predict(z)[:, 0] >= .5 for m in [*models, net]])
    return [features(field, list(zip(predictions[:, 2*i], predictions[:, 2*i+1])))
            for i, (_, _, field) in enumerate(pool)]


def round_(key, world, mode, models, net, norm, strategy, seen, previous, learn):
    pool, rejected = proposals(key+'/pool', seen)
    feats = describe(pool, models, net, norm)
    if mode == 'external':
        a, b = external(key+'/external', world, seen)
        field = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
        require(sum(x != y for x, y in zip(a, b)) == 1, 'external contrast is not one-field')
        selected = (a, b, field)
        f = describe([selected], models, net, norm)[0]
    else:
        if mode == 'random':
            idx = random.Random(key+'/choice').randrange(len(pool))
        elif mode == 'disagree':
            idx = max(range(len(pool)), key=lambda i: (feats[i][7], -i))
        else:
            idx = strategy.choose(feats) if mode == 'learned' else Strategy().choose(feats)
        selected, f = pool[idx], feats[idx]
    a, b, field = selected
    c, d, rejected_reward = reward_probe(key+'/reward', a, b, field, seen)
    cases = (a, b, c, d)
    require(len(set(cases)) == 4 and all(partition(x) == 'train' and x not in seen for x in (a, b)) and all(partition(x) == 'probe' and x not in seen for x in (c, d)), 'invalid registered probes')
    selected_votes = np.stack([m.predict(inputs([a, b], norm))[:, 0] >= .5
                               for m in [*models, net]])
    registration = digest([key, cases, field, f, selected_votes.astype(int).tolist()])
    # The only oracle calls occur after registration.
    labels = [truth(x, world) for x in cases]
    unanimous_wrong = sum(int(np.all(selected_votes[:, i] == selected_votes[0, i]) and
                              selected_votes[0, i] != bool(labels[i][0])) for i in range(2))
    chosen = list(zip(cases[:2], labels[:2]))
    reward = list(zip(cases[2:], labels[2:]))
    gain = 0.
    if learn:
        child, control = clone(net), clone(net)
        teach(child, batch(chosen, norm), lr=.001, pair=0.)
        teach(control, batch(previous if previous else chosen, norm), lr=.001, pair=0.)
        zx, zy = batch(reward, norm)
        gain = float(np.mean((control.predict(zx)[:, 0]-zy[:, 0])**2) -
                     np.mean((child.predict(zx)[:, 0]-zy[:, 0])**2))
        strategy.observe(f, gain)
    teach(net, batch(chosen, norm), lr=.001, pair=0.)
    seen.update(cases)
    return chosen, dict(paid=4, candidates=len(pool), rejected=rejected+rejected_reward,
                        reward=gain, field=field, unanimous_wrong=unanimous_wrong,
                        endpoint_flip=int(labels[0][0] != labels[1][0]),
                        replicated_flip=int(labels[0][0] != labels[1][0] and labels[2][0] != labels[3][0]), registration=registration,
                        receipt=digest([registration, labels]))


def study(seed, world, mode, models, norm, *, start=None, stop=None, drop=None):
    net, strategy, seen, previous = clone(models[-1], reset=True), Strategy(), set(), None
    receipts, stats, decisions, removed = [], Counter(), [], None
    identity = [seed, world, mode, digest(models[-1].state())]
    begin = 0
    if start:
        blob, ticket = start
        require(digest(blob) == ticket, 'altered checkpoint')
        ident, begin, state, rates, stored, previous, receipts, totals = json.loads(blob)
        require(ident == identity and (drop is None or begin <= drop[0]), 'foreign checkpoint')
        net = Model.restore(state)
        strategy = Strategy(**rates)
        seen = set(map(tuple, stored))
        if previous:
            previous = [(tuple(x), tuple(y)) for x, y in previous]
        stats.update(totals)
    for phase in ('prepare', 'target'):
        for j in range(ROUNDS):
            if phase == 'prepare':
                if j < begin:
                    continue
                if stop == j:
                    blob = encode([identity, j, net.state(), strategy.state(), sorted(seen), previous, receipts, dict(stats)])
                    return blob, digest(blob)
                if drop and j == drop[0]:
                    seen.update(map(tuple, drop[1]))
                    continue
            old = seen.copy()
            key = f'v/{seed}/prepare/{j}' if phase == 'prepare' else f'v/{seed}/{world}/target/{j}'
            previous, row = round_(key, 'floor' if phase == 'prepare' else world,
                                   'random' if phase == 'prepare' else mode,
                                   models, net, norm, strategy, seen, previous, phase == 'prepare')
            if phase == 'prepare' and j >= 4 and removed is None:
                removed = (j, sorted(seen-old))
            receipts.append(row['receipt'])
            if phase == 'target':
                decisions.append(row['field'])
            for k in ('paid', 'candidates', 'rejected', 'reward', 'unanimous_wrong', 'endpoint_flip', 'replicated_flip'):
                stats[phase+'_'+k] += row[k]
    return net, dict(counts=dict(stats), strategy=strategy.state(), receipt=digest(receipts),
                     decisions=decisions, removed=removed)


def score(net, checks):
    return {k: int(hits(net, xy).reshape(-1, 2).all(axis=1).sum()) for k, xy in checks.items()}


def verify(seed, models, norm, reference):
    args = seed, 'mirror', 'learned', models, norm
    initial, original = study(*args)
    require(original == reference, 'transcript mismatch')
    checkpoint = study(*args, stop=4)
    resumed_net, resumed = study(*args, start=checkpoint)
    require(resumed == original and resumed_net.state() == initial.state(), 'restart drift')
    drop = original['removed']
    require(drop and len(drop[1]) == 4, 'missing retraction')
    corrected_net, corrected = study(*args, start=checkpoint, drop=drop)
    replay_net, replayed = study(*args, drop=drop)
    require(corrected == replayed and corrected_net.state() == replay_net.state() != initial.state(), 'retraction drift')
    return dict(restart=True, withdrawal=True, removed=drop[0],
                strategy_changed=corrected['strategy'] != original['strategy'])


def run(seed, folder):
    worlds, costs = {}, Counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        for world in WORLDS:
            exam = panels(f'v/{seed}/exam/{world}', world, live.pupil.meanings)
            checks = {k: batch([r for pair in v for r in pair], norm) for k, v in exam.items()}
            checks['old'] = classic(seed, norm)
            arms = {}
            for mode in ARMS:
                start = perf_counter()
                net, row = study(seed, world, mode, models, norm)
                require(row['counts']['prepare_paid'] == row['counts']['target_paid'] == 4*ROUNDS, 'unequal budget')
                row['scores'] = score(net, checks)
                arms[mode] = row
                costs[mode] += perf_counter()-start
            worlds[world] = dict(arms=arms, exam_pairs={k: len(v) for k, v in exam.items()})
        reference = dict(worlds['mirror']['arms']['learned'])
        reference.pop('scores')
        proof.update(verify(seed, models, norm, reference))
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
