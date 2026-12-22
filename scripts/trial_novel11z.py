"""PT11Z point 4: independent observed coordinates and learned feature scope."""
import json
from time import perf_counter
import numpy as np
from lineage11z import main, compare, protected, require, digest, encode, memory_kib
from trial_method11w import prepare, train, sample
from vibeweights.novel11z import MODES, design, fit, predict, select_scope

TASKS = ('coordinate', 'relation', 'combination')
STEPS, NTRAIN, NVALID, NTEST = 240, 512, 128, 256


def labels(x, raw, task):
    a, b = raw.T
    if task == 'coordinate':
        return (a > 0).astype(float)
    if task == 'relation':
        return (a > b).astype(float)
    if task == 'combination':
        return ((a > 0) == (x[:, 0] >= x[:, 1])).astype(float)
    raise ValueError(task)


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        def pool(split, n, stream):
            x = np.asarray(sample(f'z/novel/{seed}/{split}', split, n), float)
            raw = np.random.default_rng([seed, stream]).normal(size=(n, 2))
            h = base._forward(x)[1]
            return x, raw, h
        tr, va, te = pool('train', NTRAIN, 101), pool('probe', NVALID, 102), pool('shift', NTEST, 103)
        require(not (set(map(tuple, tr[0])) & set(map(tuple, va[0])) or
                     set(map(tuple, tr[0])) & set(map(tuple, te[0])) or
                     set(map(tuple, va[0])) & set(map(tuple, te[0]))), 'overlapping partitions')
        scores = {}
        for task in TASKS:
            y, vy, ty = [labels(p[0], p[1], task) for p in (tr, va, te)]
            scores[task] = {}
            for mode in MODES:
                x = design(tr[2], tr[1], mode)
                model = fit(x, y, seed, nonlinear=mode == 'neurons', steps=STEPS)
                out = predict(model, design(te[2], te[1], mode))
                scores[task][mode] = dict(correct=int(((out >= .5) == ty).sum()), total=len(ty),
                                          parameters=sum(np.asarray(model[k]).size for k in ('w','b','v'))+int(model['nonlinear']))
                if task == 'combination' and mode == 'neurons':
                    half = fit(x, y, seed, nonlinear=True, steps=STEPS//2)
                    resumed = fit(x, y, seed, nonlinear=True, steps=STEPS, state=json.loads(encode(half)))
                    require(digest(resumed) == digest(model), 'restart drift')
                    # Remove one labeled source and recompute every dependent weight and normalization.
                    revised = fit(x[NTRAIN//2:], y[NTRAIN//2:], seed, nonlinear=True, steps=STEPS)
                    fresh = fit(design(tr[2][NTRAIN//2:], tr[1][NTRAIN//2:], mode),
                                labels(tr[0][NTRAIN//2:], tr[1][NTRAIN//2:], task), seed,
                                nonlinear=True, steps=STEPS)
                    require(digest(revised) == digest(fresh) and digest(revised) != digest(model), 'withdrawal drift')
                    proof.update(restart=True, withdrawal=True)
            for name, nonlinear in [('scoped', False), ('scoped_net', True)]:
                mask, scoped, loss = select_scope(tr[2], tr[1], y, (va[2], va[1], vy), seed, STEPS, nonlinear)
                pred = predict(scoped, design(te[2], te[1], 'bridge', mask))
                scores[task][name] = dict(correct=int(((pred >= .5) == ty).sum()), total=len(ty),
                                          mask=list(mask), validation_loss=loss)
            for name, nonlinear in [('all_raw', False), ('raw_net', True)]:
                model = fit(np.column_stack(tr[:2]), y, seed, nonlinear=nonlinear, steps=STEPS)
                pred = predict(model, np.column_stack(te[:2]))
                scores[task][name] = dict(correct=int(((pred >= .5) == ty).sum()), total=len(ty))
        require(digest(base.state()) == before, 'parent drift')
    return dict(seed=seed, proof=proof, scores=scores), dict(seconds=perf_counter()-start, peak_kib=memory_kib(),
        train_labels_per_model=NTRAIN, validation_labels=NVALID, test_labels=NTEST,
        updates_per_model=STEPS, scope_candidates=4, scope_fit_updates=4*STEPS)


def contrasts(rows):
    return {f'{task}/{mode}-old': compare(rows, lambda r: r['scores'][task][mode]['correct']-
                                         r['scores'][task]['old']['correct'])
            for task in TASKS for mode in ('raw', 'bridge', 'neurons', 'scoped', 'scoped_net', 'all_raw', 'raw_net')}


if __name__ == '__main__':
    main(run, contrasts)
