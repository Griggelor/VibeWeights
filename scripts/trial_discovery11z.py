"""Probe reuse without naming a useful component to the fitting code."""
from time import perf_counter
import json
import numpy as np
from lineage11z import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train, sample
from trial_collision11y import labels
from vibeweights.discovery11z import choose, designs, solve
from vibeweights.neural11q import Network

WORLDS = ('activation', 'floor', 'mirror')
MODES = ('search', 'random', 'given', 'linear', 'blank')


def targets(x, z, w):
    if w == 'activation':
        return ((x[:, 0] >= x[:, 1]) == (z[:, 0] > 0)).astype(float)
    return (labels(x, w)[:, 0] == (z[:, 0] > z[:, 1])).astype(float)


def signs(net, x, order):
    values = np.column_stack(net._forward(x)[:3]+(net.predict(x)-.5,))
    return 2.*(values[:, order] >= 0)-1.


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        x = np.vstack([np.asarray(sample(f'z/discovery/{seed}/{s}', s, n), float)
                       for s, n in [('train', 512), ('boundary', 256)]])
        rng = np.random.default_rng([seed, 959])
        z = rng.normal(size=(len(x), 2))
        order = rng.permutation(102)
        known = signs(base, x, order)
        raw = (x-x[:512].mean(axis=0))/np.maximum(x[:512].std(axis=0), 1.e-6)
        blank = signs(Network(7, 4, seed, width=48), raw, order)
        offered = dict(search=designs(known, z, True), linear=designs(known, z, False),
                       blank=designs(blank, z, True))
        scores = {}
        for w in WORLDS:
            y = targets(x[:512], z[:512], w)
            ids = {m: choose(a[:, :512], y, 384) for m, a in offered.items()}
            ids.update(given=int(np.flatnonzero(order == 96)[0]), random=int(rng.integers(len(order))))
            fitted = {}
            for m, i in ids.items():
                a = offered.get(m, offered['search'])[i:i+1]
                weight = solve(a[:, :512], y)
                if w == 'activation' and m == 'search':
                    half = solve(a[:, :512], y, 4)
                    restarted = solve(a[:, :512], y, 4, json.loads(encode(half.tolist())))
                    require(np.array_equal(restarted, weight), 'restart')
                    # Omit 128 learning observations, repeat feature selection and fit.
                    reduced = offered[m][:, 128:512]
                    revised_id = choose(reduced, y[128:], 256)
                    clean = designs(known[128:512], z[128:512], True)
                    clean_y = targets(x[128:512], z[128:512], w)
                    require(choose(clean, clean_y, 256) == revised_id and
                            np.array_equal(solve(clean[[revised_id]], clean_y),
                                           solve(reduced[[revised_id]], y[128:])), 'withdrawal')
                    proof.update(restart=True, withdrawal=True)
                fitted[m] = ((a[:, 512:] @ weight)[0, :, 0] >= 0)
            test = targets(x[512:], z[512:], w)
            scores[w] = {m: dict(index=int(order[ids[m]]), hits=int((p == test).sum()),
                            mask=np.packbits(p == test).tobytes().hex()) for m, p in fitted.items()}
        require(before == digest(base.state()), 'prior changed')
    return dict(seed=seed, proof=proof, scores=scores), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{w}/search-{m}': compare(rows, lambda r:
            r['scores'][w]['search']['hits']-r['scores'][w][m]['hits']) for w in WORLDS for m in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
