"""Paired training, frozen interventions, representation probes and replay."""
import json
from time import perf_counter

import numpy as np

from lineage11q import protected, require, encode, digest, compare
from tasks11q import pairs, batch
from trial_heads11q import ORDER, main, panel, memory_kib
from vibeweights.neural11q import Network
from vibeweights.worlds11p import operand

ARMS = ('raw', 'external', 'internal', 'shuffled', 'centered', 'replay')
TARGET = ('internal', 'shuffled', 'centered', 'replay')
POSITIONS = [0, 1, 2, 5, 6]


def inputs(xs, arm, exposed=None):
    raw = np.asarray(xs, dtype=float).copy()
    center = raw[:, POSITIONS].mean(axis=1, keepdims=True) if arm in ('centered', 'center_only') else 14.
    raw[:, POSITIONS] = (raw[:, POSITIONS]-center)/12.
    raw[:, 4] /= 8
    extra = np.zeros((len(xs), 2))
    if arm == 'external' and exposed is not None:
        extra[:] = exposed
    return np.column_stack((raw, extra))


def dataset(rows, nodes, spec):
    xs, ys = zip(*rows)
    aux = np.zeros((len(xs), 2))
    if spec:
        aux[:] = [[operand(nodes, i, x[:5])/16 for i in (spec[0], spec[2])] for x in xs]
    return np.asarray(xs), np.asarray(ys), aux


def schedule(seed, phase, replay=False, omit=None):
    order = np.random.default_rng([seed, phase, 1])
    history = np.random.default_rng([seed, phase, 2])
    for _ in range(12):
        for chunk in order.permutation(768).reshape(-1, 32):
            if replay and phase:
                chunk[:8] = history.integers(768, 768*(phase+1), 8)
            yield chunk if omit is None else chunk[chunk != omit]


def train(net, arm, seed, phase, data, omit=None):
    world = ORDER[phase]
    selected = [data[world]]
    if arm == 'replay':
        selected.extend(data[w] for w in ORDER[:phase])
    xs, y, a = (np.concatenate(cols) for cols in zip(*selected))
    if arm == 'shuffled':
        a = np.random.default_rng([seed, phase, 3]).permutation(a)
    x = inputs(xs, arm, a)
    used = 0
    for ids in schedule(seed, phase, arm == 'replay', omit):
        net.train(x[ids], y[ids], a[ids], .3 if arm in TARGET else 0.)
        used += len(ids)
    require(used == 12*(768-int(omit is not None)), 'practice budget')


def checkpoint(net, context):
    payload = encode([context, net.state()])
    return payload, digest(payload)


def restore(payload, seal, context):
    require(digest(payload) == seal, 'changed snapshot')
    recorded, state = json.loads(payload)
    require(recorded == context, 'wrong training history')
    return Network.restore(state)


def specialists(seed, data):
    """Fixed prospective invitation pool for the joint trial."""
    net = Network(9, 2, seed)
    result = {}
    for i, world in enumerate(ORDER):
        train(net, 'internal', seed, i, data)
        result[world] = Network.restore(net.state())
    return result


def joint(p, y):
    return int(np.all((p >= .5) == y, axis=1).sum())


def probe(net, train_data, test_data, arm):
    # Ridge readouts fit only to training activations, never fed into the net.
    def hidden(row):
        x, _, a = row
        return net._forward(inputs(x, arm, a))[:2]
    losses = []
    for h, z in zip(hidden(train_data), hidden(test_data)):
        h = np.column_stack((h, np.ones(len(h))))
        z = np.column_stack((z, np.ones(len(z))))
        beta = np.linalg.solve(h.T @ h + .01*np.eye(h.shape[1]), h.T @ train_data[2])
        losses.append(round(float(np.mean((z @ beta-test_data[2])**2)), 6))
    return losses


def assess(net, arm, world, data, near, far, interventions, initial):
    xs, y, a = near[world]
    x = inputs(xs, arm, a)
    def predict(row):
        return net.predict(inputs(row[0], arm, row[2]))
    p = net.predict(x)
    mask = net.predict(x, mask=True)
    without = net.predict(inputs(xs, arm))
    require(np.array_equal(net.predict(x), p), 'intervention persisted')
    if arm != 'external':
        require(np.array_equal(without, p), 'auxiliary leak')
    result = dict(near=joint(p, y), goal=int(((p[:, 0] >= .5) == y[:, 0]).sum()),
                  guard=int(((p[:, 1] >= .5) == y[:, 1]).sum()),
                  far=joint(predict(far), far[1]), brier=round(float(np.mean((p-y)**2)), 6),
                  masked=joint(mask, y), withdrawn=joint(without, y),
                  changed=int(np.any((p >= .5) != (mask >= .5), axis=1).sum()),
                  aux_mse=round(float(np.mean((net.auxiliary(x)-a)**2)), 6),
                  readout=probe(net, data[world], near[world], arm),
                  movement=[round(float(np.linalg.norm(net.params[k]-initial[k])), 5)
                            for k in ('w1', 'w2', 'wa', 'wc', 'wb', 'gate')],
                  retention=[joint(predict(near[w]), near[w][1])
                             for w in ORDER[:ORDER.index(world)+1]])
    for kind, row in interventions.items():
        valid = (predict(row) >= .5) == row[1]
        result[kind] = int(valid.reshape(64, 4).all(axis=1).sum())
    return result


def replay_check(seed, data, prior, final, context):
    # Checkpointed replay excludes all twelve presentations of the revoked event.
    resumed = restore(*prior, context)
    train(resumed, 'internal', seed, 3, data)
    require(resumed.state() == final.state(), 'restart drift')
    revised = restore(*prior, context)
    train(revised, 'internal', seed, 3, data, omit=0)
    fresh = Network(9, 2, seed)
    for i in range(4):
        train(fresh, 'internal', seed, i, data, omit=0 if i == 3 else None)
    require(revised.state() == fresh.state() != final.state(), 'withdrawal drift')
    return dict(restart=True, withdrawal=True, removed=12, steps=final.step)


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, old, proof):
        def pack(rows):
            return dataset(rows, live.open.model.model['nodes'], spec)
        def pack_all(rows):
            return {k: pack(v) for k, v in rows.items()}
        lessons = panel(seed, 'train', 768)
        data = pack_all(lessons)
        near = pack_all(panel(seed, 'near', 256))
        far = pack_all(panel(seed, 'far', 256))
        cases = {w: {k: pack([r for pair in v for r in pair])
                     for k, v in pairs(f'{seed}/{w}/pairs', w).items()} for w in ORDER}
        recovery = pack(batch(f'{seed}/recovery', 'classic', 'train', 32))
        history = [seed, proof['parent'], spec, digest([lessons[w] for w in ORDER[:3]])]
        arms = {}
        for arm in ARMS:
            t = perf_counter()
            net = Network(9, 2, seed)
            initial = {k: v.copy() for k, v in net.params.items()}
            phases = {}
            for i, w in enumerate(ORDER):
                train(net, arm, seed, i, data)
                require(net.step == (i+1)*288, 'optimizer budget')
                phases[w] = assess(net, arm, w, data, near, far[w], cases[w], initial)
                if arm == 'internal' and i == 2:
                    prior = checkpoint(net, history)
            costs[arm] = perf_counter()-t
            if arm == 'internal':
                t = perf_counter()
                proof.update(replay_check(seed, data, prior, net, history))
                costs['rebuild'] = perf_counter()-t
            xs, y, a = recovery
            # One supervised return step. Shuffled control remains shuffled.
            if arm == 'shuffled':
                a = np.random.default_rng(seed).permutation(a)
            net.train(inputs(xs, arm, a), y, a, .3 if arm in TARGET else 0.)
            xs, y, a = near['classic']
            arms[arm] = dict(phases=phases, recovery=joint(net.predict(inputs(xs, arm, a)), y))
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=digest(lessons), arms=arms), costs


def contrasts(rows):
    def total(r, arm):
        return sum(r['arms'][arm]['phases'][w]['near'] for w in ORDER[1:])
    return {a+'-'+b: compare(rows, lambda r: total(r, a)-total(r, b))
            for a, b in [('internal', 'raw'), ('internal', 'shuffled'), ('external', 'raw'),
                         ('centered', 'internal'), ('replay', 'internal')]}


if __name__ == '__main__':
    main(run, contrasts)
