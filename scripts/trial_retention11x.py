"""PT11X retention: private sharing, subject shift, and bounded rollback."""
from copy import deepcopy
from random import Random
from time import perf_counter

import numpy as np

from experience11u import size
from host11s import batch, clone
from host11x import bank
from lineage11x import main, compare, protected, require, digest, encode, memory_kib
from panels11s import teach
from trial_dream11v import draw, exams
from vibeweights.retention11x import observations, recover, share
from vibeweights.sharing11w import routes

# The last two lessons are a deliberately shifted subject distribution.
SCHEDULE = ('classic', 'plus', 'floor', 'mirror', 'classic', 'plus', 'floor', 'mirror')
WITHDRAW = 4


def course(seed, norm):
    reserved = set()
    result = []
    for j, world in enumerate(SCHEDULE):
        key = f'x/{seed}/{j}'
        rows = draw(key, world, 'train', 128, reserved)
        guards = draw(key+'/guard', world, 'probe', 48, reserved)
        result.append((batch(rows[:32], norm), batch(rows[32:], norm),
                       batch(guards[:32], norm), batch(guards[32:], norm)))
    return result


def develop(seed, parent, data, *, checkpoint=None, stop=None, omit=None):
    if checkpoint is None:
        pool, records, events, start = [clone(parent)], [], [], 0
    else:
        pool, records, events, start = deepcopy(checkpoint)
    end = len(data) if stop is None else stop
    for j in range(start, end):
        if j == omit:
            continue
        cue, lesson, ordinary, guard = data[j]
        # Shared layers are the actual starting point for the later private branch.
        source = pool
        if j >= 6 and records:
            source, _, _, _ = share(pool, records)
        chosen = routes(source, [dict(cue=cue)])[0]
        child = clone(source[chosen], reset=True)
        for _ in range(8):
            teach(child, lesson, lr=.002, pair=0.)
        pool.append(child)
        records.append(dict(cue=cue, ordinary=ordinary, rare=guard))
        packed, info, before, after = share(pool, records)
        events.append(dict(lesson=j, parent=chosen, sharing=info,
                           before=before, after=after))
    if stop is not None:
        return pool, records, events, end
    return pool, records, events


def signature(result):
    pool, records, events = result
    return digest([m.state() for m in pool] + [events])


def finish(pool, records, seed):
    shared, info, before, after = share(pool, records)
    unit = size(pool[0])
    capacity = min(len(pool), info['parameter_bytes']//unit)
    require(capacity >= 1, 'insufficient shared budget')
    # The shifted guards alone choose the rollback set.
    selected = recover(pool, records[-2:], capacity)
    random_ids = sorted(Random(f'x/{seed}/rollback').sample(range(len(pool)), capacity))
    recovery = [clone(pool[i]) for i in selected]
    return shared, info, before, after, selected, random_ids, recovery, unit


def verify(seed, parent, data, original, final):
    checkpoint = develop(seed, parent, data, stop=3)
    restarted = develop(seed, parent, data, checkpoint=checkpoint)
    require(signature(original) == signature(restarted), 'restart drift')
    require(digest(finish(*restarted[:2], seed)[1:6]) == digest(final[1:6]), 'restart recovery drift')
    revised = develop(seed, parent, data, checkpoint=checkpoint, omit=WITHDRAW)
    fresh = develop(seed, parent, data, omit=WITHDRAW)
    require(signature(revised) == signature(fresh), 'withdrawal drift')
    require(digest(finish(*revised[:2], seed)[1:6]) ==
            digest(finish(*fresh[:2], seed)[1:6]), 'withdrawal recovery drift')
    require(signature(revised) != signature(original), 'withdrawal had no effect')
    return dict(restart=True, withdrawal=True, removed=WITHDRAW)


def examine(pool, ids, checks):
    chosen = routes(pool, [dict(cue=cue) for _, cue, _ in checks])
    result = {}
    for (world, _, tests), ix in zip(checks, chosen):
        for kind, (x, y) in tests.items():
            if kind == 'wording':
                continue
            bits = ((pool[ix].predict(x) >= .5) == y).all(axis=1)
            if len(bits) % 2 == 0:
                bits = bits.reshape(-1, 2).all(axis=1)
            result[world+'/'+kind] = dict(route=ids[ix], hits=int(bits.sum()),
                                           n=len(bits), successes=bits.astype(int).tolist())
    return result


def compress(views):
    # 32 ordinary success flags per expert, most significant bit first.
    return dict(routes=views['routes'], masks=[[np.packbits(bits).tobytes().hex()
                for bits in row] for row in views['individual']])


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        original_states = [m.state() for m in models]
        start = perf_counter()
        data = course(seed, norm)
        original = develop(seed, models[-1], data)
        pool, records, events = original
        final = finish(pool, records, seed)
        shared, info, before, after, selected, random_ids, recovery, unit = final
        proof.update(verify(seed, models[-1], data, original, final))
        # Only now are rare, independent final tests generated and exposed.
        checks = list(exams('x/'+str(seed), norm, live.pupil.meanings))
        all_ids = list(range(len(pool)))
        arms = {}
        for name, nets, ids, weight_bytes in (
                ('full', pool, all_ids, unit*len(pool)),
                ('shared', shared, all_ids, info['parameter_bytes']),
                ('recovery', recovery, selected, unit*len(selected)),
                ('random', [pool[i] for i in random_ids], random_ids, unit*len(random_ids))):
            arms[name] = dict(weight_bytes=weight_bytes, ids=ids, scores=examine(nets, ids, checks))
        require(arms['recovery']['weight_bytes'] == arms['random']['weight_bytes'] <=
                arms['shared']['weight_bytes'], 'budget drift')
        require(original_states == [m.state() for m in models], 'parent drift')
        for event in events:
            for field in ('before', 'after'):
                event[field] = compress(event[field])
        costs['experiment'] = perf_counter()-start
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=lessons, schedule=SCHEDULE, events=events,
                sharing=info, before_rollback=compress(after),
                after_rollback=compress(observations(recovery, records)),
                recovery_ids=selected, cold_archive_bytes=unit*len(pool), arms=arms), costs


def contrasts(rows):
    def score(row, arm):
        return sum(row['arms'][arm]['scores'][w+'/separate']['hits'] for w in ('floor', 'mirror'))
    return {f'recovery-{arm}': compare(rows, lambda r: score(r, 'recovery')-score(r, arm))
            for arm in ('random', 'shared', 'full')}


if __name__ == '__main__':
    main(run, contrasts)
