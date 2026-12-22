"""Joint neural task heads, optional private supervision and new readout."""
import json
from time import perf_counter

import numpy as np

from lineage11w import compare, digest, encode, main, memory_kib, protected, require
from tasks11r import pairs, truth, _translated
from tasks11t import guided
from trial_relations11v import observed, sample
from vibeweights.method11w import (
    Network, apply_readout, fold, intervention, invariant, new_readout, normalize, update,
)

WORLDS = ('floor', 'mirror')
MODES = ('binary', 'own', 'values', 'both', 'raw')
STEPS, WARM = 512, 32


def prepare(seed, prior):
    rows = sample(f'w/{seed}/learn', 'train', 2048)
    rng = np.random.default_rng([seed, 501])
    alt = [_translated(x, int(d)) for x, d in zip(rows, rng.choice([-5, 5], len(rows)))]
    mat, direction = invariant(rows, alt)
    rows += alt
    x = np.asarray(rows, dtype=float)
    values = np.asarray([[observed(v, w) for w in WORLDS] for v in rows])
    labels = (values >= x[:, 6:7]).astype(float)
    require(np.array_equal(labels[:2048], labels[2048:]), 'unstable teaching pairs')
    active = np.array([truth(v, 'classic')[1] for v in rows])
    forecasts = np.array([prior.step(v[:5]+v[-1:])[0] for v in rows])
    # Numeric supervision uses displacement from the varying coordinates' center.
    center = x @ direction / (direction @ direction)
    signals = np.column_stack((2*active-1, (values-center[:, None])/8., (forecasts-center)/8.))
    schedule = np.vstack([rng.permutation(len(x)).reshape(-1, 64) for _ in range(8)])
    require(len(schedule) == STEPS, 'wrong training effort')
    return x, labels, signals, mat, schedule


def train(seed, data, mode, start=None, stop=STEPS):
    x, y, signals, mat, schedule = data
    mapping = normalize(x, np.eye(x.shape[1]) if mode == 'raw' else mat)
    z = x @ mapping[0]+mapping[1]
    key = digest([seed, mode if mode == 'raw' else 'projected', len(x)])
    if start is None:
        net = Network(7, 4, seed, width=48)
    else:
        body, signature = start
        require(digest(body) == signature, 'corrupt checkpoint')
        origin, state = json.loads(body)
        net = Network.restore(state)
        require(key == origin and net.step == WARM, 'foreign or stale student')
    for j in range(net.step, stop):
        ids = schedule[j]
        choice = 'binary' if j < WARM else 'both' if mode == 'raw' else mode
        update(net, z[ids], y[ids], signals[ids], choice)
    if stop == WARM:
        body = encode([key, net.state()])
        return body, digest(body)
    result = fold(net, mapping)
    require(net.step == STEPS and np.allclose(net.predict(z[:64]), result.predict(x[:64]),
            atol=1.e-11, rtol=0), 'projection export drift')
    return net.state(), result


def target(rows, w):
    x = np.asarray(rows, dtype=float)
    y = np.array([(int(observed(a, w) >= a[-1]), truth(a, 'classic')[1]) for a in rows])
    return x, y


def exams(seed):
    for i, w in enumerate(WORLDS):
        cases = guided(f'w/{seed}/{w}/method', w, 'boundary', 64)
        raw = [v for pair in cases for v in pair]
        for k, shift in [('separate', 0), ('positive', 31), ('negative', -31)]:
            yield i, w, k, target([_translated(v, shift) for v in raw], w)
        yield i, w, 'ordinary', target(sample(f'w/{seed}/{w}/ordinary', 'probe', 256), w)


def evaluate(net, checks):
    report = {w: {} for w in WORLDS}
    for i, w, k, (x, y) in checks:
        pred = np.column_stack((net.predict(x)[:, i] >= .5, net.auxiliary(x)[:, 0] >= 0))
        ok = (pred == y).all(axis=1)
        report[w][k] = int(ok.sum() if k == 'ordinary' else ok.reshape(-1, 2).all(axis=1).sum())
    return report


def transfer(seed, nets):
    def cases(part, n):
        grouped = pairs(f'w/{seed}/new/{part}', 'bounce', part, n)
        x, y = zip(*(a for pair in grouped for a in pair))
        return np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    train_x, train_y = cases('train', 64)
    x, y = cases('boundary', 64)
    report = {}
    for mode, net in nets.items():
        w = new_readout(net, train_x, train_y)
        ok = (apply_readout(net, x, w) == y).all(axis=1)
        report[mode] = int(ok.reshape(-1, 2).all(axis=1).sum())
    return report


def run(seed, folder):
    costs = {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        data = prepare(seed, live.open.model)
        states, nets = {}, {}
        for mode in MODES:
            t = perf_counter()
            states[mode], nets[mode] = train(seed, data, mode)
            costs[mode] = perf_counter()-t
        checkpoint = train(seed, data, 'both', stop=WARM)
        require(train(seed, data, 'both', checkpoint)[0] == states['both'], 'restart drift')
        # Withhold the previously available private procedure after binary warmup.
        reduced = list(data)
        reduced[2] = data[2].copy()
        reduced[2][:, 3] = np.nan
        clean = train(seed, reduced, 'values', checkpoint)[0]
        require(clean == states['values'] != states['both'], 'withdrawal drift')
        proof.update(restart=True, withdrawal=True)
        (cut, top), (random, alt) = intervention(nets['both'], data[0][:256], seed)
        checks = list(exams(seed))
        scores = {m: evaluate(n, checks) for m, n in dict(nets, cut=cut, random=random).items()}
        blank = fold(Network(7, 4, seed, width=48), normalize(data[0], data[3]))
        new = transfer(seed, dict(nets, blank=blank))
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, steps=STEPS, base_cases=len(data[0])//2,
                edge=top, control=alt, scores=scores, transfer=new), costs


def contrasts(rows):
    def total(r, mode):
        return sum(r['scores'][mode][w]['separate'] for w in WORLDS)
    result = {f'both-{m}': compare(rows, lambda r: total(r, 'both')-total(r, m))
              for m in ('binary', 'own', 'values', 'raw', 'cut', 'random')}
    result['new-blank'] = compare(rows, lambda r: r['transfer']['both']-r['transfer']['blank'])
    return result


if __name__ == '__main__':
    main(run, contrasts)
