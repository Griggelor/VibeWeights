"""One private student per arm. The host owns the hidden lesson order and exams."""
from random import Random
from time import perf_counter
import json
import numpy as np
from lineage11y import compare, digest, encode, main, memory_kib, protected, require
from trial_collision11y import twins, labels, SHIFT
from trial_method11w import prepare, train, sample
from vibeweights.features11y import collisions
from vibeweights.course11y import Student, allocation
from vibeweights.inquiry11y import choose, questions

WORLDS = ('floor', 'mirror', 'raised', 'reverse', 'double', 'anchor', 'bounce')
MODES = ('adaptive', 'early', 'cyclic', 'late', 'output', 'expert', 'combine', 'all')
ACTIONS = ('reuse', 'output', 'combine', 'bridge', 'private', 'expert')
COLUMNS = 'initial chosen action proposals drills hits transfer conflict alarm paid'.split()


def curriculum(seed):
    rng = Random(f'y/order/{seed}')
    middle = [w for _ in range(8) for w in rng.sample(WORLDS[2:], 5)]
    return list(WORLDS[:2])*2 + middle + list(WORLDS[:2])*2


def materials(seed):
    # The examiner keeps all labels behind the teacher functions below.
    course = []
    for j, world in enumerate(curriculum(seed)):
        key = f'y/course/{seed}/{j}/'
        pool = twins(key+'request', 'stream', 64, 6)
        np.random.default_rng([seed, j]).shuffle(pool)
        course.append((world, pool, twins(key+'study', 'train', 64, 6),
                       twins(key+'guard', 'probe', 32, 6),
                       np.asarray(sample(key+'test', 'shift', 64))))
    return course


def ask(student, pool, seed, j, random_pairs=False):
    # Four separation questions, four coverage questions and two collision pairs.
    p = student.predict(pool)
    h = student.base._forward(pool)[1]
    rng = np.random.default_rng([seed, j, 127]) if random_pairs else None
    ids = collisions(h, pool, 2, rng)
    for mode in ('distance', 'probe'):
        rest = np.delete(np.arange(len(pool)), ids)
        selected, _, _ = questions(pool[rest], lambda x: p[rest], [seed, j], mode, 4)
        ids.extend(rest[selected].tolist())
    hx = h[ids[:4]]
    near = np.max(abs(hx[::2]-hx[1::2]), axis=1) < 1.e-9
    return ids, p[ids], near


def score(student, x, w, index):
    y = labels(x, w)
    p = student.predict(x)[:, index] >= .5
    gate = student.base.auxiliary(x)[:, 0] >= 0
    return int(((p == y[:, 0]) & (gate == y[:, 1])).sum())


def return_exam(student, seed):
    # Identical probes before and after the long subject gap, never used for teaching.
    totals = [0, 0]
    for i, w in enumerate(WORLDS[:2]):
        key = f'y/return/{seed}/{w}/'
        pool = twins(key+'cue', 'stream', 64, 6)
        ids, p, _ = ask(student, pool, seed, 60+i)
        chosen, _ = choose(p, labels(pool[ids], w)[:, 0])
        x = np.asarray(sample(key+'test', 'boundary', 64))
        totals[i] = score(student, x, w, chosen)
    return totals


def course(seed, base, data, identity, mode, plan=None, checkpoint=None, stop=None, omit=None,
           intervention=None):
    require(intervention in (None, "mute", "random", "quiet"), "unknown intervention")
    timing = mode if mode in MODES[:4] else 'adaptive'
    growth = mode if mode in MODES[4:] else 'ladder'
    origin = [identity, mode, plan, intervention]
    if checkpoint is None:
        student = Student(base)
        begin, left, cursor = 0, 48, 0
        events, records, errors, replay, receipts, exams = [], [], [], [], [], {}
    else:
        body, seal = checkpoint
        require(digest(body) == seal, 'damaged course')
        (prior, begin, state, left, cursor, events, records,
         errors, replay, receipts, exams) = json.loads(body)
        require(prior == origin and (omit is None or begin <= omit), 'stale course')
        student = Student(base, state)
    for j in range(begin, stop if stop is not None else len(data)):
        w, pool, learn, guard, exam = data[j]
        n = allocation(timing, j, left, errors)
        if j != omit:
            ids, p, near = ask(student, pool, seed, j, intervention == "random")
            registered = digest([j, ids, (p >= .5).tolist()])
            y = labels(pool[ids], w)[:, 0]
            idx, gap = choose(p, y)
            conflict = bool((near & (y[:4:2] != y[1:4:2])).any())
            pay = bool(plan[j]) if plan is not None else gap
            initial, options, action = idx, [], 'reuse'
            if pay:
                options = student.lib.proposals(learn, labels(learn, w), [seed, j], growth,
                                                 conflict and intervention != "mute")
                offered = student.offer(guard, options)
                registered = digest([registered, (offered >= .5).tolist()])
                answers = labels(guard, w)[:, 0]
                idx, action = student.select(offered, answers, options)
                registered = digest([registered, answers.tolist()])
            receipts.append(digest([registered, y.tolist()]))
            records.append([j, ids, y.tolist(), idx])
            errors.append(float(np.min(((p >= .5) != y[:, None]).mean(axis=0))))
        if not records:
            n = 0
        for _ in range(n):
            earlier, ids0, y0, path = records[cursor % len(records)]
            if intervention != "quiet":
                student.rehearse(data[earlier][1][ids0], np.asarray(y0), path)
            cursor = (cursor+1) % len(records)
            replay.append(earlier)
        left -= n
        if j != omit:
            shifted = exam + np.where(np.arange(len(exam))[:, None] % 2, 15, -15)*SHIFT
            events.append([initial, idx, ACTIONS.index(action), len(options), n,
                           score(student, exam, w, idx), score(student, shifted, w, idx),
                           int(conflict), int(gap), int(pay)])
        if j in (3, 43, 47):
            exams[str(j)] = return_exam(student, seed)
    if stop is not None:
        body = encode([origin, stop, student.state(), left, cursor, events,
                       records, errors, replay, receipts, exams])
        return body, digest(body)
    require(left == 0 and len(replay) == 48 and omit not in replay, 'budget or withdrawal drift')
    # Recall the actually answered questions, keeping their original path fixed.
    taught = sum(score(student, data[i][1][indices], data[i][0], path)
                 for i, indices, _, path in records)
    result = dict(events=events, return_exams=exams, taught=taught, replay=replay,
                  receipt=digest(receipts), paths=len(student.lib.paths),
                  weight_bytes=student.lib.bytes()+student.offsets.nbytes)
    return result, student.state(), receipts


def verify(args, reference):
    events = reference[0]['events']
    expanded = [j for j, e in enumerate(events) if e[2]]
    require(expanded, 'no growth to retract')
    removed = expanded[0]
    late = course(*args, stop=24)
    require(course(*args, checkpoint=late) == reference, 'restart drift')
    early = course(*args, stop=removed)
    revised = course(*args, checkpoint=early, omit=removed)
    fresh = course(*args, omit=removed)
    require(revised == fresh and revised[1] != reference[1], 'withdrawal drift')
    def compare_later(old, new):
        return sum(a != b for a, b in zip(old[removed+1:], new[removed:], strict=True))
    return dict(restart=True, withdrawal=True, removed=removed, changed_weights=True,
                changed_receipts=compare_later(reference[2], revised[2]),
                changed_actions=compare_later([e[2] for e in events], [e[2] for e in revised[0]['events']]))


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        data = materials(seed)
        identity = digest([seed, proof['parent'], before, curriculum(seed)])
        args = seed, base, data, identity
        arms, plan = {}, None
        for mode in MODES:
            start = perf_counter()
            result = course(*args, mode, plan)
            costs[mode] = perf_counter()-start
            arms[mode] = result[0]
            if mode == 'adaptive':
                plan = [e[-1] for e in result[0]['events']]
                proof.update(verify((*args, mode), result))
        require(base.state() == before, 'parent drift')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, schedule=curriculum(seed), arms=arms), costs


def contrasts(rows):
    def total(r, arm, col):
        return sum(e[col] for e in r['arms'][arm]['events'])
    return {f'adaptive-{m}-{COLUMNS[k]}': compare(rows, lambda r:
            total(r, 'adaptive', k)-total(r, m, k)) for m in MODES[1:] for k in (5, 6)}


if __name__ == '__main__':
    main(run, contrasts)
