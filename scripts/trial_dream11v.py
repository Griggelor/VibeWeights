"""Twenty-four wake/dream cycles. Only this host can reveal confirmations."""
import json
from random import Random
from time import perf_counter

import numpy as np

from experience11u import size
from host11s import batch, clone
from host11v import bank
from lineage11v import compare, digest, encode, main, memory_kib, protected, require
from panels11s import teach
from tasks11r import _sample, partition, pairs, truth as earlier
from tasks11s import truth
from tasks11u import panels
from vibeweights.consolidation11u import attach
from vibeweights.context11u import Context
from vibeweights.course11r import Model
from vibeweights.dream11v import admit, closest, guard, learn_student, paired, propose, verified

STUDENTS = ('dream', 'hard', 'random', 'repeat', 'rotate', 'wake')
WORLDS = ('classic', 'plus', 'floor', 'mirror')
CYCLES = 24


def outcome(x, world):
    return earlier(x, world) if world == 'plus' else truth(x, world)


def draw(key, world, split, count, reserve):
    rng = Random(key)
    examples = []
    for _ in range(500*count):
        x = _sample(rng)
        if partition(x) == split and x not in reserve:
            reserve.add(x)
            examples.append((x, outcome(x, world)))
            if len(examples) == count:
                return examples
    raise RuntimeError('missing lessons')


def curriculum(seed):
    rng = Random(f'v/{seed}/order')
    counts = [4, 5, 5, 6]
    rng.shuffle(counts)
    names = [w for w, n in zip(WORLDS, counts) for _ in range(n)]
    rng.shuffle(names)
    names += ['classic', 'plus']*2
    reserved, episodes = set(), []
    for j, w in enumerate(names):
        key = f'v/{seed}/day/{j}'
        rows = draw(key, w, 'train', 224, reserved)
        checks = draw(key+'/guard', w, 'probe', 32, reserved)
        episodes.append((w, rows, checks))
    return episodes, reserved


def pick(pool, cue):
    x, y = cue
    return min(pool, key=lambda i: float(np.mean((pool[i].predict(x)-y)**2)))


def phase(seed, j, episode, pool, active, norm, reserved, used):
    w, rows, checks = episode
    cue = batch(rows[:64], norm)
    root = pick({i: pool[i] for i in active}, cue)
    expert = clone(pool[root], reset=True)
    lessons = [batch(rows[k:k+32], norm) for k in range(64, 224, 32)]
    for _ in range(4):
        for xy in lessons:
            teach(expert, xy, lr=.002, pair=0.)
    # An error-biased memory seeds analogues. No world name reaches the proposer.
    x, y = batch(rows, norm)
    wrong = ((expert.predict(x) >= .5) != y).any(axis=1)
    memory = [r[0] for r in rows]+[r[0] for r, err in zip(rows, wrong) if err]
    voters = [expert]+[pool[i] for i in active]
    plan = propose(f'v/{seed}/dream/{j}', memory, lambda a: partition(a) == 'train'
                   and a not in reserved and a not in used, voters, norm)
    cases = [a for pair in plan['pairs'] for a in pair]
    require(len(set(cases)) == 48, 'duplicate offer')
    # The simulator supplies only the chosen answers, after the vote commitment.
    labels = verified(plan, [outcome(a, w) for a in cases])
    used.update(cases)
    all_x, all_y = batch(list(zip(cases, labels)), norm)
    dream, rare = (all_x[:32], all_y[:32]), (all_x[32:], all_y[32:])
    forecasts = plan['forecasts'].reshape(48, len(voters), 2)
    teacher = forecasts[:32, 0].copy()
    require(np.allclose(teacher, expert.predict(dream[0]), atol=1e-12, rtol=0), 'changed proposal')
    bits = forecasts >= .5
    unanimous = (bits == bits[:, :1]).all(axis=(1, 2))
    misses = (bits[:, 0] != labels).any(axis=1)
    for _ in range(4):
        teach(expert, dream, lr=.002, pair=0.)
    ordinary = batch(checks, norm)
    keep = admit(expert, pool[root], ordinary, rare)
    previous = list(pool.values())[1:]
    near, similarity = closest(previous, expert, cue[0]) if previous else (0, 1.)
    idx = len(previous)
    record = dict(cue=cue, lessons=lessons, teacher=teacher, dream=dream, rare=rare,
                  ordinary=ordinary, near=near,
                  other=Random(f'v/{seed}/other/{j}').randrange(idx) if idx else 0)
    event = dict(j=j, parent=root, admitted=keep, near=near, similarity=similarity,
                 consensus=int(unanimous.sum()), shared_errors=int((unanimous & misses).sum()),
                 attempts=plan['attempts'], reserved=plan['reserved'], voters=len(voters),
                 receipt=digest([plan['receipt'], labels.tolist()]))
    example = dict(case=[list(x) for x in cases[:2]], expected=bits[:2].astype(int).tolist(),
                   observed=labels[:2].tolist(), source='local-simulation-v1', world=w,
                   registered=plan['receipt'])
    return expert, record, event, example


def save(identity, end, pool, active, student, records, events, used, example):
    def plain(v):
        if isinstance(v, np.ndarray):
            return v.tolist()
        if isinstance(v, (tuple, list)):
            return [plain(x) for x in v]
        return v
    material = [{k: plain(v) for k, v in r.items()} for r in records]
    body = encode([identity, end, [[i, m.state()] for i, m in pool.items()], active,
                   student.state(), material, events, sorted(used), example])
    return body, digest(body)


def restore(identity, checkpoint, omit):
    body, signature = checkpoint
    require(digest(body) == signature, 'damaged dream')
    origin, begin, saved, active, state, records, events, used, example = json.loads(body)
    require(origin == identity and (omit is None or begin <= omit), 'wrong or stale dream')
    pool = {i: Model.restore(m) for i, m in saved}
    for r in records:
        for k in ('cue', 'dream', 'rare', 'ordinary'):
            r[k] = tuple(map(np.asarray, r[k]))
        r['teacher'] = np.asarray(r['teacher'])
        r['lessons'] = [tuple(map(np.asarray, xy)) for xy in r['lessons']]
    return begin, pool, active, Context.restore(state), records, events, set(map(tuple, used)), example


def develop(seed, parent, norm, course, identity, *, start=None, omit=None, stop=None):
    if start:
        begin, pool, active, student, records, events, used, example = restore(identity, start, omit)
    else:
        begin, pool, active, student = 0, {-1: parent}, [-1], Context(attach(parent, seed))
        records, events, used, example = [], [], set(), None
    episodes, reserved = course
    end = len(episodes) if stop is None else stop
    for j in range(begin, end):
        if j == omit:
            continue
        expert, record, event, sample = phase(seed, j, episodes[j], pool, active, norm, reserved, used)
        pool[j] = expert
        records.append(record)
        events.append(event)
        if event['admitted']:
            active.append(j)
        if example is None:
            example = sample
        learn_student(student, records, len(records)-1, 'dream')
    if stop is not None:
        return save(identity, end, pool, active, student, records, events, used, example)
    require(student.step == 10*len(events) and len(used) == 48*len(events), 'budget drift')
    return pool, active, student, records, events, example


def verify(args, original):
    def equal(a, b):
        return (a[1] == b[1] and a[4:] == b[4:] and a[2].state() == b[2].state()
                and a[0].keys() == b[0].keys() and all(
                    a[0][i].state() == b[0][i].state() for i in a[0]))
    first = develop(*args, stop=2)
    require(equal(original, develop(*args, start=first)), 'restart drift')
    revised = develop(*args, start=first, omit=3)
    require(equal(revised, develop(*args, omit=3)) and 3 not in revised[0]
            and revised[2].state() != original[2].state(), 'withdrawal drift')
    baseline = {e['j']: e for e in original[4]}
    return dict(restart=True, withdrawal=True,
                questions_changed=sum(e['receipt'] != baseline[e['j']]['receipt'] for e in revised[4]),
                admissions_changed=sum(e['admitted'] != baseline[e['j']]['admitted'] for e in revised[4]),
                routes_changed=sum(e['parent'] != baseline[e['j']]['parent'] for e in revised[4]))


def exams(seed, norm, meanings):
    for w in ('floor', 'mirror', 'reverse', 'classic', 'plus', 'bounce'):
        key = f'v/{seed}/final/{w}'
        cue = batch(draw(key+'/cue', w, 'stream', 64, set()), norm)
        checks = (panels(key, w, meanings, n=32) if w in ('floor', 'mirror', 'reverse')
                  else {'shift': pairs(key, w, 'shift', 32)})
        yield w, cue, {name: batch([a for p in panel for a in p], norm)
                       for name, panel in checks.items()}


def evaluate(seed, pool, active, students, checks):
    k, n = len(active)-1, len(pool)-1
    choices = dict(active=active, all=list(pool), last=[n-1], initial=[-1],
                   fixed=[-1]+[(i+1)*n//k-1 for i in range(k)],
                   lottery=[-1]+sorted(Random(f'v/{seed}/lottery').sample(range(n), k)))
    routes, scores = {}, {name: {} for name in [*choices, *students]}
    for w, cue, panels_for_world in checks:
        routes[w] = {m: pick({i: pool[i] for i in indices}, cue) for m, indices in choices.items()}
        for name, out in scores.items():
            net = students[name] if name in students else pool[routes[w][name]]
            out[w] = {}
            for task, (x, y) in panels_for_world.items():
                z = net.inputs(x, [cue])[0] if name in students else x
                out[w][task] = int(paired(net.predict(z), y).sum())
    return routes, scores


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        course = curriculum(seed)
        args = seed, models[-1], norm, course, digest([proof['parent'], lessons, seed, course[0]])
        t = perf_counter()
        original = develop(*args)
        costs['expansion_and_student'] = perf_counter()-t
        pool, active, student, records, events, example = original
        snapshots = [m.state() for m in pool.values()]
        proof.update(verify(args, original))
        students = dict(dream=student)
        for mode in STUDENTS[1:]:
            net = Context(attach(models[-1], seed))
            for j in range(len(records)):
                learn_student(net, records, j, mode)
            students[mode] = net
        gate = guard(student, list(pool.values())[1:], records)
        choice = 'dream' if gate['accepted'] else 'active'
        routes, scores = evaluate(seed, pool, active, students, exams(seed, norm, live.pupil.meanings))
        require(before == [m.state() for m in models] and
                snapshots == [m.state() for m in pool.values()], 'expert drift')
        costs['peak_kib'] = memory_kib()
        info = dict(schedule=[w for w, _, _ in course[0]], active=active,
                    parents=[e['parent'] for e in events], near=[e['near'] for e in events],
                    similarity=sum(e['similarity'] for e in events[1:])/(len(events)-1),
                    receipt=digest([e['receipt'] for e in events]), example=example,
                    totals={k: sum(e[k] for e in events) for k in
                            ('attempts', 'reserved', 'consensus', 'shared_errors', 'voters')},
                    confirmations=sum(len(rows)+len(checks)+48 for _, rows, checks in course[0]),
                    updates={k: m.step for k, m in students.items()}, expert_updates=sum(
                        m.step for i, m in pool.items() if i >= 0),
                    student_bytes=size(student), active_bytes=sum(size(pool[i]) for i in active),
                    archive_bytes=sum(map(size, pool.values())))
    return dict(seed=seed, lessons=lessons, proof=proof, course=info,
                routes=routes, scores=scores, gate=gate, choice=choice), costs


def contrasts(rows):
    def score(row, name):
        return sum(row['scores'][name][w]['separate'] for w in ('floor', 'mirror'))
    return {f'{a}-{b}': compare(rows, lambda r: score(r, a)-score(r, b))
            for a, controls in [('dream', (*STUDENTS[1:], 'active', 'initial')),
                                ('active', ('all', 'last', 'initial', 'fixed', 'lottery'))]
            for b in controls}


if __name__ == '__main__':
    main(run, contrasts)
