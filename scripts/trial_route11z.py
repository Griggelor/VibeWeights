"""A single evolving repertoire, anonymous online scoring and isolated host diagnostics."""
import json
from random import Random
from time import perf_counter
import numpy as np

from lineage11z import compare, digest, encode, main, memory_kib, protected, require
from trial_collision11y import twins, labels, SHIFT
from trial_method11w import prepare, train, sample
from vibeweights.course11y import Student
from vibeweights.routing11z import Scorer, describe, drill, first_questions, follow_up, pick

MODES = ('diagnose', 'none', 'route', 'apply', 'joint', 'cyclic', 'late')
ACTIONS = ('reuse', 'output', 'combine', 'bridge', 'private', 'expert')
CHOICES = ('neural', 'brier', 'previous', 'margin', 'tentative')
FIELDS = ('chosen', 'action', 'tried', 'abstain', 'hits', 'transfer', 'changed', 'paid')


def curriculum(seed):
    middle = ['raised']*16 + ['reverse']*14 + ['double']*12 + ['anchor']*10 + ['bounce']*8 + ['cap']*4
    Random(f'z/course/{seed}').shuffle(middle)
    return ['floor', 'mirror']*4 + middle + ['mirror', 'floor']*4


def materials(seed):
    lessons = []
    for j, w in enumerate(curriculum(seed)):
        key = f'z/course/{seed}/{j}/'
        pool = twins(key+'cue', 'stream', 48, 6)
        np.random.default_rng([seed, j]).shuffle(pool)
        learn = twins(key+'train', 'train', 64, 6)
        guard = twins(key+'guard', 'probe', 32, 6)
        # Separate probe cases supply the post-choice targets. No exact duplicate guard.
        reserved = set(map(tuple, guard))
        feed = np.asarray([a for a in sample(key+'feed', 'probe', 96) if a not in reserved][:24])
        require(len(feed) == 24, 'incomplete feedback')
        x = np.asarray(sample(key+'test', 'shift', 32))
        shifted = x+np.where(np.arange(len(x))[:, None] % 2, 15, -15)*SHIFT
        panel = np.asarray(sample(f'z/return/{seed}/{w}', 'boundary', 32))
        exam = np.vstack((x, shifted, panel))
        lessons.append((w, pool, learn, guard, feed, exam, labels(exam, w)))
    return lessons


def mask(bits):
    return np.packbits(bits).tobytes().hex()


def correct(p, gate, y):
    return ((p >= .5) == y[:, :1]) & (gate[:, None] == y[:, 1:2])


def examine(student, exam, y):
    return correct(student.predict(exam), student.base.auxiliary(exam)[:, 0] >= 0, y)


def decisions(student, router, pool, j, w, trust):
    # The host provides answers only after each request. The scorer sees no law or seed.
    p = student.predict(pool)
    ids = first_questions(p)
    seal = digest([j, ids, (p[ids] >= .5).tolist()])
    y = labels(pool[ids], w)[:, 0]
    early = describe(p[ids], y)
    tentative, extra = follow_up(p, ids, router.score(early) if trust else early[:, 0])
    seal = digest([seal, y.tolist(), tentative, extra, (p[extra] >= .5).tolist()])
    ids += extra
    y = np.concatenate((y, labels(pool[extra], w)[:, 0]))
    cue = pool[ids]
    h = student.base._forward(cue)[1]
    near = np.max(np.abs(h[:, None]-h[None, :]), axis=2) < 1.e-9
    conflict = bool((near & (y[:, None] != y[None, :])).any())
    return tentative, cue, y, p[ids], conflict, digest([seal, y.tolist()])


def replay(student, router, data, history, jobs):
    for k, op in jobs:
        r = history[k]
        if op == 'route':
            router.teach(np.asarray(r['features']), r['target'])
        else:
            student.rehearse(data[r['j']][4], np.asarray(r['answers']), r['route'])


def course(seed, base, data, identity, mode, policy='neural', *, plan=None, checkpoint=None, stop=None, omit=None):
    require(policy in ('neural', 'brier', 'guard'), 'unknown routing policy')
    origin = [identity, mode, plan, policy]
    if checkpoint is None:
        student, router = Student(base), Scorer(seed)
        start, previous = 0, 0
        events, history, jobs, receipts, returns, past = [], [], [], [], [], {}
        scores = {k: [0, 0] for k in CHOICES}
    else:
        body, seal = checkpoint
        require(digest(body) == seal, 'damaged course')
        (prior, start, paths, rank, previous, events, history, jobs,
         receipts, returns, past, scores) = json.loads(body)
        require(origin == prior and (omit is None or start <= omit), 'wrong source window')
        student, router = Student(base, paths), Scorer(seed, rank)
    balance = sum(r['advantage'] for r in history)
    for j in range(start, stop if stop is not None else len(data)):
        if j != omit:
            w, pool, learn, guard, feed, exam, ytest = data[j]
            trust = policy == 'neural' or (policy == 'guard' and balance > 0)
            tentative, cue, y, p, conflict, receipt = decisions(student, router, pool, j, w, trust)
            before = describe(p, y)
            pre = int(np.argmin(router.score(before) if trust else before[:, 0]))
            # The fixed panel is available to this examiner only. Test return before buying.
            if mode == 'diagnose' and w in past:
                old, prior_mask = past[w]
                bits = examine(student, exam[64:], ytest[64:])
                oracle = int(np.argmax(bits.sum(axis=0)))
                returns.append([j, old, pre, oracle, prior_mask, mask(bits[:, old]),
                                mask(bits[:, pre]), mask(bits[:, oracle])])
            pay = bool(plan[j]) if plan is not None else bool(before[:, 1].min() >= .25)
            action, tried = 'reuse', 0
            if pay:
                options = student.lib.proposals(learn, labels(learn, w), [seed, j], 'ladder', conflict)
                offered = student.offer(guard, options)
                receipt = digest([receipt, (offered >= .5).tolist()])
                answers = labels(guard, w)[:, 0]
                _, action = student.select(offered, answers, options)
                tried = len(options)
                receipt = digest([receipt, answers.tolist()])
                p = student.predict(cue)
            desc = describe(p, y)
            learned = int(np.argmin(router.score(desc)))
            raw = int(np.argmin(desc[:, 0]))
            index = learned if trust else raw
            routes = (index, raw, previous, pick(desc[:, 0], previous), tentative)
            abstain = int(desc[:, 1].min() >= .25)
            final = examine(student, exam, ytest)
            counts = final[:64].reshape(2, 32, -1).sum(axis=1)
            for name, ix in zip(CHOICES, routes):
                for k in (0, 1):
                    scores[name][k] += int(counts[k, ix])
            past[w] = [index, mask(final[64:, index])]
            events.append([index, ACTIONS.index(action), tried, abstain, int(counts[0, index]),
                           int(counts[1, index]), int(index != tentative), int(pay)])
            # Post-choice feedback is the only wake teacher of the router.
            pnext = student.predict(feed)
            receipt = digest([receipt, routes, (pnext >= .5).tolist()])
            observed = labels(feed, w)[:, 0]
            target = ((pnext >= .5) != observed[:, None]).mean(axis=0)
            advantage = int(round(24*(target[raw]-target[learned])))
            balance += advantage
            router.teach(desc, target)
            best = int(np.argmin(target))
            history.append(dict(j=j, features=desc.tolist(), target=target.tolist(), visits=0, advantage=advantage,
                                trusted=trust, different=learned != raw,
                                route=best, answers=observed.tolist(), chosen=index,
                                loss=float(target[index]), best=float(target[best])))
            receipts.append([digest(cue.tolist()), digest([receipt, observed.tolist()])])
            previous = index
        actions = drill(mode, j, history, len(jobs))
        replay(student, router, data, history, actions)
        jobs.extend([[j, history[k]['j'], op] for k, op in actions])
    if stop is not None:
        body = encode([origin, stop, student.state(), router.state(), previous, events, history,
                       jobs, receipts, returns, past, scores])
        return body, digest(body)
    require(len(jobs) == (0 if mode == 'none' else 80) and
            all(source <= j and source != omit for j, source, op in jobs), 'drill drift')
    # Recall the actually confirmed feedback, using the original route of each lesson.
    feedback = np.vstack([data[r['j']][4] for r in history])
    predictions = student.predict(feedback)
    ix = np.repeat([r['chosen'] for r in history], 24)
    taught = int(((predictions[np.arange(len(ix)), ix] >= .5) ==
                  np.concatenate([r['answers'] for r in history])).sum())
    size = student.lib.bytes()+student.offsets.nbytes+router.w.nbytes+router.b.nbytes+router.v.nbytes
    result = dict(scores=scores, events=events, taught=taught, paths=len(student.lib.paths),
                  weight_bytes=size, route_steps=sum(op == 'route' for j, k, op in jobs),
                  steps=len(jobs), receipt=digest(receipts), practice=digest(jobs))
    if policy != 'neural':
        result.update(trust=sum(r['trusted'] for r in history),
                      deviations=sum(r['different'] and r['trusted'] for r in history), balance=balance)
    if mode == 'diagnose':
        result.update(returns=returns, jobs=jobs)
    return result, student.state(), router.state(), receipts


def verify(args, reference):
    events = reference[0]['events']
    first = next(i for i, e in enumerate(events) if e[1])
    checkpoint = course(*args, stop=40)
    require(reference == course(*args, checkpoint=checkpoint), 'restart mismatch')
    saved = course(*args, stop=first)
    revised = course(*args, checkpoint=saved, omit=first)
    fresh = course(*args, omit=first)
    require(revised == fresh and revised[1] != reference[1] and
            revised[2] != reference[2], 'withdrawal mismatch')
    def changes(a, b):
        return sum(x != y for x, y in zip(a[first+1:], b[first:], strict=True))
    return dict(restart=True, withdrawal=True, removed=first, changed_router=True, changed_paths=True,
                changed_receipts=changes(reference[3], revised[3]),
                changed_questions=changes([x[0] for x in reference[3]], [x[0] for x in revised[3]]),
                changed_purchases=changes([e[7] for e in events], [e[7] for e in revised[0]['events']]))


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        args = seed, base, materials(seed), digest([seed, before, proof['parent'], curriculum(seed)])
        plan, arms = None, {}
        for mode in MODES:
            t = perf_counter()
            result = course(*args, mode, plan=plan)
            costs[mode] = perf_counter()-t
            arms[mode] = result[0]
            if mode == 'diagnose':
                proof.update(verify((*args, mode), result))
                plan = [e[-1] for e in result[0]['events']]
            else:
                require(plan == [e[-1] for e in result[0]['events']], 'unequal teaching')
        require(before == base.state(), 'prior changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, schedule=curriculum(seed), proof=proof, arms=arms), costs


def contrasts(rows):
    def score(row, mode, policy, i):
        return row['arms'][mode]['scores'][policy][i]
    out = {}
    for i, key in enumerate(('ordinary', 'transfer')):
        for mode, policy in ([('diagnose', p) for p in CHOICES[1:]]+[(m, 'neural') for m in MODES[1:]]):
            out[f'{mode}/{policy}/{key}'] = compare(rows, lambda r:
                score(r, 'diagnose', 'neural', i)-score(r, mode, policy, i))
    return out


if __name__ == '__main__':
    main(run, contrasts)
