"""Connected course. Hidden subjects only determine the teacher's observations."""
import json
from random import Random
from time import perf_counter
import numpy as np

from lineage11x import compare, digest, encode, main, memory_kib, protected, require
from tasks11r import _sample, partition
from trial_gap11x import answer
from trial_method11w import prepare, train, sample
from vibeweights.growth11x import Repertoire
from vibeweights.inquiry11x import choose, questions

WORLDS = ('floor', 'mirror', 'raised', 'reverse', 'double', 'bounce')
MODES = ('challenge', 'distance', 'always', 'fixed', 'static')


def curriculum(seed):
    schedule = []
    rng = Random(f'x/{seed}/syllabus')
    for _ in range(4):
        schedule.extend(rng.sample(WORLDS, len(WORLDS)))
    return schedule


def batch(key, w, split, n):
    x = sample(key, split, n)
    return np.asarray(x, float), np.asarray([answer(v, w, 0) for v in x])


def contrasts_panel(key, w):
    # One changed input must reverse the target of an active example.
    rng, seen, out = Random(key), set(), []
    for _ in range(250000):
        a = _sample(rng)
        if a[0] < a[1] or partition(a) != 'boundary':
            continue
        j = 4 if w in ('reverse', 'double') else 5
        values = list(range(1, 9) if j == 4 else range(3, 26))
        rng.shuffle(values)
        ya = answer(a, w, 0)
        for value in values:
            b = a[:j]+(value,)+a[j+1:]
            yb = answer(b, w, 0)
            if ya[0] != yb[0] and a not in seen and b not in seen and partition(b) == 'boundary':
                out.extend([(a, ya), (b, yb)])
                seen.update((a, b))
                break
        if len(out) == 64:
            return tuple(map(np.asarray, zip(*out)))
    raise RuntimeError('contrast budget exhausted')


def hits(rep, index, xy):
    x, y = xy
    p = rep.predict(x)[:, index] >= .5
    gate = rep.base.auxiliary(x)[:, 0] >= 0
    return (p == y[:, 0]) & (gate == y[:, 1])


def ask(rep, key, w, seed, mode):
    x = sample(key, 'stream', 128)
    ids, votes, _ = questions(np.asarray(x), rep.predict, seed, mode)
    registration = digest([key, ids, (votes[ids] >= .5).astype(int).tolist()])
    y = [answer(x[i], w, 0)[0] for i in ids]
    which, gap = choose(votes[ids], y)
    return which, gap, digest([registration, y])


def study(seed, base, schedule, mode, identity, *, checkpoint=None, omit=None, stop=None):
    if checkpoint:
        body, receipt = checkpoint
        require(digest(body) == receipt, 'damaged course')
        origin, begin, paths, events = json.loads(body)
        require(origin == [identity, mode] and (omit is None or begin <= omit), 'stale course')
        rep = Repertoire.restore(base, paths)
    else:
        rep, events, begin = Repertoire(base), [], 0
    policy = 'distance' if mode == 'distance' else 'challenge'
    for j in range(begin, len(schedule) if stop is None else stop):
        if j == omit:
            continue
        w, key = schedule[j], f'x/grow/{seed}/{j}'
        idx, gap, receipt = ask(rep, key+'/request', w, [seed, j], policy)
        pay = mode in ('fixed', 'always') or (mode != 'static' and gap)
        action, count = 'reuse', 0
        initial = idx
        if pay:
            train_x, train_y = batch(key+'/train', w, 'train', 128)
            options = rep.candidates(train_x, train_y, idx, [seed, j], mode == 'fixed')
            count = len(options)
            guard_x = sample(key+'/selection', 'probe', 64)
            forecasts = rep.offer(guard_x, options)
            registration = digest([receipt, (forecasts >= .5).astype(int).tolist()])
            guard_y = np.array([answer(x, w, 0)[0] for x in guard_x])
            idx, action = rep.admit(forecasts, guard_y, options, mode == 'fixed')
            receipt = digest([registration, guard_y.tolist()])
        test = batch(key+'/later', w, 'shift', 64)
        prior = int(hits(rep, initial, test).sum())
        events.append(dict(j=j, initial=initial, chosen=idx, gap=gap, action=action, paid=12+192*int(pay),
                           proposals=count, prior=prior, hits=int(hits(rep, idx, test).sum()),
                           receipt=receipt))
    if stop is not None:
        body = encode([[identity, mode], stop, rep.state(), events])
        return body, digest(body)
    return rep, events


def verify(args, rep, events):
    paid = [e['j'] for e in events if e['action'] != 'reuse']
    removed = paid[0] if paid else 0
    saved = study(*args, stop=removed)
    resumed, continued = study(*args, checkpoint=saved)
    require(resumed.state() == rep.state() and continued == events, 'growth restart drift')
    # Also restore after expansion, even if the earliest accepted lesson was first.
    late = study(*args, stop=12)
    restored, log = study(*args, checkpoint=late)
    require(restored.state() == rep.state() and log == events, 'expanded restart drift')
    revised, history = study(*args, checkpoint=saved, omit=removed)
    fresh, clean = study(*args, omit=removed)
    require(revised.state() == fresh.state() and history == clean, 'growth withdrawal drift')
    return dict(restart=True, withdrawal=True, removed=removed, removed_path=bool(paid),
                changed_weights=rep.state() != fresh.state(),
                changed_actions=sum(e['action'] != events[e['j']]['action'] for e in history),
                changed_receipts=sum(e['receipt'] != events[e['j']]['receipt'] for e in history))


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        schedule = curriculum(seed)
        identity = digest([seed, proof['parent'], schedule, before])
        learned, result = {}, {}
        for mode in MODES:
            t = perf_counter()
            args = seed, base, schedule, mode, identity
            rep, events = study(*args)
            costs[mode] = perf_counter()-t
            if mode == 'challenge':
                proof.update(verify(args, rep, events))
            learned[mode] = rep
            result[mode] = dict(events=events, parameters_bytes=rep.bytes(),
                                extra=len(rep.paths), exam={})
        for i, w in enumerate(WORLDS):
            key = f'x/grow/{seed}/final/{i}'
            checks = contrasts_panel(key, w)
            for m, rep in learned.items():
                policy = 'distance' if m == 'distance' else 'challenge'
                index, gap, _ = ask(rep, key+'/request', w, [seed, 25+i], policy)
                correct = hits(rep, index, checks).reshape(-1, 2).all(axis=1)
                result[m]['exam'][w] = dict(index=index, gap=gap, hits=int(correct.sum()),
                                             mask=np.packbits(correct).tobytes().hex())
        require(before == base.state(), 'original changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, schedule=schedule, arms=result), costs


def contrasts(rows):
    def score(row, mode):
        return sum(e['hits'] for e in row['arms'][mode]['events'])
    return {'challenge-'+k: compare(rows, lambda r: score(r, 'challenge')-score(r, k))
            for k in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
