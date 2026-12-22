"""A longer continuing course, tested after a gap with all teachers recoverable."""
from random import Random
from time import perf_counter

import numpy as np

from experience11u import size
from host11w import bank
from lineage11w import compare, digest, main, memory_kib, protected, require
from trial_dream11v import WORLDS, draw, exams, phase, restore, save
from vibeweights.consolidation11u import attach
from vibeweights.context11u import Context
from vibeweights.dream11v import learn_student, paired
from vibeweights.sharing11w import pack, routes

OMIT = (3, 12, 25)


def curriculum(seed):
    rng = Random(f'w/{seed}/order')
    counts = [6, 7, 9, 10]
    rng.shuffle(counts)
    names = [w for w, count in zip(WORLDS, counts) for _ in range(count)]
    rng.shuffle(names)
    gap = ['plus', 'classic']*4
    rng.shuffle(gap)
    reserved, episodes = set(), []
    for j, w in enumerate(names+gap):
        key = f'w/{seed}/class/{j}'
        episodes.append((w, draw(key, w, 'train', 224, reserved),
                         draw(key+'/guard', w, 'probe', 32, reserved)))
    return episodes, reserved


def develop(seed, parent, norm, course, identity, *, start=None, omit=(), stop=None):
    if start:
        first, pool, active, student, records, events, used, _ = restore(
            identity, start, min(omit) if omit else None)
    else:
        first, pool, active = 0, {-1: parent}, [-1]
        student = Context(attach(parent, seed))
        records, events, used = [], [], set()
    episodes, reserved = course
    end = len(episodes) if stop is None else stop
    for j in range(first, end):
        if j in omit:
            continue
        model, record, event, _ = phase(seed, j, episodes[j], pool, active, norm, reserved, used)
        pool[j] = model
        if event['admitted']:
            active.append(j)
        events.append(event)
        records.append(record)
        learn_student(student, records, len(records)-1, 'dream')
    if stop is not None:
        return save(identity, end, pool, active, student, records, events, used, None)
    require(len(used) == 48*len(records) and student.step == 10*len(records), 'lesson drift')
    return list(pool.values()), records, events, active, student


def verify(args, original):
    def equal(left, right):
        return (left[2:4] == right[2:4] and left[4].state() == right[4].state() and
                all(x.state() == y.state() for x, y in zip(left[0], right[0], strict=True)))
    checkpoint = develop(*args, stop=2)
    require(equal(original, develop(*args, start=checkpoint)), 'restart drift')
    revised = develop(*args, start=checkpoint, omit=OMIT)
    fresh = develop(*args, omit=OMIT)
    require(equal(revised, fresh) and revised[4].state() != original[4].state(), 'retraction drift')
    require(pack(*revised[:2])[1] == pack(*fresh[:2])[1], 'sharing drift')
    old = original[2]
    return dict(restart=True, withdrawal=True, removed=OMIT,
                changed_questions=sum(e['receipt'] != old[e['j']]['receipt'] for e in revised[2]),
                changed_routes=sum(e['parent'] != old[e['j']]['parent'] for e in revised[2]),
                changed_admissions=sum(e['admitted'] != old[e['j']]['admitted'] for e in revised[2]))


def examine(pool, ids, checks, schedule, records):
    selected = routes(pool, [dict(cue=cue) for _, cue, _ in checks])
    scores = {}
    for (world, _, tests), j in zip(checks, selected):
        idx = ids[j]
        for kind, (x, y) in tests.items():
            if kind != 'wording':
                scores[world+'/'+kind] = paired(pool[j].predict(x), y)
        if world in WORLDS:
            scores['choice/'+world] = np.array([idx > 0 and schedule[idx-1] == world])
    # Recall of the actual first four examples per lesson, using the original
    # lesson cue to choose an expert. No examination feedback enters training.
    picked = routes(pool, records)
    for w in WORLDS:
        answers = []
        for i, j in enumerate(picked):
            if schedule[i] == w:
                x, y = records[i]['lessons'][0]
                answers.extend(((pool[j].predict(x[:4]) >= .5) == y[:4]).all(axis=1))
        scores['recall/'+w] = np.array(answers)
    return [ids[i] for i in selected], scores


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        course = curriculum(seed)
        schedule = [w for w, _, _ in course[0]]
        args = seed, models[-1], norm, course, digest([proof['parent'], seed, lessons, course[0]])
        t = perf_counter()
        original = develop(*args)
        costs['learning'] = perf_counter()-t
        pool, records, events, active, student = original
        snapshots = [m.state() for m in pool]
        proof.update(verify(args, original))
        t = perf_counter()
        shared, info = pack(pool, records)
        costs['packing'] = perf_counter()-t
        unit = size(pool[0])
        capacity = info['parameter_bytes']//unit
        indices = list(range(len(pool)))
        lottery = sorted(Random(f'w/{seed}/lottery').sample(indices, capacity))
        checks = list(exams('w/'+str(seed), norm, live.pupil.meanings))
        arms = {}
        for mode, archive, ids in [('full', pool, indices), ('shared', shared, indices),
                                   ('random', pool, lottery), ('last', pool, [len(pool)-1])]:
            t = perf_counter()
            choices, scores = examine([archive[i] for i in ids], ids, checks, schedule, records)
            costs[mode] = perf_counter()-t
            if mode == 'full':
                reference = scores
            result = {k: dict(hits=int(v.sum()), n=len(v),
                             lost=int((reference[k] & ~v).sum()), gained=int((v & ~reference[k]).sum()))
                      for k, v in scores.items()}
            arms[mode] = dict(choices=choices, scores=result, reads=len(ids)*(len(checks)+len(records)),
                              weight_bytes=info['parameter_bytes'] if mode == 'shared' else unit*len(ids))
        t = perf_counter()
        require(snapshots == [m.state() for m in pool] and
                before == [m.state() for m in models], 'parent drift')
        # Exercise the cold rollback from the archived weights and optimizer states.
        rolled = [type(m).restore(s) for m, s in zip(pool, snapshots)]
        require(all(m.state() == s for m, s in zip(rolled, snapshots)), 'archive recovery')
        costs['rollback'] = perf_counter()-t
        require(not any(np.shares_memory(m.params['w2'], x.params['w2'])
                        for m in shared for x in pool), 'shared writes')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, schedule=schedule, active=active,
                updates=sum(m.step for m in pool[1:]), student_updates=student.step,
                receipt=digest(events), packing=info, arms=arms), costs


def contrasts(rows):
    def hits(r, k):
        return sum(r['arms'][k]['scores'][w+'/separate']['hits'] for w in ('floor', 'mirror'))
    return {'shared-'+k: compare(rows, lambda r: hits(r, 'shared')-hits(r, k))
            for k in ('full', 'random', 'last')}


if __name__ == '__main__':
    main(run, contrasts)
