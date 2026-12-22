"""Select, recall and revoke private experience along an uninterrupted course."""
from collections import Counter
import json
from time import perf_counter

import numpy as np

from experience11u import course, evaluate, judge, size
from host11s import clone
from host11u import bank
from lineage11u import compare, digest, encode, main, memory_kib, protected, require
from panels11s import teach
from vibeweights.course11r import Model
from vibeweights.retention11u import Archive, retrieve

POLICIES = {'adaptive': ('adaptive', 8), 'small': ('adaptive', 4),
            'open': ('adaptive', None), 'fixed': ('fixed', 8),
            'random': ('random', 8), 'all': ('all', None)}


def checkpoint(context, j, net, archive):
    payload = encode([context, j, net.state(), archive.state()])
    return payload, digest(payload)


def learn(seed, parent, train, origin, mode, start=None, stop=None, omit=None):
    context = [seed, origin, mode]
    if start:
        payload, ticket = start
        require(digest(payload) == ticket, 'damaged course')
        identity, begin, state, saved = json.loads(payload)
        require(identity == context and (omit is None or begin <= omit), 'stale course')
        net, archive = Model.restore(state), Archive.restore(saved)
    else:
        begin, net, archive = 0, clone(parent, reset=True), Archive(*POLICIES[mode])
    end = len(train) if stop is None else stop
    for j in range(begin, end):
        if j == omit:
            continue
        archive.consider(j, net, train[j], seed)
        for _ in range(2):
            teach(net, train[j], lr=.002, pair=0.)
    return net, archive, checkpoint(context, end, net, archive) if mode == 'adaptive' else None


def route(net, archive, stream, marks, probes, mode, start=None, stop=None):
    """Use cached label-free forecasts, charge only forecasts requested by the policy."""
    n = len(stream) if stop is None else stop
    keys = list(archive.entries)
    if mode == 'restricted':
        keys = keys[-2:]
    if mode in ('current', 'unpaid'):
        keys = []
    pool = {-1: net, **{k: archive.entries[k] for k in keys}}
    x = np.concatenate([r[0] for r in stream[:n]])
    forecasts = {k: m.predict(x) for k, m in pool.items()}
    active, begin, history, path = -1, 0, [], []
    if start:
        active, begin, history, path = json.loads(start)
        require(active in pool and begin <= n and len(path) == begin, 'wrong resume state')
    for j in range(begin, n):
        y = np.asarray(history)
        end = j*8
        votes = {k: v[end-len(y):end] for k, v in forecasts.items()}
        active, cost = retrieve(y, votes, active, pool, j, 2 if mode == 'search2' else None)
        path.append([active, cost])
        if mode != 'unpaid':
            history = (history+stream[j][1].tolist())[-64:]
    state = encode([active, n, history, path])
    if n < len(stream):
        return state, None
    results, stats, previous = [], Counter(harmful=0, lost=0, gained=0), -1
    for j, (key, cost) in enumerate(path):
        good, paired = judge(pool[key], stream[j], probes.get(j))
        results.append((good, paired))
        stats.update(search=cost, switches=int(previous != key), recalled=int(key != -1))
        if previous != key:
            other = judge(pool[previous], stream[j])[0]
            stats.update(harmful=int(good.sum() < other.sum()),
                         lost=int((other & ~good).sum()), gained=int((good & ~other).sum()))
        previous = key
    stats.update(evaluate(results, marks, probes))
    stats.update(stored=len(archive.entries), reads=len(keys), writes=len(archive.events),
                 admission=archive.evaluations, parameter_bytes=size(net),
                 archive_bytes=sum(size(m) for m in archive.entries.values()),
                 confirmations=0 if mode == 'unpaid' else 8*n, updates=0)
    return state, dict(stats, trace=digest(path))


def repeat(net, stream, marks, probes):
    learner = clone(net)
    results = []
    for j, xy in enumerate(stream):
        results.append(judge(learner, xy, probes.get(j)))
        for _ in range(2):
            teach(learner, xy, lr=.002, pair=0.)
    result = evaluate(results, marks, probes)
    return dict(result, parameter_bytes=size(net), archive_bytes=0, confirmations=8*len(stream),
                updates=2*len(stream), search=0, admission=0, stored=0, reads=0, writes=0)


def verify(args, exam, original, path):
    first = learn(*args, stop=4)[2]
    require(learn(*args, start=first)[2] == original, 'resume drift')
    net, archive, revised = learn(*args, start=first, omit=6)
    independent = learn(*args, omit=6)
    require(revised == independent[2] != original, 'stale archive')
    corrected = route(net, archive, *exam, 'adaptive')[0]
    require(corrected == route(*independent[:2], *exam, 'adaptive')[0], 'stale choices')
    changed = sum(a[0] != b[0] for a, b in zip(json.loads(corrected)[3], json.loads(path)[3]))
    return dict(restart=True, withdrawal=True, changed=changed,
                changed_admission=archive.events != json.loads(original[0])[3]['events'])


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        train, stream, marks, probes, receipts = course(seed, norm)
        origin = digest([proof['parent'], lessons, receipts])
        exam = stream, marks, probes
        for mode in POLICIES:
            t = perf_counter()
            args = seed, models[-1], train, origin, mode
            net, archive, final = learn(*args)
            path, result[mode] = route(net, archive, *exam, mode)
            costs[mode] = perf_counter()-t
            if mode == 'adaptive':
                expected = net.state()
                for variant in ('restricted', 'search2'):
                    result[variant] = route(net, archive, *exam, variant)[1]
                for variant in ('current', 'unpaid'):
                    result[variant] = route(net, Archive(), *exam, variant)[1]
                result['repeat'] = repeat(net, *exam)
                t = perf_counter()
                prefix = route(net, archive, *exam, mode, stop=37)[0]
                require(route(net, archive, *exam, mode, start=prefix)[0] == path, 'router drift')
                proof.update(verify(args, exam, final, path))
                costs['rebuild'] = perf_counter()-t
            require(net.state() == expected, 'course varied with storage')
        require(before == [m.state() for m in models], 'parent drift')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, receipts=receipts, proof=proof, arms=result), costs


def contrasts(rows):
    return {'adaptive-'+m: compare(rows, lambda r: r['arms']['adaptive']['hits']-r['arms'][m]['hits'])
            for m in rows[0]['arms'] if m != 'adaptive'}


if __name__ == '__main__':
    main(run, contrasts)
