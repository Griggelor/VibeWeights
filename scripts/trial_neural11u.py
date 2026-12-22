"""Test a single trained network after removing all rehearsal material."""
from time import perf_counter
import json

import numpy as np

from experience11u import course, evaluate, judge, size
from host11u import bank
from lineage11u import compare, digest, encode, main, memory_kib, protected, require
from trial_memory11u import learn, route
from vibeweights.consolidation11u import attach, features, revert, study
from vibeweights.neural11q import Network

MODES = ('own', 'labels', 'recent', 'blind', 'narrow')


def save(ctx, j, net, history, journal, track):
    def pack(rows):
        return [[a.tolist(), b.tolist()] for a, b in rows]
    body = encode([ctx, j, net.state(), pack(history), pack(journal), track])
    return body, digest(body)


def fit(seed, parent, train, origin, mode, *, stop=None, start=None, omit=None, export=False):
    ctx = [seed, origin, mode]
    if start:
        body, receipt = start
        require(digest(body) == receipt, 'damaged course')
        identity, begin, state, h, records, track = json.loads(body)
        require(identity == ctx and (omit is None or begin <= omit), 'wrong or stale method')
        net = Network.restore(state)
        history, journal = [[(np.asarray(a), np.asarray(b)) for a, b in rows]
                            for rows in (h, records)]
    else:
        begin, track, history, journal = 0, [], [], []
        net = attach(parent, seed, extra=0 if mode == 'narrow' else 8)
    end = len(train) if stop is None else stop
    for j in range(begin, end):
        if j != omit:
            track.append(study(net, train[j], history, journal, mode, seed, j))
    require(net.step == 4*len(track), 'training drift')
    saved = save(ctx, end, net, history, journal, track) if export else None
    stats = dict(updates=net.step, train_hits=sum(track), parameter_bytes=size(net),
                 rehearsal_bytes=sum(a.nbytes+b.nbytes for a, b in journal))
    # No rehearsal records or optimizer updates are used in evaluation.
    return net, stats, saved


def exam(net, stream, marks, probes, blind=False):
    results, history = [], []
    for j, (x, y) in enumerate(stream):
        z = features(x, history)
        test = None
        if j in probes:
            a, b = probes[j]
            test = features(a, history), b
        results.append(judge(net, (z, y), test))
        if not blind:
            history = (history+[(x, y)])[-8:]
    return evaluate(results, marks, probes)


def verify(args, net, exam_args):
    first = fit(*args, stop=4, export=True)[2]
    resumed = fit(*args, start=first)[0]
    require(resumed.state() == net.state(), 'method restart drift')
    altered = fit(*args, start=first, omit=6)[0]
    clean = fit(*args, omit=6)[0]
    require(altered.state() == clean.state() != net.state(), 'stale learned method')
    revised = exam(altered, *exam_args)
    require(revised == exam(clean, *exam_args), 'behavior drift')
    return dict(restart=True, withdrawal=True, corrected_hits=revised['hits'])


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        train, stream, marks, probes, receipts = course(seed, norm)
        origin = digest([proof['parent'], lessons, receipts])
        args = seed, models[-1], train, origin
        exam_args = stream, marks, probes
        recent, archive, _ = learn(*args, 'adaptive')
        baseline = route(recent, archive, *exam_args, 'adaptive')[1]
        del recent, archive
        initial = attach(models[-1], seed)
        x = train[0][0]
        require(np.allclose(initial.predict(features(x, [])), models[-1].predict(x),
                            rtol=0, atol=1e-12), 'attachment drift')
        for mode in MODES:
            t = perf_counter()
            net, stats, _ = fit(*args, mode)
            result[mode] = dict(stats, **exam(net, *exam_args, blind=mode == 'blind'))
            costs[mode] = perf_counter()-t
            if mode == 'own':
                t = perf_counter()
                proof.update(verify((*args, mode), net, exam_args))
                costs['rebuild'] = perf_counter()-t
                for group in ('hidden', 'output', 'new', 'context', 'all'):
                    child = revert(net, initial, models[-1].width, group)
                    if group == 'all':
                        require(all(np.array_equal(a, initial.params[k])
                                    for k, a in child.params.items()), 'failed reversion')
                    result['reset_'+group] = exam(child, *exam_args)
                require(result['reset_context'] == exam(net, *exam_args, blind=True),
                        'context entered by another route')
        require(before == [m.state() for m in models], 'parent drift')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, receipts=receipts, proof=proof,
                arms=dict(result, archive=baseline)), costs


def contrasts(rows):
    return {'own-'+m: compare(rows, lambda r: r['arms']['own']['hits']-r['arms'][m]['hits'])
            for m in rows[0]['arms'] if m != 'own'}


if __name__ == '__main__':
    main(run, contrasts)
