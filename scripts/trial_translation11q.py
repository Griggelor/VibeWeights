"""Fresh crossed replication with matched invariance and sensitivity checks."""
from time import perf_counter
import numpy as np

from trial_neural11q import (Network, ORDER, POSITIONS, compare, dataset, inputs, main,
                             memory_kib, protected, require, train)
from tasks11q import batch, truth


def test(net, arm, world, data):
    x, y = data
    def predict(values):
        return net.predict(inputs(values, arm)) >= .5
    initial = predict(x)
    correct = (initial == y).all(axis=1)
    shifted = x.copy()
    shifted[:, POSITIONS] += 29
    require(all(truth(tuple(r), world) == tuple(t) for r, t in zip(shifted, y)), 'shifted label')
    later = predict(shifted)
    result = dict(near=int(correct.sum()), changed=int(np.any(initial != later, axis=1).sum()),
                  joint=int((correct & (later == y).all(axis=1)).sum()))
    if world in ('bounce', 'cap'):
        other = x.copy()
        other[:, 5] += 8
        target = np.array([truth(tuple(r), world) for r in other])
        flips = target[:, 0] != y[:, 0]
        both = correct & (predict(other) == target).all(axis=1)
        for key, keep in [('flip', flips), ('stable', ~flips)]:
            result[key] = [int(both[keep].sum()), int(keep.sum())]
    return result


def run(seed, folder):
    arms, costs = {}, {}
    with protected(seed, folder) as (live, spec, past, old, proof):
        def collect(w, split, n):
            rows = batch(f'shift/{seed}/{w}/{split}', w, split, n)
            return dataset(rows, live.open.model.model['nodes'], spec)
        data = {w: collect(w, 'train', 768) for w in ORDER}
        panels = {w: collect(w, 'near', 256)[:2] for w in ORDER}
        for arm in ('raw', 'internal', 'center_only', 'centered'):
            t = perf_counter()
            net = Network(9, 2, seed)
            arms[arm] = {}
            for i, world in enumerate(ORDER):
                train(net, arm, seed, i, data)
                arms[arm][world] = test(net, arm, world, panels[world])
            costs[arm] = perf_counter()-t
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, arms=arms), costs


def contrasts(rows):
    def total(r, arm):
        return sum(r['arms'][arm][w]['joint'] for w in ORDER[1:])
    return {a+'-'+b: compare(rows, lambda r: total(r, a)-total(r, b))
            for a, b in [('center_only', 'raw'), ('centered', 'internal'), ('centered', 'center_only')]}


if __name__ == '__main__':
    main(run, contrasts)
