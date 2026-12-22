"""Can a previously learned private procedure help discover one shared computation?"""
import json
from time import perf_counter

import numpy as np

from lineage11v import main, compare, digest, protected, require, encode, memory_kib
from tasks11r import _translated
from tasks11t import guided
from trial_relations11v import sample, observed, TRAIN, PROBE, EXAM
from vibeweights.synthesis11v import design, discover, readout

TASKS = ('floor', 'mirror', 'bounce')


def outputs(rows):
    def value(x):
        a, b, old, s, n, limit, _ = x
        return limit+abs(old+s*n-limit) if a >= b else old
    return np.array([[observed(x, 'floor'), observed(x, 'mirror'), value(x)] for x in rows])


def material(rows, procedure):
    prior = [procedure.step(x[:5]+x[-1:]) for x in rows]
    values, gate = map(np.array, zip(*prior))
    return np.column_stack((rows, values)).astype(float), gate.astype(bool), outputs(rows)


def active(data, prior):
    z, gate, y = data
    return z[gate, :8 if prior else 7], y[gate]


def fit(train, probe, prior=True, linear=False):
    x, y = active(train, prior)
    u, v = active(probe, prior)
    kw = dict(generate=lambda _: [('zero', 0, 0)]) if linear else {}
    selected = discover((x, y[:, :2]), (u, v[:, :2]), **kw)
    # The third effect has no role in choosing the feature.
    extra = readout(x, y[:, 2], selected['feature'])
    selected['weights'] = np.column_stack((selected['weights'], extra)).tolist()
    return selected


def infer(model, data, erase=False):
    z, gate, _ = data
    weights = np.array(model['weights'])
    x = z[:, :len(weights)-2]
    basis = design(x, model['feature'])
    if erase:
        basis[:, -1] = 0.
    return np.where(gate[:, None], basis @ weights, z[:, -1:])


def replay(train, probe, expected):
    def reload(data):
        return tuple(np.asarray(v) for v in json.loads(encode([a.tolist() for a in data])))
    require(fit(reload(train), reload(probe)) == expected, 'synthesis restart drift')
    index = int(np.flatnonzero(train[1])[0])
    clean = tuple(np.delete(v, index, axis=0) for v in train)
    from_log = tuple(v[np.arange(len(v)) != index] for v in reload(train))
    rebuilt = fit(clean, probe)
    require(fit(from_log, reload(probe)) == rebuilt, 'synthesis withdrawal drift')
    return dict(restart=True, withdrawal=True, removed=index, changed=expected != rebuilt)


def reference_intervention(train, probe, base, pairs):
    """Post hoc diagnostic only. Replace just the prior value with a known answer."""
    def corrected(data):
        z, gate, y = data
        fixed = z.copy()
        q = z[:, 0] >= z[:, 1]
        fixed[:, 7] = np.where(q, z[:, 2]+z[:, 3]*z[:, 4], z[:, 2])
        return (fixed, gate, y), int((z[:, 7] != fixed[:, 7]).sum()), int((gate != q).sum())
    a, b, c = map(corrected, (train, probe, base))
    repaired = fit(a[0], b[0])
    scores = {}
    for i, (w, data) in enumerate(pairs.items()):
        fixed, _, _ = corrected(data)
        exact = np.abs(infer(repaired, fixed)[:, i]-data[2][:, i]) < 1.e-6
        scores[w] = int(exact.reshape(-1, 2).all(axis=1).sum())
    return dict(value_errors=[a[1], b[1], c[1]], gate_errors=[a[2], b[2], c[2]],
                reference_pairs=scores, reference_feature=repaired['feature'])


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        procedure = live.open.model
        key = f'v/{seed}'
        train = material(sample(key+'/train', 'train', TRAIN), procedure)
        probe = material(sample(key+'/probe', 'probe', PROBE), procedure)
        models = dict(shared=fit(train, probe), raw=fit(train, probe, False),
                      linear=fit(train, probe, linear=True))
        proof.update(replay(train, probe, models['shared']))
        # Independent selection on exactly the same active cases.
        x, y = active(train, True)
        u, v = active(probe, True)
        independent = [discover((x, y[:, i:i+1]), (u, v[:, i:i+1])) for i in range(3)]
        base = sample(key+'/shift', 'shift', EXAM)
        rows = [_translated(x, d) for d in (0, 31, -31) for x in base]
        test = material(rows, procedure)
        pairs = {}
        for w in TASKS[:2]:
            cases = guided(key+'/distinguish/'+w, w, 'boundary', 32)
            pairs[w] = material([_translated(x, d) for d in (0, 31, -31)
                                 for pair in cases for x in pair], procedure)
        arms = {}
        for name in (*models, 'erase', 'independent'):
            def answer(data):
                if name == 'independent':
                    return np.column_stack([infer(m, data) for m in independent])
                return infer(models.get(name, models['shared']), data, erase=name == 'erase')
            guess = answer(test)
            ok = np.abs(guess-test[2]) < 1e-6
            result = {w: int(ok[:, i].sum()) for i, w in enumerate(TASKS)}
            for i, (w, data) in enumerate(pairs.items()):
                actual = data[2][:, i]
                z = answer(data)[:, i]
                exact = (np.abs(z-actual) < 1e-6).reshape(3, 32, 2).all(axis=2)
                result[w+'_pairs'] = exact.sum(axis=1).tolist()
                goal = data[0][:, 6]
                result[w+'_outcome'] = int(((z >= goal) == (actual >= goal)).reshape(-1, 2).all(axis=1).sum())
            arms[name] = result
        diagnostic = reference_intervention(train, probe, tuple(a[:EXAM] for a in test), pairs)
        costs = dict(seconds=perf_counter()-t, peak_kib=memory_kib())
    return dict(seed=seed, proof=proof, arms=arms, diagnostic=diagnostic, shared=models['shared'],
                active=len(x), individual=[m['feature'] for m in independent],
                data=digest([a.tolist() for a in train])), costs


def contrasts(rows):
    def total(r, m):
        return sum(sum(r['arms'][m][w+'_pairs']) for w in TASKS[:2])
    return {'shared-'+m: compare(rows, lambda r: total(r, 'shared')-total(r, m))
            for m in ('raw', 'linear', 'erase', 'independent')}


if __name__ == '__main__':
    main(run, contrasts)
