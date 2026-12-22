"""Equal-response inquiry and growth test with a rare concealed exception."""
import json
from random import Random
from time import perf_counter
import numpy as np
from lineage11z import compare, digest, encode, main, memory_kib, protected, require
from tasks11r import _sample, _translated, partition
from tasks11s import truth
from trial_method11w import prepare, train
from vibeweights.rare11z import fit, predict, select

MODES = ('random', 'discrimination', 'agreement', 'collision')


def cases(key, part, n):
    require(type(n) is int and 0 < n <= 10000, 'bad count')
    rng, out, seen = Random(key), [], set()
    for _ in range(max(10000, n*5000)):
        x = _sample(rng)
        if partition(x) == part and x not in seen:
            out.append(x); seen.add(x)
            if len(out) == n:
                return np.asarray(out, float)
    raise RuntimeError('sampling limit')


def labels(x):
    out = []
    for row in x:
        v = tuple(int(a) for a in row)
        bit, active = truth(v, 'floor')
        if active and v[0] >= 45:
            bit = int(50 >= v[6])
        out.append(bit)
    return np.asarray(out, int)


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        prefix = f'z/rare/{seed}/'
        common = cases(prefix+'common', 'train', 128)
        originals = cases(prefix+'pool', 'probe', 128)
        # Rare offers are translated variants; only the host knows why.
        extra = np.asarray([_translated(tuple(map(int, x)), 31) for x in originals[:8]], float)
        pool = np.vstack((originals, extra))
        ordinary = cases(prefix+'ordinary', 'shift', 128)
        rare = cases(prefix+'rare', 'boundary', 128)
        reference = rare.copy()
        rare[:, [0, 1, 2, 5, 6]] += 37
        changed = labels(reference) != labels(rare)
        require(len({tuple(x) for x in pool}) == len(pool), 'duplicate pool')
        require(all(partition(tuple(map(int, x))) == 'probe' for x in pool), 'pool partition')
        # Complete every strategy's registration before any label is requested.
        choices = {m: select(pool, base, [seed, 81], m) for m in MODES}
        registrations = {m: digest([ids, pool[ids].tolist(), (p[ids] >= .5).tolist()])
                         for m, (ids, p, _) in choices.items()}
        common_y, ordinary_y, rare_y = labels(common), labels(ordinary), labels(rare)
        results = {}
        for mode, (ids, votes, hidden) in choices.items():
            chosen, y = pool[ids], labels(pool[ids])
            allx, ally = np.vstack((common, chosen)), np.concatenate((common_y, y))
            common_wrong = np.all((votes[ids] >= .5) == (votes[ids, :1] >= .5), axis=1) & ((votes[ids, 0] >= .5) != y)
            pair_h = hidden[ids].reshape(-1, 2, hidden.shape[1])
            near = np.max(np.abs(pair_h[:, 0]-pair_h[:, 1]), axis=1) < 1.e-9
            pair_y = y.reshape(-1, 2)
            row = dict(registration=registrations[mode], responses=len(y), unanimous_wrong=int(common_wrong.sum()),
                       paired_near=int(near.sum()), paired_conflicts=int((near & (pair_y[:, 0] != pair_y[:, 1])).sum()), growth={})
            row["flips"] = int(changed.sum())
            for policy in ('mean', 'conflict'):
                state = fit(base, allx, ally, policy == 'conflict')
                restored = json.loads(encode(state))
                require(np.array_equal(predict(base, restored, ordinary), predict(base, state, ordinary)), 'restart')
                withdrawn = fit(base, allx[:128], ally[:128], policy == 'conflict')
                fresh = fit(base, common, labels(common), policy == 'conflict')
                require(encode(withdrawn) == encode(fresh), 'withdrawal')
                a = (predict(base, state, reference) >= .5) == labels(reference)
                b = (predict(base, state, rare) >= .5) == rare_y
                row['growth'][policy] = dict(changed_pairs=int((a & b & changed).sum()),
                    unchanged_pairs=int((a & b & ~changed).sum()), expanded=state['expanded'], used=state['used'],
                    conflict=state['conflict'], mean_error=state['error'],
                    ordinary=int(((predict(base, state, ordinary) >= .5) == ordinary_y).sum()),
                    rare=int(((predict(base, state, rare) >= .5) == rare_y).sum()))
            results[mode] = row
        require(base.state() == before, 'parent drift')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, proof=proof, results=results), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    out = {}
    for mode in MODES[1:]:
        out[mode+'-random/rare'] = compare(rows, lambda r: r['results'][mode]['growth']['conflict']['rare']-r['results']['random']['growth']['conflict']['rare'])
    for mode in MODES:
        out[mode+'/conflict-mean/rare'] = compare(rows, lambda r: r['results'][mode]['growth']['conflict']['rare']-r['results'][mode]['growth']['mean']['rare'])
    return out


if __name__ == '__main__':
    main(run, contrasts)
