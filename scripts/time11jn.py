"""Warm UCI batch latency. Keep the clock out of deterministic JN evidence."""
import json
import platform
from time import perf_counter_ns

import numpy as np

import compact11jn as runner
from vibeweights import compact11jn as codec

METHODS = ('vote', 'reduced', 'selective', 'sum', 'stack')


def benchmark(exam, banks):
    packets = {name: codec.pack(banks[name]) for name in ('vote', 'sum', 'stack')}
    packets['reduced'] = codec.pack(codec.reduce_votes(banks['vote']))
    heads = {name: codec.unpack(packet) for name, packet in packets.items()}
    heads['selective'] = heads['reduced']

    def predict(name):
        bank = heads[name]
        if name == 'selective':
            return runner.tally(codec.selective(exam, bank)[0])
        values = codec.direct(exam, bank)
        return values if len(bank) == 10 else runner.tally(values < 0)

    truth = {key: predict(key) for key in METHODS}
    if not all(np.array_equal(truth[k], truth['vote']) for k in ('reduced', 'selective')):
        raise ArithmeticError('different vote result')
    latency = {k: [] for k in METHODS}
    loading = {k: [] for k in packets}
    for iteration in range(15):
        begin = iteration % len(METHODS)
        for key in METHODS[begin:]+METHODS[:begin]:
            t0 = perf_counter_ns()
            scores = predict(key)
            duration = perf_counter_ns()-t0
            if not np.array_equal(scores, truth[key]):
                raise ArithmeticError('unstable timing pass')
            latency[key].append(duration)
        for key, packet in packets.items():
            t0 = perf_counter_ns()
            result = codec.unpack(packet)
            loading[key].append(perf_counter_ns()-t0)
            if not np.array_equal(result, heads[key]):
                raise ArithmeticError('unstable decode')
    return dict(predict_ns=latency, unpack_ns=loading,
                heads={k: runner.digest(v) for k, v in packets.items()},
                scores={k: runner.digest(v.astype('<i8').tobytes()) for k, v in truth.items()})


def run():
    data = runner.jh.jc.ink.load(None)
    beta = runner.jh.jc.frozen()
    rows = []
    for seed in range(27724, 27732):
        t0 = perf_counter_ns()
        mode, _, _, banks = list(runner.build(seed, data, beta))[-1]
        training = perf_counter_ns()-t0
        if mode != 3:
            raise RuntimeError('mixed school expected')
        rows.append(dict(seed=seed, build_four_ns=training, **benchmark(data[2], banks)))
    return dict(name='uci', size=len(data[2]), python=platform.python_version(), numpy=np.__version__,
                machine=platform.machine(), rows=rows)


if __name__ == '__main__':
    print(json.dumps(run(), separators=(',', ':'), sort_keys=True))
