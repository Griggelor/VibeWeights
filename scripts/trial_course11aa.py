"""One private growing learner. The examiner alone has access to the law and tests."""
from collections import Counter
import json
from random import Random
from time import perf_counter
import numpy as np
from lineage11aa import main, protected, digest, encode, compare, require, memory_kib
from trial_method11w import prepare, train, sample
from trial_collision11y import labels, SHIFT
from vibeweights.composition11aa import METHODS, proposals, forward, initial, evaluate, bytes_used
from vibeweights.context11aa import Memory, challenge

# Eight old lessons and 96 intervening lessons, then a return to the initial two.
MIDDLE = ['reverse', 'anchor', 'raised', 'double', 'match', 'switch', 'agree', 'window']
SLOTS = set(range(8, 16)) | set(range(20, 104, 8))
VARIANTS = {'open': METHODS, 'frozen': METHODS, 'one': ('single',), 'nets': ('short', 'long', 'expert')}
POLICIES = ('memory', 'brier', 'neural', 'hybrid', 'random', 'fresh')


def schedule(seed):
    middle = [w for w, count in zip(MIDDLE, (18, 14, 12, 8, 14, 10, 7, 5)) for _ in range(count)]
    Random(f'aa/{seed}').shuffle(middle)
    return ['floor', 'mirror']*4 + MIDDLE + middle + ['mirror', 'floor']*4


def target(x, w):
    def answer(k):
        return labels(x[:, :7].astype(int), k)[:, 0]
    a, b = x[:, -2:].T
    if w == 'match':
        return (answer('reverse') == (a > b)).astype(int)
    if w == 'switch':
        return np.where(a > 0, answer('anchor'), answer('raised'))
    if w == 'agree':
        return (answer('reverse') == answer('anchor')).astype(int)
    if w == 'window':
        return (answer('mirror') == (abs(a) < .7)).astype(int)
    return answer(w)


def materials(seed, base):
    rng = np.random.default_rng([seed, 116])
    def rows(key, split, n):
        return np.column_stack((sample(key, split, n), rng.normal(size=(n, 2))))
    anchors = rows(f'aa/{seed}/fixed', 'stream', 8)
    for j, w in enumerate(schedule(seed)):
        key = f'aa/{seed}/{j}/'
        test = rows(key+'test', 'shift', 32)
        transfer = test.copy()
        transfer[:, :7] += np.where(np.arange(32)[:, None] % 2, 15, -15)*SHIFT
        transfer[:, -2:] *= 1.8
        data = [anchors, rows(key+'fresh', 'stream', 8), rows(key+'ask', 'stream', 64),
                rows(key+'observed', 'probe', 24), test, transfer]
        if j in SLOTS:
            data.extend([rows(key+'study', 'train', 192), rows(key+'validate', 'probe', 64)])
        x = np.vstack(data)
        require(len(np.unique(x, axis=0)) == len(x), 'overlapping cases')
        yield j, (initial(base, x), x, target(x, w))


def grow(seed, j, paths, data, arm):
    modes = VARIANTS[arm]
    s0, x, y = data
    s, p = forward(s0, x, paths)
    if arm == 'frozen':
        s = s0  # Keep new routes accessible, withhold them only as building blocks.
    event = None
    if j in SLOTS:
        fit, valid = slice(168, 360), slice(360, 424)
        options = proposals(s[fit], x[fit], y[fit], [seed, j], modes)
        offers = np.column_stack([evaluate(c, s, x) for c in options])
        error = ((offers[valid]-y[valid, None])**2).mean(axis=0)
        existing = ((p[valid]-y[valid, None])**2).mean(axis=0)
        best = int(error.round(12).argmin())
        add = error[best]+.005 < existing.min()
        path = options[best]
        # Only now measure one candidate per family on the host's unseen cases.
        hits = {}
        for kind in modes:
            ids = [k for k, v in enumerate(options) if v['kind'] == kind]
            k = ids[int(error[ids].round(12).argmin())]
            hit = (offers[104:168, k] >= .5) == y[104:168]
            hits[kind] = hit.reshape(2, 32).sum(axis=1).tolist()
        event = dict(j=j, tried=len(options), width=s.shape[1], winner=path['kind'],
                     added=bool(add), inputs=path['ids'] if path['kind'] in METHODS[:2] else [],
                     candidate=hits)
        if add:
            paths.append(path)
            p = np.column_stack((p, offers[:, best]))
    return (p[:168], y[:168]), event


def build(seed, data, arm, *, stop=112, saved=None, omit=None):
    if saved is not None:
        body, seal = saved
        require(digest(body) == seal, 'damaged growth checkpoint')
        origin, start, paths = json.loads(body)
        require(origin == [seed, arm] and (omit is None or start <= omit), 'foreign history')
    else:
        paths, start = [], 0
    events, stream = [], {}
    for j in range(start, stop):
        if j == omit:
            continue
        stream[j], event = grow(seed, j, paths, data[j], arm)
        if event is not None:
            events.append(event)
    body = encode([[seed, arm], stop, paths])
    return stream, events, (body, digest(body)), bytes_used(paths)


def route(seed, stream, policy, *, practice='none', saved=None, stop=None):
    if saved is None:
        memory, events, jobs = Memory(seed), [], []
    else:
        body, seal = saved
        require(digest(body) == seal, 'damaged context checkpoint')
        origin, state, events, jobs = json.loads(body)
        require(origin == [seed, policy, practice], 'wrong context')
        memory = Memory(seed, state)
    kind = 'memory' if policy == 'random' else 'brier' if policy == 'fresh' else policy
    for j, (p, y) in stream.items():
        if j >= (112 if stop is None else stop):
            break
        q = memory.adjust(p)
        first = list(range(8, 16)) if policy == 'fresh' else list(range(8))
        cost = memory.choose(q[first], y[first], kind)
        if policy == 'random':
            extra = np.random.default_rng([seed, j, 119]).permutation(64)[:4].tolist()
        else:
            extra = challenge(q[16:80], cost)
        ids = first + [16+k for k in extra]
        index = int(memory.choose(q[ids], y[ids], kind).round(12).argmin())
        # No examination feedback is supplied to the student's state.
        good = (q[104:168] >= .5) == y[104:168, None]
        hits = good[:, index].reshape(2, 32).sum(axis=1).tolist()
        events.append([j, index, *hits, int(good[:32].sum(axis=0).max()), extra])
        memory.confirm(q[ids], y[ids], q[80:104], y[80:104], index)
        if practice != 'none':
            count = 4*int((j+1) % 4 == 0) if practice == 'batch' else 1
            for _ in range(count):
                k = len(jobs)
                if practice == 'hard':
                    visits = Counter(jobs)
                    k = max(range(len(memory.records)), key=lambda i:
                            memory.records[i]['loss'][memory.records[i]['chosen']]/(1+visits[i]))
                memory.practice(k, 'apply' if practice == 'apply' else 'choice')
                jobs.append(k)
    body = encode([[seed, policy, practice], memory.state(), events, jobs])
    result = dict(events=events, jobs=jobs, state=digest(memory.state()), state_bytes=len(encode(memory.state())))
    return result, (body, digest(body))


def recall(result, stream, checkpoint):
    state = json.loads(checkpoint[0])[1]
    offset = np.asarray(state['offset'])
    total = 0
    for j, index, *_ in result['events']:
        p, y = stream[j]
        total += int(((p[80:104, index]+offset[index] >= .5) == y[80:104]).sum())
    return total


def verify(seed, data, stock, primary):
    stream, events, saved, _ = stock
    first = next(e['j'] for e in events if e['added'])
    for cut, omit in ((56, None), (first, first)):
        prefix, _, snapshot, _ = build(seed, data, 'open', stop=cut)
        suffix, _, final, _ = build(seed, data, 'open', saved=snapshot, omit=omit)
        expected = stock if omit is None else build(seed, data, 'open', omit=omit)
        require(expected[2] == final, 'new paths differ')
        start = route(seed, prefix, 'memory')[1]
        new = route(seed, suffix, 'memory', saved=start)
        fresh = primary if omit is None else route(seed, expected[0], 'memory')
        require(new == fresh, 'memory replay drift')
    before, after = primary[0], new[0]
    require(final != saved and before['state'] != after['state'], 'no dependent change')
    old = {e[0]: e for e in before['events']}
    later = [e for e in after['events'] if e[0] > first]
    old_search = {e['j']: e for e in events}
    return dict(restart=True, withdrawal=True, removed=first,
                changed_questions=sum(e[-1] != old[e[0]][-1] for e in later),
                changed_searches=sum((e['winner'], e['inputs'], e['added']) !=
                    (old_search[e['j']]['winner'], old_search[e['j']]['inputs'], old_search[e['j']]['added'])
                    for e in expected[1] if e['j'] > first))


def score(result):
    return [sum(e[i] for e in result['events']) for i in (2, 3)]


def run(seed, folder):
    start = perf_counter()
    arms, costs = {}, {}
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        data = dict(materials(seed, base))
        for arm in VARIANTS:
            t = perf_counter()
            stock = build(seed, data, arm)
            costs[arm] = perf_counter()-t
            stream, events, saved, size = stock
            routes = {}
            for policy in POLICIES if arm == 'open' else ['memory']:
                result, snapshot = route(seed, stream, policy)
                if arm == 'open' and policy == 'memory':
                    proof.update(verify(seed, data, stock, (result, snapshot)))
                result['known'] = recall(result, stream, snapshot)
                routes[policy] = result
            arms[arm] = dict(search=events, paths=digest(saved[0]), weight_bytes=size, routes=routes)
        require(before == digest(base.state()), 'base changed')
    return dict(seed=seed, schedule=schedule(seed), arms=arms, proof=proof), dict(
        seconds=perf_counter()-start, peak_kib=memory_kib(), **costs)


def contrasts(rows):
    out = {}
    for arm, rule in [('open', m) for m in POLICIES[1:]]+[(a, 'memory') for a in VARIANTS if a != 'open']:
        for i, key in enumerate(('new', 'shift')):
            out[f'{arm}/{rule}/{key}'] = compare(rows, lambda r:
                score(r['arms']['open']['routes']['memory'])[i]-score(r['arms'][arm]['routes'][rule])[i])
    return out


if __name__ == '__main__':
    main(run, contrasts)
