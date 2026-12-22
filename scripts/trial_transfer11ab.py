"""After PT11AB: infer unseen task combinations from questions alone."""
import json
from time import perf_counter
import numpy as np
from lineage11ab import main, protected, require, memory_kib, encode, digest, compare
from trial_joint11ab import train, prepare, materials, build, initial, sample, targets, predict
from vibeweights.temporary11ab import offer, examine

TASKS = (('floor','window'),('reverse','window'),('mirror','sensor'),('double','sensor'),
         ('floor','other'),('floor','plain'),('mirror','plain'))
MODES = ('reuse','shifted','random','original')


def truth(x, world, effect):
    p = targets(x, world)
    if effect == 'plain':
        return p
    if effect == 'window':
        return (p == (abs(x[:,8]) < .7)).astype(int)
    if effect == 'sensor':
        return (p == ((x[:,7] > -.9) & (x[:,7] < .45))).astype(int)
    return (p == ((x[:,9] > -.35) & (x[:,9] < 1.2))).astype(int)


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        snapshot = digest(base.state())
        stock = build(seed, dict(materials(seed, base)), True)
        paths = json.loads(stock[2][0])[2]
        before = digest(paths)
        results = {}
        for j, (world, effect) in enumerate(TASKS):
            rng = np.random.default_rng([seed, 1361, j])
            raw = [sample(f'ab/recombine/{seed}/{j}/{part}',part,n)
                   for part, n in [('stream',96),('boundary',64)]]
            x = np.column_stack((np.asarray(raw[0]+raw[1],float), rng.normal(size=(160,3))))
            h = initial(base, x)
            s, p = predict(h, x, paths)
            combined = offer(paths, s, p, x, h.shape[1])
            shifted = offer(paths, s, p, x, h.shape[1], rng)
            require(combined.shape == shifted.shape, 'candidate budget')
            order = rng.permutation(96).tolist()
            def reply(indices):
                require(max(indices)<96 and min(indices)>=0, 'test leak')
                return truth(x[indices], world, effect).tolist()
            scores = {}
            for mode, panel in zip(MODES,(combined,shifted,combined,p)):
                pool = panel[:96]
                random_order = order if mode == 'random' else None
                journal = examine(pool, reply, random_order)
                idx, _, selected = journal
                if mode == 'reuse':
                    part = examine(pool, reply, rounds=2)
                    require(journal == examine(pool, reply, saved=json.loads(encode(part))), 'restart')
                    # Omit the initial answer source and re-plan without its input.
                    revised = examine(pool, reply, omit=idx[0])
                    keep = np.delete(np.arange(96), idx[0])
                    fresh = examine(pool[keep], lambda ix:reply(keep[ix]))
                    require(revised[0] == keep[fresh[0]].tolist() and revised[1:] == fresh[1:], 'withdrawal')
                picks = [selected[1],selected[-1]]
                answers = truth(x[96:],world,effect)
                hits = ((panel[96:,picks] >= .5) == answers[:,None]).sum(axis=0)
                scores[mode] = dict(hits=hits.tolist(), picks=picks, ids=idx, options=panel.shape[1])
            results[world+'/'+effect] = scores
        require(before == digest(paths) and snapshot == digest(base.state()), 'archive changed')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, weights=stock[2][1], results=results, proof=proof), dict(
        seconds=perf_counter()-t,peak_kib=memory_kib())


def contrasts(rows):
    return {f'{group}/{m}/{n}': compare(rows, lambda r:
            sum(r['results'][a+'/'+b]['reuse']['hits'][i]-r['results'][a+'/'+b][m]['hits'][i]
                for a,b in tasks))
            for group,tasks in [('novel',TASKS[:4]),('other',TASKS[4:5]),('old',TASKS[5:])]
            for m in MODES[1:] for i,n in enumerate((4,12))}


if __name__ == '__main__':
    main(run, contrasts)
