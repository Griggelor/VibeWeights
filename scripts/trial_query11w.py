"""Teacher-blind paired inquiry across three subjects, with equal request budgets."""
from collections import Counter
import json
import random
from time import perf_counter

import numpy as np
from host11s import batch, clone, hits
from host11w import bank
from lineage11w import main, compare, protected, require, digest, encode, memory_kib
from panels11s import teach
from tasks11r import partition, _sample
from tasks11s import truth
from tasks11u import panels
from vibeweights.course11r import Model, inputs
from vibeweights.query11w import choose, split_score

WORLDS = ('floor', 'mirror', 'reverse')
ARMS = ('split', 'disagree', 'random', 'fixed', 'timed', 'periodic')
ROUNDS, POOL = 16, 16


def proposals(key, seen):
    rng = random.Random(key)
    result = []
    for _ in range(10000):
        if len(result) == POOL:
            return result
        a = _sample(rng)
        field = rng.randrange(7)
        b = list(a)
        b[field] = -a[field] if field == 3 else rng.randint(1, 8) if field == 4 else rng.randint(3, 25)
        b = tuple(b)
        if a != b and a not in seen and b not in seen and partition(a) == partition(b) == 'train':
            result.append((a, b, field))
    raise RuntimeError('proposal sampling limit')


def study(seed, mode, models, norm, checks, start=None, stop=None, drop=None):
    net = clone(models[-1], reset=True)
    seen, receipts, totals, scores, timing = set(), [], Counter(), [], []
    begin = 0
    identity = [seed, mode, digest(models[-1].state())]
    if start is not None:
        blob, ticket = start
        require(digest(blob) == ticket, 'checkpoint altered')
        ident, begin, state, stored, receipts, counts, scores, timing = json.loads(blob)
        require(ident == identity and (not drop or min(drop) >= begin), 'foreign or stale checkpoint')
        net = Model.restore(state)
        seen = set(map(tuple, stored))
        totals.update(counts)
    for step in range(begin, len(WORLDS) * ROUNDS):
        if step == stop:
            blob = encode([identity, step, net.state(), sorted(seen), receipts, dict(totals), scores, timing])
            return blob, digest(blob)
        world, j = WORLDS[step // ROUNDS], step % ROUNDS
        key = f'w/{seed}/{world}/{j}'
        pool = proposals(key, seen)
        x = inputs([case for a, b, _ in pool for case in (a, b)], norm)
        votes = np.stack([m.predict(x)[:, 0] >= .5 for m in [*models, net]])
        pair_votes = [votes[:, 2*i:2*i+2].astype(int).tolist() for i in range(len(pool))]
        fields = [p[2] for p in pool]
        if mode in ('timed', 'periodic'):
            # The first window is observed before deciding whether to defer.
            early = max(split_score(v) for v in pair_votes[:POOL//2])
            late = mode == 'timed' and early < .5
            offset = POOL//2 if late else 0
            idx = offset + choose('split', pair_votes[offset:offset+POOL//2],
                                  fields[offset:offset+POOL//2], step, 0)
            timing.append([world, j, 'late' if late else 'early'])
            totals[world + ('_late' if late else '_early')] += 1
            totals[world + '_observed_candidates'] += POOL if late else POOL//2
        else:
            idx = choose(mode, pair_votes, fields, step,
                         random.Random(key + '/choice').randrange(len(pool)))
            totals[world + '_observed_candidates'] += POOL
        a, b, field = pool[idx]
        registration = digest([key, a, b, field, pair_votes[idx]])
        seen.update((a, b))
        totals[world + '_requested'] += 2
        totals[world + '_candidates'] += len(pool)
        # Unavailability is fixed in advance and independent of question and arm.
        answered = j % 4 != 3 and step not in (drop or ())
        if answered:
            labels = [truth(a, world), truth(b, world)]
            selected = votes[:, 2*idx:2*idx+2]
            totals[world + '_unanimous_wrong'] += sum(
                int(np.all(selected[:, k] == selected[0, k]) and selected[0, k] != bool(labels[k][0]))
                for k in range(2))
            totals[world + '_delivered'] += 2
            teach(net, batch(list(zip((a, b), labels)), norm), lr=.001, pair=0.)
        else:
            labels = None
            totals[world + '_unanswered'] += 2
        receipts.append(digest([registration, labels]))
        if j == ROUNDS - 1:
            scores.append({w: int(hits(net, checks[w]).reshape(-1, 2).all(axis=1).sum()) for w in WORLDS})
    return net, dict(counts=dict(totals), scores=scores, timing=timing, receipt=digest(receipts))


def verify(seed, models, norm, checks, reference, initial):
    args = (seed, 'split', models, norm, checks)
    checkpoint = study(*args, stop=4)
    resumed_net, resumed = study(*args, start=checkpoint)
    require(resumed == reference and resumed_net.state() == initial.state(), 'restart drift')
    drops = (5, 6, 8)  # One source supplies three early answered pairs.
    corrected_net, corrected = study(*args, start=checkpoint, drop=drops)
    fresh_net, fresh = study(*args, drop=drops)
    require(corrected == fresh and corrected_net.state() == fresh_net.state(), 'withdrawal drift')
    _, single = study(*args, start=checkpoint, drop=(5,))
    def impact(omitted):
        return [{world: reference['scores'][i][world] - omitted['scores'][i][world]
                 for world in WORLDS} for i in range(len(WORLDS))]
    return dict(restart=True, withdrawal=True, withdrawn_steps=list(drops),
                withdrawal_changes_state=corrected_net.state() != initial.state(),
                early_answer_impact=impact(single), source_impact=impact(corrected))


def run(seed, folder):
    started = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        study_started = perf_counter()
        before = [m.state() for m in models]
        checks = {}
        for world in WORLDS:
            exam = panels(f'w/{seed}/exam/{world}', world, live.pupil.meanings, n=64)['separate']
            checks[world] = batch([r for pair in exam for r in pair], norm)
        arms = {}
        for mode in ARMS:
            net, row = study(seed, mode, models, norm, checks)
            for world in WORLDS:
                require(row['counts'][world+'_requested'] == 32 and row['counts'][world+'_delivered'] == 24 and row['counts'][world+'_unanswered'] == 8, 'budget mismatch')
            arms[mode] = row
            if mode == 'split':
                proof.update(verify(seed, models, norm, checks, row, net))
        require(before == [m.state() for m in models], 'archive changed')
        costs = dict(peak_kib=memory_kib(), seconds=perf_counter()-started,
                     study_seconds=perf_counter()-study_started)
    return dict(seed=seed, proof=proof, lessons=lessons, arms=arms, exam_pairs=64), costs


def contrasts(rows):
    return {f'{world}/split-{mode}': compare(rows, lambda r, i=i, world=world, mode=mode:
            r['arms']['split']['scores'][-1][world] - r['arms'][mode]['scores'][-1][world])
            for i, world in enumerate(WORLDS) for mode in ARMS[1:] } | {
            f'{world}/timed-periodic': compare(rows, lambda r, world=world:
            r['arms']['timed']['scores'][-1][world] - r['arms']['periodic']['scores'][-1][world])
            for world in WORLDS}


if __name__ == '__main__':
    main(run, contrasts)
