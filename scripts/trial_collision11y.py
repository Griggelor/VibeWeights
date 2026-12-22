"""Search and confirm contradictions in a frozen representation before expansion."""
from time import perf_counter
import numpy as np
from lineage11y import compare, digest, encode, main, memory_kib, protected, require
from trial_method11w import prepare, train, sample
from trial_gap11x import answer
from vibeweights.features11y import Library, collisions

WORLDS = ('floor', 'mirror', 'raised', 'reverse', 'anchor')
SHIFT = np.array([1, 1, 1, 0, 0, 1, 1])


def twins(key, split, count, delta):
    x = np.asarray(sample(key, split, count))
    return np.stack((x-delta*SHIFT, x+delta*SHIFT), axis=1).reshape(-1, 7)


def labels(x, world):
    return np.asarray([answer(tuple(v), world, 0) for v in x])


def metric(pred, active, y):
    good = ((pred >= .5) == y[:, 0]) & (active == y[:, 1])
    return int(good.sum())


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        rep = Library(base)
        key = f'y/collision/{seed}/'
        pool = twins(key+'pool', 'probe', 64, 6)
        hidden = base._forward(pool)[1]
        choices = {'near': collisions(hidden, pool, 16),
                   'random': collisions(hidden, pool, 16, np.random.default_rng(seed))}
        questions = {}
        for m, ids in choices.items():
            h = hidden[ids].reshape(16, 2, -1)
            near = np.max(abs(h[:, 0]-h[:, 1]), axis=1) < 1.e-9
            receipt = digest([ids, pool[ids].tolist(), (base.predict(pool[ids]) >= .5).tolist()])
            questions[m] = dict(near=int(near.sum()), registration=receipt, confirmed={})
            for w in WORLDS:
                bits = labels(pool[ids], w)[:, 0].reshape(-1, 2)
                questions[m]['confirmed'][w] = int((near & (bits[:, 0] != bits[:, 1])).sum())
        learn = twins(key+'learn', 'train', 64, 6)
        ordinary = np.asarray(sample(key+'later', 'shift', 128))
        pairs = twins(key+'exam', 'boundary', 128, 12)
        results = {}
        for w in WORLDS:
            y = labels(learn, w)
            options = rep.proposals(learn, y, [seed, 2], 'all', False)
            if w == 'anchor':
                import json
                saved = json.loads(encode(Library(base, options).state()))
                restored = Library.restore(base, saved)
                require(restored.state() == saved and np.array_equal(
                    restored.predict(ordinary), Library(base, options).predict(ordinary)), 'restart')
                keep = np.arange(len(y)) >= 32
                revised = rep.proposals(learn[keep], y[keep], [seed, 2], 'all', False)
                fresh = rep.proposals(learn[32:], labels(learn[32:], w), [seed, 2], 'all', False)
                require(Library(base, revised).state() == Library(base, fresh).state() != saved, 'withdrawal')
                proof.update(restart=True, withdrawal=True)
            a, b = rep.offer(ordinary, options)[:, 2:], rep.offer(pairs, options)[:, 2:]
            ya, yb = labels(ordinary, w), labels(pairs, w)
            ga = base.auxiliary(ordinary)[:, 0] >= 0
            gb = base.auxiliary(pairs)[:, 0] >= 0
            flip = yb[::2, 0] != yb[1::2, 0]
            tests = {}
            for i, opt in enumerate(options):
                good = ((b[:, i] >= .5) == yb[:, 0]) & (gb == yb[:, 1])
                ok = good.reshape(-1, 2).all(axis=1)
                tests[opt['kind']] = dict(ordinary=metric(a[:, i], ga, ya), pairs=int(ok.sum()),
                    changed=int((ok & flip).sum()), mask=np.packbits(ok).tobytes().hex())
            results[w] = dict(flips=int(flip.sum()), scores=tests)
        require(base.state() == before, 'parent drift')
    return dict(seed=seed, proof=proof, questions=questions, worlds=results), dict(
        seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    out = {'near-random': compare(rows, lambda r: r['questions']['near']['confirmed']['anchor']-
                                 r['questions']['random']['confirmed']['anchor'])}
    for mode in ('bridge', 'private', 'expert', 'combine'):
        out[mode+'-output'] = compare(rows, lambda r:
            r['worlds']['anchor']['scores'][mode]['changed']-r['worlds']['anchor']['scores']['output']['changed'])
    return out


if __name__ == '__main__':
    main(run, contrasts)
