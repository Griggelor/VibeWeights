"""Fresh PT11R follow-up: timing versus parameter count and fixed width."""
from time import perf_counter

import numpy as np

from lineage11r import compare, main, memory_kib, protected, require
from materials11r import ORDER, FAMILIES, course, rows, transformed
from tasks11r import partition, truth
from vibeweights.course11r import Model, advance, inputs, widen

MODES = ('adaptive', 'small', 'full', 'even')


def distributed(count):
    require(0 <= count <= len(ORDER), 'growth count')
    return {int((j+.5)*len(ORDER)/count) for j in range(count)}


def fit(seed, mode, data, count=0):
    width = 32+4*count if mode == 'full' else 32
    net = Model(seed, width=width)
    schedule = distributed(count) if mode == 'even' else set()
    states, work = [], 0
    for i in range(len(ORDER)):
        work += sum(a.size for a in net.params.values())*128
        net, _ = advance(net, 'grow' if mode == 'adaptive' else 'pair', seed, i, data)
        if i in schedule:
            net = widen(net, [seed, i, 30])
        states.append(net.state())
    return states, work


def exams(seed, meanings, norm):
    tests = {}
    for w in FAMILIES:
        base = rows(f'growth/{seed}/{w}/shift', w, 'shift', 128, meanings)
        for key in ('positive', 'negative'):
            x, y = map(np.array, zip(*base))
            if key == 'negative':
                x[1::2] = x[::2]-[31, 31, 31, 0, 0, 31, 31]
                require(all(partition(v) == 'shift' for v in x[1::2]), 'moved partition')
                y[1::2] = [truth(v, w) for v in x[1::2]]
            tests[w, key] = inputs(x, norm), y
        if w in ('bounce', 'cap'):
            b = rows(f'growth/{seed}/{w}/boundary', w, 'boundary', 128, meanings)
            x, y = map(np.array, zip(*b))
            tests[w, 'boundary'] = inputs(x, norm), y
    return tests


def evaluate(states, tests):
    results = []
    for state, w in zip(states, ORDER, strict=True):
        model = Model.restore(state)
        p = dict(width=model.width)
        for kind in ('positive', 'negative', 'boundary'):
            if (w, kind) not in tests:
                continue
            x, y = tests[w, kind]
            both = ((model.predict(x) >= .5) == y).reshape(-1, 4).all(axis=1)
            changed = y[::2, 0] != y[1::2, 0]
            if kind == 'boundary' or w == 'anchor':
                require(int(changed.sum()) == 64, 'counterexample coverage')
            if kind == 'boundary':
                p.update(change=int(both[changed].sum()), stable=int(both[~changed].sum()))
            elif w == 'anchor':
                p['abs_'+kind] = int(both[changed].sum())
            else:
                p[kind] = int(both.sum())
        results.append(p)
    return results


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        raw, norm, lessons = course(f'growth/{seed}', live, spec)
        data = transformed(raw, norm, 'pair')
        states, count = {}, 0
        for mode in MODES:
            start = perf_counter()
            states[mode], work = fit(seed, mode, data, count)
            costs[mode] = perf_counter()-start
            final = states[mode][-1]['width']
            if mode == 'adaptive':
                count = (final-32)//4
            require(final == (32 if mode == 'small' else 32+4*count), 'unmatched width')
            result[mode] = dict(work=work, final=final)
        tests = exams(seed, live.pupil.meanings, norm)
        for mode in MODES:
            result[mode]['phases'] = evaluate(states[mode], tests)
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, lessons=lessons, arms=result), costs


def contrasts(rows):
    def total(r, mode):
        return sum(p.get('change', 0) for p in r['arms'][mode]['phases'])
    return {'adaptive-'+k: compare(rows, lambda r: total(r, 'adaptive')-total(r, k))
            for k in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
