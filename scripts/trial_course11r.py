"""Twenty phases. No exam feedback or winner selection."""
from time import perf_counter
import numpy as np

from lineage11r import compare, main, memory_kib, protected, require
from materials11r import ORDER, FAMILIES, NEW, course, panels, transformed
from vibeweights.course11r import ARMS, PAIRED, Model, advance, load, save, schedule


def correct(net, data, **kw):
    x, y, _ = data
    return ((net.predict(x, **kw) >= .5) == y).all(axis=1)


def paired(net, data, **kw):
    return int(correct(net, data, **kw).reshape(-1, 2).all(axis=1).sum())


def old(net, tests):
    return [int(correct(net, tests[w, 'probe']).sum()) for w in FAMILIES]


def inspect(net, data, probe, shift):
    # Diagnostic linear readouts never write to the model.
    errors = []
    for h, z in zip(net.hidden(data[0]), net.hidden(probe[0])):
        h = np.column_stack((h, np.ones(len(h))))
        z = np.column_stack((z, np.ones(len(z))))
        beta = np.linalg.solve(h.T @ h + .01*np.eye(h.shape[1]), h.T @ data[2])
        errors.append(round(float(np.mean((z @ beta-probe[2])**2)), 5))
    p = net.project(shift[0])
    diff = p[::2]-p[1::2]
    predictions = net.predict(shift[0])
    results = dict(readout=errors, distance=round(float(np.mean(diff**2)), 5),
                   bypass=paired(net, shift, bypass=True), mask=paired(net, shift, mask=True))
    require(np.array_equal(predictions, net.predict(shift[0])), 'persistent intervention')
    return results


def assess(net, i, data, tests, before):
    w = ORDER[i]
    shift, scale = tests[w, 'shift'], tests[w, 'scale']
    after = old(net, tests)
    current = FAMILIES.index(w)
    result = dict(before=before[current], probe=after, shift=paired(net, shift),
                  scale=paired(net, scale), width=net.width,
                  near=int(correct(net, shift)[::2].sum()))
    if w == 'anchor':
        flip = shift[1][::2, 0] != shift[1][1::2, 0]
        require(int(flip.sum()) == 64, 'anchor coverage')
        result['absolute'] = int(correct(net, shift).reshape(-1, 2)[flip].all(axis=1).sum())
    if (w, 'boundary') in tests:
        b = tests[w, 'boundary']
        flip = b[1][::2, 0] != b[1][1::2, 0]
        require(int(flip.sum()) == 64, 'boundary coverage')
        both = correct(net, b).reshape(-1, 2).all(axis=1)
        result.update(change=int(both[flip].sum()), stable=int(both[~flip].sum()))
    if i >= 15:
        block = tuple(v[i*1024:i*1024+1024] for v in data)
        result.update(inspect(net, block, tests[w, 'probe'], shift))
    return result


def transfer(net, seed, tests, arm):
    # New optimizers on both sides. A single batch is repeated for eight updates.
    out = {}
    for w in NEW:
        x, y, a = tests[w, 'train']
        for warm in (False, True):
            model = Model(seed, net.learn, net.width)
            if warm:
                model.params = {k: v.copy() for k, v in net.params.items()}
            check = tests[w, 'shift']
            before = paired(model, check)
            for _ in range(8):
                model.train(x, y, a, strength=.3 if arm == 'aux' else 0.,
                            pair=1. if arm in PAIRED else 0.)
            out[w+('_warm' if warm else '_cold')] = [before, paired(model, check)]
    return out


def revoked(seed, data, first, final, identity):
    # Withdraw an early pair known to occur both in phase 2 and in later replay.
    ids = (int(j//2) for _, idx in schedule(seed, 2, True) for j in idx if 1024 <= j < 2048)
    omit = next(ids)
    counts = [sum(int((idx//2 == omit).sum()) for _, idx in schedule(seed, i, True))
              for i in range(1, len(ORDER))]
    require(counts[0] > 0 and sum(counts[1:]) > 0, 'missing initial or repeated event')
    resumed = load(*first, identity)
    revised = load(*first, identity)
    fresh = Model(seed)
    removed = 0
    for i in range(len(ORDER)):
        fresh, _ = advance(fresh, 'replay', seed, i, data, omit)
        if i > 0:
            resumed, _ = advance(resumed, 'replay', seed, i, data)
            revised, used = advance(revised, 'replay', seed, i, data, omit)
            removed += 4096-used
    require(resumed.state() == final.state(), 'restart drift')
    require(removed == sum(counts), 'withdrawal count drift')
    require(fresh.state() == revised.state() != final.state(), 'revocation drift')
    return dict(restart=True, withdrawal=True, removed=removed, initial=counts[0], pair=omit, phases=19)


def run(seed, folder):
    times, arms = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        raw, norm, lessons = course(seed, live, spec)
        panels_raw = panels(seed, live, spec)
        for arm in ARMS:
            t = perf_counter()
            net = Model(seed, learn=arm not in ('raw', 'center'))
            data = transformed(raw, norm, arm)
            tests = {k: transformed(v, norm, arm) for k, v in panels_raw.items()}
            before = old(net, tests)
            phases = []
            for i, world in enumerate(ORDER):
                net, _ = advance(net, arm, seed, i, data)
                if arm == 'replay' and i == 0:
                    identity = [proof['parent'], seed, arm, lessons[0], spec]
                    first = save(net, identity)
                report = assess(net, i, data, tests, before)
                phases.append(report)
                before = report['probe']
            arms[arm] = dict(phases=phases, unseen=transfer(net, seed, tests, arm))
            times[arm] = perf_counter()-t
            if arm == 'replay':
                t = perf_counter()
                proof.update(revoked(seed, data, first, net, identity))
                times['revocation'] = perf_counter()-t
        times['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=lessons, arms=arms), times


def score(row, arm, key):
    phases = row['arms'][arm]['phases']
    if key == 'retention':
        return sum(sum(p['probe'])-p['probe'][FAMILIES.index(w)]
                   for w, p in zip(ORDER[5:], phases[5:]))
    return sum(p[key] for w, p in zip(ORDER, phases) if w != 'anchor')


def contrasts(rows):
    pairs = [('pair', 'raw'), ('pair', 'free'), ('aux', 'pair'), ('replay', 'pair')]
    result = {}
    for a, b in pairs:
        key = 'retention' if a == 'replay' else 'shift'
        result[a+'-'+b+'-'+key] = compare(rows, lambda r: score(r, a, key)-score(r, b, key))
    return result


if __name__ == '__main__':
    main(run, contrasts)
