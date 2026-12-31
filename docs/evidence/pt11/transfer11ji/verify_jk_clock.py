"""Recompute the workload and row signatures. Clock and retained bytes are observations."""
import json
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
r = runpy.run_path(str(HERE/'verify_jk.py'))
v, je, wire = r['v'], r['je'], r['wire']
modes = ('if', 'gate_if', 'double', 'learned', 'full', 'je_if')


def course(seed):
    word = v['W'][0]
    own, sources, _, start, *_ = v['course'](seed, word, 23, 'tail', False, True)
    occupied = set(Random(f'is-slots-{seed}-{word}').sample(range(2**23), 512))
    draws = Random(f'je-long-{seed}').sample(range(2**23), 512)
    points = [tuple(1 if z & (1 << j) else -1 for j in range(23)) for z in draws if z not in occupied]
    steps = []
    for i, x in enumerate(points[:128]):
        target = v['sign'](start, x)*(-1 if i >= 80 else 1)*(-1 if i % 19 == 11 else 1)
        steps.append((x, None if i % 13 == 7 else target))
    return word, own, sources, tuple(steps)


def calculate(seed, gap, policy):
    word, own, sources, steps = course(seed)
    gates, motion = je['calibration']()
    gp = r['build'](own, sources, None, gates)
    cache, priors = {}, {}

    def solve(mode):
        scheme = 'learned' if mode == 'full' else 'if' if mode == 'je_if' else mode
        rated = None
        work = count = used = 0
        old = None
        trace, rows, history = [], [], []
        for i in range(129):
            data = tuple((x, y) for x, y in steps[:i] if y is not None and (i == 128 or not gap or x != steps[0][0]))
            n = len(data)
            if scheme == 'if':
                base = gp
            else:
                update = rated is None or (scheme == 'gate_if' and n > len(rated))
                if not update and n and n//2 >= len(rated):
                    x, y = data[-1]
                    hits = sum(v['sign'](a, x) == y for a in sources)
                    state = 3*int(n > 4)+(0, 2, 1)[hits]
                    update = scheme == 'double' or bool(policy[state])
                if update:
                    rated = data
                    count += 1
                if rated not in priors:
                    priors[rated] = r['build'](own, sources, rated, gates)
                base = priors[rated]
            if (base, data) not in cache:
                cache[base, data] = r['replay'](base, data)
            row = cache[base, data]
            if i == 128:
                return rows, v['digest'](row)
            work += n-(used if old == base and mode != 'full' and not (gap and mode == 'je_if') else 0)
            used, old = n, base
            x, y = steps[i]
            answer = v['sign'](row, x)
            trace.append((row, int(answer < 0)))
            state = ('pending' if gap and not i else 'missing' if y is None
                     else 'correct' if y == answer else 'wrong')
            history.append((f'{i:032x}', x, int(answer < 0), state))
            if i+1 in (32, 64, 128):
                pairs = tuple(zip(('a', 'b'), sources, strict=True))
                body = ('vw-live-1', word, own, pairs, gates, motion, history)
                if mode == 'je_if':
                    pack = ('vw-online-1', 'if', v['io']['FIT'], True, body)
                else:
                    at = [j for j, p in enumerate(steps[:i]) if p in rated] if rated is not None else None
                    pack = ('vw-refresh-1', scheme, v['io']['FIT'], policy, mode != 'full', at, body)
                rows.append(dict(n=i+1, projected=work, ratings=count,
                                 trace=v['digest'](trace), checkpoint=len(wire(pack))))

    return {mode: solve(mode) for mode in modes}


def check(run, expected):
    measured = ('cpu_ns', 'wall_ns', 'retained')
    stripped = {}
    for mode, (records, final) in run.items():
        rows = []
        for point in records:
            if any(type(point.get(k)) is not int or point[k] <= 0 for k in measured):
                raise ValueError('missing or invalid resource observation')
            rows.append({k: x for k, x in point.items() if k not in measured})
        for key in measured[:2]:
            if any(a[key] >= b[key] for a, b in zip(records, records[1:])):
                raise ValueError('non-increasing clock')
        stripped[mode] = rows, final
    r['check'](stripped, expected)


def verify():
    data = json.loads((HERE/'jk_clock.json').read_bytes())
    policy = json.loads((HERE/'jk.json').read_bytes())['trained']['policy']
    if (data['schema'] != 'vw-refresh-clock-1' or data['published'] != 0
            or data['policy'] != policy or len(data['groups']) != 4):
        raise ValueError('invalid clock report')
    for j, (seed, gap, runs) in enumerate(data['groups']):
        if seed != 26912+j//2 or gap is not bool(j%2) or len(runs) != 3:
            raise ValueError('missing run')
        expected = calculate(seed, gap, policy)
        for run in runs:
            check(run, expected)
        for key in ('cpu_ns', 'wall_ns', 'retained', 'trace', 'projected', 'ratings', 'checkpoint'):
            forged = json.loads(wire(runs[0]))
            forged['learned'][0][0][key] = 0
            try:
                check(forged, expected)
            except ValueError:
                continue
            raise ValueError('mutation undetected')


if __name__ == '__main__':
    verify()
    print('JK clocks verified 72 trajectories, 216 checkpoints, 28 mutations')
