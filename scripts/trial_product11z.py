"""Follow-up: longer training vs explicit cross-features, on fresh examples."""
import json
from time import perf_counter
import numpy as np
from lineage11z import compare, digest, encode, main, memory_kib, protected, require
from trial_novel11z import TASKS, labels, prepare, train, sample
from vibeweights.novel11z import fit, predict
from vibeweights.growth11x import logistic
from vibeweights.neural11q import Network

MODES = ('short', 'long', 'linear', 'hidden', 'activation', 'both', 'blank', 'raw')


def product(x, z, cross=True):
    parts = [x, z, np.ones((len(x), 1))]
    if cross:
        parts.append((x[:, :, None]*z[:, None, :]).reshape(len(x), -1))
    return np.column_stack(parts)


def designs(base, seed):
    sizes = [512, 256]
    x = np.vstack([np.asarray(sample(f'z/product/{seed}/{s}', s, n), float)
                   for s, n in zip(('train', 'scale'), sizes)])
    z = np.random.default_rng([seed, 951]).normal(size=(len(x), 2))
    t = x[:512]
    raw = (x-t.mean(axis=0))/np.maximum(t.std(axis=0), 1.e-6)
    blank = Network(7, 4, seed, width=48)._forward(raw)[1]
    h = base._forward(x)[1]
    gate = 2.*(base.auxiliary(x)[:, :1] >= 0)-1.
    inputs = dict(linear=product(h, z, False), hidden=product(h, z),
                  activation=product(gate, z), both=product(np.column_stack((h, gate)), z),
                  raw=product(raw, z), blank=product(blank, z))
    return x, z, np.column_stack((h, z)), inputs


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        x, z, net, inputs = designs(base, seed)
        scores = {}
        for task in TASKS:
            y = labels(x[:512], z[:512], task)
            short = fit(net[:512], y, seed, True, 240)
            long = fit(net[:512], y, seed, True, 1440, json.loads(encode(short)))
            if task == 'combination':
                fresh = fit(net[:512], y, seed, True, 1440)
                require(digest(fresh) == digest(long), 'optimizer restart')
                revised = fit(net[256:512], y[256:], seed, True, 240)
                replay = fit(net[256:512], y[256:], seed, True, 1440, revised)
                clean = fit(net[256:512], labels(x[256:512], z[256:512], task), seed, True, 1440)
                require(digest(replay) == digest(clean) != digest(long), 'source removal')
                proof.update(restart=True, withdrawal=True)
            out = {m: predict(state, net[512:]) >= .5 for m, state in [('short', short), ('long', long)]}
            for m, a in inputs.items():
                out[m] = a[512:] @ logistic(a[:512], y) >= 0
            test = labels(x[512:], z[512:], task)
            scores[task] = {m: np.packbits(bits == test).tobytes().hex() for m, bits in out.items()}
        require(digest(base.state()) == before, 'parent drift')
    return dict(seed=seed, proof=proof, scores=scores), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    def score(row, m):
        return int(row['scores']['combination'][m], 16).bit_count()
    return {f'{a}-{b}': compare(rows, lambda r: score(r, a)-score(r, b)) for a, b in
            [('long', 'short'), ('hidden', 'linear'), ('hidden', 'blank'), ('both', 'hidden'),
             ('activation', 'long'), ('both', 'raw'), ('both', 'long')]}


if __name__ == '__main__':
    main(run, contrasts)
