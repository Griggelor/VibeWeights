"""Additional transfer test on a new hidden stream, same training material."""
from copy import deepcopy
import json
from time import perf_counter

import numpy as np

from experience11u import course, evaluate, judge, size
from host11u import bank
from lineage11u import compare, digest, encode, main, memory_kib, protected, require
from trial_neural11u import exam, fit
from vibeweights.consolidation11u import attach, features
from vibeweights.context11u import Context


def study(seed, parent, train, origin, *, stop=None, start=None, omit=None):
    if start:
        body, receipt = start
        require(digest(body) == receipt, 'corrupt context')
        old, begin, state, saved = json.loads(body)
        require(old == origin and (omit is None or begin <= omit), 'stale context')
        net = Context.restore(state)
        journal = [(i, np.asarray(target)) for i, target in saved]
    else:
        begin, journal = 0, []
        net = Context(attach(parent, seed))
        x = train[0][0]
        require(np.array_equal(net.inputs(x, train[:1])[0], features(x, train[:1])),
                'encoder changed initialization')
    end = len(train) if stop is None else stop

    def inputs_for(index, cursor):
        history = [train[i] for i, _ in journal[max(0, cursor-2):cursor]]
        return train[index][0], history

    for j in range(begin, end):
        if j == omit:
            continue
        xy = inputs_for(j, len(journal))
        y = train[j][1]
        forecast = net.predict(net.inputs(*xy)[0])
        ok = ((forecast >= .5) == y).all(axis=1)
        target = y.astype(float)
        target[ok] = .8*y[ok]+.2*forecast[ok]
        for _ in range(2):
            net.train(xy, y, np.zeros_like(y), lr=.002)
        if journal:
            rng = np.random.default_rng([seed, j, 91])
            for pick in rng.integers(len(journal), size=2):
                k, labels = journal[pick]
                net.train(inputs_for(k, int(pick)), labels, np.zeros_like(labels), lr=.002)
        else:
            for _ in range(2):
                net.train(xy, y, np.zeros_like(y), lr=.002)
        journal.append((j, target))
    require(net.step == 4*len(journal), 'wrong updates')
    if stop is not None:
        body = encode([origin, end, net.state(), [[i, y.tolist()] for i, y in journal]])
        return body, digest(body)
    return net


def assess(net, stream, marks, probes):
    results, history = [], []
    for j, (x, y) in enumerate(stream):
        probe = None
        if j in probes:
            a, b = probes[j]
            probe = net.inputs(a, history)[0], b
        results.append(judge(net, (net.inputs(x, history)[0], y), probe))
        history = (history+[(x, y)])[-8:]
    return evaluate(results, marks, probes)


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        train, _, _, _, receipts = course(seed, norm)
        _, stream, marks, probes, new = course(f'context/{seed}', norm)
        receipts[1] = new[1]
        args = seed, models[-1], train, digest([seed, proof['parent'], lessons, receipts])
        checks = stream, marks, probes
        t = perf_counter()
        fixed = fit(*args, 'own')[0]
        costs['fixed'] = perf_counter()-t
        t = perf_counter()
        net = study(*args)
        costs['learned'] = perf_counter()-t
        first = study(*args, stop=4)
        require(net.state() == study(*args, start=first).state(), 'context restart drift')
        corrected = study(*args, start=first, omit=6)
        require(corrected.state() == study(*args, omit=6).state() != net.state(), 'bad retraction')
        proof.update(restart=True, withdrawal=True)
        reset = deepcopy(net)
        reset.params['encoder'].fill(0.)
        result = dict(fixed=exam(fixed, *checks), learned=assess(net, *checks),
                      reset=assess(reset, *checks))
        require(before == [m.state() for m in models], 'parent drift')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, receipts=receipts, proof=proof, arms=result,
                parameter_bytes=size(net), updates=net.step), costs


def contrasts(rows):
    return {'learned-'+m: compare(rows, lambda r: r['arms']['learned']['hits']-r['arms'][m]['hits'])
            for m in ('fixed', 'reset')}


if __name__ == '__main__':
    main(run, contrasts)
