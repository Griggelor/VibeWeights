"""Recompute the clock workload and all rows using the historical batch references."""
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/judge11jc'
ref = runpy.run_path(str(HERE/'verify_je.py'))
v, digest, sign = (ref[k] for k in ('v', 'digest', 'sign'))


def case(seed, mode, supplied, gated, model):
    w = ref['words'][0]
    own, pair, _, rule, *_ = v['course'](seed, w, 23, 'tail', False, True)
    occupied = Random(f'is-slots-{seed}-{w}').sample(range(2**23), 512)
    points = [tuple(1 if c == '1' else -1 for c in f'{i:023b}'[::-1])
              for i in Random(f'je-long-{seed}').sample(range(2**23), 512) if i not in occupied][:192]
    steps = [(x, None if j%13 == 7 else sign(rule, x)*(-1 if j >= 80 else 1)*(-1 if j%19 == 11 else 1))
             for j, x in enumerate(points)]
    offers = pair if supplied else ()
    trace, results = [], []
    sums = [0]*5
    previous, retained = None, 0
    due = list(range(192))
    if mode == 'blocks':
        due = [j-j%3+(2 if j%3 else 3) for j in due]
    if mode == 'hole':
        due[0] = 192
    for i in range(193):
        if mode == 'blocks' and i in (43, 117):
            offers = offers[1:]
            previous, retained = None, 0
        closed = [steps[j] for j in range(i) if i == 192 or due[j] < i]
        if gated:
            scores = v['evidence'](own, offers, closed)[0]
            credits = v['credits'](model[0], scores)
            prior = v['normal'](v['combine'](own, offers, credits))
            row = v['transform'](own, offers, closed, credits, True)[1]
        else:
            prior = None
            row = v['io']['simulate'](own, offers, closed)[1]
        if i == 192:
            return results, digest(row)
        trace.append((row, int(sign(row, points[i]) < 0)))
        front = next((j for j in range(i) if due[j] >= i), i)
        ready = sum(y is not None for _, y in steps[:front])
        known = sum(y is not None for _, y in closed)
        reset = retained if prior != previous else 0
        work = (len(closed), known, known-ready, known-retained+reset, reset)
        sums = [a+b for a, b in zip(sums, work, strict=True)]
        previous, retained = prior, ready
        if i+1 in (32, 96, 192):
            results.append((i+1, digest(trace), sums))


def check(runs, results, end):
    if len(runs) != 3:
        raise ValueError('incomplete measurements')
    for run in runs:
        if set(run) != {'full', 'incremental'}:
            raise ValueError('missing comparator')
        for mode, (records, final) in run.items():
            if end != final:
                raise ValueError('wrong final row')
            for entry, (n, marker, counts) in zip(records, results, strict=True):
                expected = counts if mode == 'incremental' else [*counts[:3], counts[1], 0]
                if (entry['n'], entry['cost'], entry['trace']) != (n, expected, marker):
                    raise ValueError('wrong benchmark steps, costs or applied weights')
                for k in ('wall_ns', 'cpu_ns', 'retained', 'checkpoint'):
                    if type(entry[k]) is not int or entry[k] <= 0:
                        raise ValueError('missing clock or memory reading')


def verify():
    model = ref['calibration']()
    data = json.loads((HERE/'je_clock.json').read_bytes())
    if data['schema'] != 'vw-online-clock-1' or len(data['groups']) != 8:
        raise ValueError('incomplete clock archive')
    for j, (seed, parameters, runs) in enumerate(data['groups']):
        mode = ('now', 'now', 'blocks', 'hole')[j%4]
        supplied = j%4 in (1, 2)
        gated = j >= 4
        if seed != 26776+j or parameters != ['gate_if' if gated else 'if', mode, supplied]:
            raise ValueError('unexpected benchmark case')
        check(runs, *case(seed, mode, supplied, gated, model))


if __name__ == '__main__':
    verify()
    print('JE clock workloads verified, elapsed times and storage not reconstructed')
