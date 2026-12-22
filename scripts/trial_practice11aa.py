"""Hold the evolving repertoire fixed while varying one aspect of replay."""
from time import perf_counter
from lineage11aa import main, protected, digest, compare, require, memory_kib
from trial_course11aa import build, route, materials, prepare, train, recall, score

MODES = ('none', 'choice', 'batch', 'hard', 'apply')


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        data = dict(materials(seed, base))
        stream, _, paths, _ = build(seed, data, 'open')
        arms = {}
        for mode in MODES:
            def learn(rows, **kw):
                return route(seed, rows, 'hybrid', practice=mode, **kw)
            ref, snap = learn(stream)
            require(len(ref['jobs']) == (0 if mode == 'none' else 112), 'practice budget')
            if mode != 'none':
                half = learn(stream, stop=56)[1]
                rest = {j: v for j, v in stream.items() if j >= 56}
                require(learn(rest, saved=half) == (ref, snap), 'restart')
                # Remove the last four non-growth lessons, retaining complete batches.
                require(learn(rest, saved=half, stop=108) == learn(stream, stop=108), 'withdrawal')
            ref['known'] = recall(ref, stream, snap)
            arms[mode] = ref
        proof.update(restart=True, withdrawal=True, removed=list(range(108, 112)))
        require(before == digest(base.state()), 'prior changed')
    return dict(seed=seed, paths=digest(paths[0]), arms=arms, proof=proof), dict(
        seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{a}-{b}/{k}': compare(rows, lambda r: score(r['arms'][a])[i]-score(r['arms'][b])[i])
            for i, k in enumerate(('new', 'shift'))
            for a, b in [('choice', 'none'), ('choice', 'apply'), ('choice', 'batch'), ('choice', 'hard'),
                         ('apply', 'none')]}


if __name__ == '__main__':
    main(run, contrasts)
