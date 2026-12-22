"""Exploratory private repair. Only the host can supply fresh measurements."""
import json
from time import perf_counter

import numpy as np

from lineage11v import compare, digest, encode, main, memory_kib, protected, require
from tasks11r import _translated
from tasks11t import guided
from trial_synthesis11v import fit, infer, material, sample, TRAIN, PROBE
from vibeweights.synthesis11v import design, discover


def query(rows):
    return [old+sign*size if a >= b else old for a, b, old, sign, size, _, _ in rows]


def replace(data, model):
    if model is None:
        return data
    z, gate, y = data
    z = z.copy()
    basis = design(z[gate, :7], model['feature'])
    z[gate, 7] = (basis @ np.asarray(model['weights'])).ravel()
    return z, gate, y


def revise(train, probe, original, replies):
    if replies is None:
        return original, None

    def examples(data, values):
        z, gate, _ = data
        keep = gate & np.array([v is not None for v in values])
        return z[keep, :7], np.asarray(values, dtype=float)[keep, None]
    model = discover(examples(train, replies[0]), examples(probe, replies[1]))
    revised = fit(replace(train, model), replace(probe, model))
    if revised['validation'] < original['validation']:
        return revised, model
    return original, None


def study(train, probe, supplier):
    original = fit(train, probe)
    needed = original['validation'] > 1.e-6
    replies = supplier() if needed else None
    outcome = revise(train, probe, original, replies)
    restored = json.loads(encode(replies))
    require(revise(train, probe, original, restored) == outcome, 'repair restart drift')
    index = None
    if needed:
        index = int(np.flatnonzero(train[1])[0])
        restored[0][index] = None
        clean = [[None if k == 0 and i == index else v for i, v in enumerate(items)]
                 for k, items in enumerate(replies)]
        require(revise(train, probe, original, restored) == revise(train, probe, original, clean),
                'single answer withdrawal drift')
    require(revise(train, probe, original, None) == (fit(train, probe), None),
            'source withdrawal drift')
    proof = dict(restart=True, withdrawal=True, removed=index)
    return original, outcome, proof, digest(replies)


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        proc = live.open.model
        tx = sample(f'v/{seed}/train', 'train', TRAIN)
        px = sample(f'v/{seed}/probe', 'probe', PROBE)
        train, probe = material(tx, proc), material(px, proc)
        payments = []

        def supplier():
            payments.extend([len(tx), len(px)])
            return query(tx), query(px)
        original, (improved, extra), audit, receipt = study(train, probe, supplier)
        proof.update(audit)
        scores = {'original': {}, 'revised': {}}
        for i, world in enumerate(('floor', 'mirror')):
            cases = guided(f'v/repair/{seed}/{world}', world, 'boundary', 32)
            xs = [_translated(x, d) for d in (0, 31, -31) for pair in cases for x in pair]
            data = material(xs, proc)
            for mode, net, patch in [('original', original, None), ('revised', improved, extra)]:
                pred = infer(net, replace(data, patch))[:, i]
                ok = np.abs(pred-data[2][:, i]) < 1.e-6
                scores[mode][world] = ok.reshape(3, 32, 2).all(axis=2).sum(axis=1).tolist()
        costs = dict(seconds=perf_counter()-start, peak_kib=memory_kib())
    return dict(seed=seed, proof=proof, paid=sum(payments), receipt=receipt, patch=extra,
                before=original['validation'], after=improved['validation'], scores=scores), costs


def contrasts(rows):
    def total(r, mode):
        return sum(sum(v) for v in r['scores'][mode].values())
    return {'revised-original': compare(rows, lambda r: total(r, 'revised')-total(r, 'original'))}


if __name__ == '__main__':
    main(run, contrasts)
