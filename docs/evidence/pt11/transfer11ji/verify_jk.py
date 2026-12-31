"""Rebuild all JK actions, states, training outcomes and costs with integer references."""
from pathlib import Path
from random import Random
import runpy

HERE = Path(__file__).resolve().parent
je = runpy.run_path(str(HERE.parent/'judge11jc'/'verify_je.py'))
v = je['v']
normal, sign, wire, digest, bits = (v[k] for k in ('normal', 'sign', 'wire', 'digest', 'bits'))
arms = ('if', 'gate_if', 'frozen', 'four', 'double', 'conflict', 'learned')
cells = ((9, False, False), (23, False, False), (23, True, False), (23, True, True))


def replay(base, events):
    zero = (0,)*len(base)
    warm, other, cold = base, tuple(-z for z in base), zero
    fixed = other
    recent = []
    mass = (4, 8, 1, 1, 1, 1)
    for x, y in (*events, (None, None)):
        tail = tuple(map(sum, zip(*recent[-4:]))) if recent else zero
        panel = (base, warm, fixed, other, cold, tail)
        if x is None:
            return v['lin'](tuple(map(normal, panel)), mass)
        mass = v['mix'](mass, [sign(r, x) == y for r in panel], 384)
        step = tuple(y*z for z in x)
        recent.append(step)
        warm, other, cold = (v['proj'](a, step) for a in (warm, other, cold))


def build(first, donors, events, gates):
    if events is None:
        return normal(v['gp'](v['axis'](first), len(first), donors))
    features = v['evidence'](first, donors, events)[0]
    return normal(v['combine'](first, donors, v['credits'](gates, features)))


def course(seed, word, cell, foreign, gates, policy, training=False):
    width, withdraw, delayed = cell
    first, donors, visits, start, end, _, _, _, _, extra, _ = v['course'](
        seed, word, width, 'flat' if width == 9 else 'tail', False, foreign)
    n = len(visits)
    events = visits+tuple(v['lessons'](extra, end))
    target = [y if seed % 8 not in (6, 7) else sign(start if i < n//3 else end, x)
              for i, (x, y) in enumerate(events)]
    survivor = donors[1-Random(f'ix-cut-{seed}-{word}').randrange(2)]
    due = [3*(i//3)+(2 if i%3 else 3) if delayed else i for i in range(len(events))]
    bases, rows = {}, {}
    observations = []
    for i in range(len(events)+1):
        pool = donors
        if withdraw and i >= 3*n//4:
            pool = (survivor,) if i < n+2 else ()
        obs = tuple(p for j, p in enumerate(events) if p[1] is not None
                    and (due[j] < i or i == len(events)))
        state = -1
        if pool and obs:
            x, y = obs[-1]
            correct = [sign(r, x) == y for r in pool]
            state = (3 if len(obs) > 4 else 0)+(1 if all(correct) else 2 if any(correct) else 0)
        observations.append((pool, obs, state))

    def solve(arm):
        answers, costs, weights = [], [], []
        previous, used, rated, old = None, (), None, None
        for i, (pool, obs, state) in enumerate(observations):
            if previous != pool:
                previous, used, rated, old = pool, (), None, None
            m = len(obs)
            update = False
            if arm != 'if' and pool:
                if rated is None:
                    update = True
                elif arm in ('gate_if', 'four'):
                    update = m-len(rated) >= (1 if arm == 'gate_if' else 4)
                elif m and m//2 >= len(rated):
                    update = arm == 'double' or (arm == 'conflict' and state in (2, 5))
                    if arm == 'learned':
                        update = bool(policy[state])
            if update:
                rated = obs
            key = pool, (None if arm == 'if' else rated or ())
            if key not in bases:
                bases[key] = build(first, *key, gates)
            base = bases[key]
            if (base, obs) not in rows:
                rows[base, obs] = replay(base, obs)
            row = rows[base, obs]
            weights.append(row)
            if i == len(events):
                break
            gain = len(used) if old == base and obs[:len(used)] == used else 0
            costs.append((m, m-gain, int(update), int(old is not None and old != base), state))
            answers.append(sign(row, events[i][0]))
            used, old = obs, base
        return (bits(z < 0 for z in answers),
                bits(z == t for z, (_, t) in zip(answers, events, strict=True)),
                tuple(map(sum, zip(*costs, strict=True)))[:4], digest((weights, costs)),
                tuple(row[-1] for row in costs))

    outcomes = [solve(a) for a in (arms[1:3] if training else arms)]
    known = bits(t is not None for _, t in events)
    if training:
        return outcomes, known
    answers, rights, work, proofs, _ = zip(*outcomes, strict=True)
    return (len(events), bits(z < 0 for z in target), known, answers, rights), work, proofs


def training(gates, seeds=range(26784, 26848)):
    table = [[0, 0, 0] for _ in range(6)]
    logs = []
    for seed in seeds:
        for word in v['W']:
            pair, mask = course(seed, word, cells[0], True, gates, None, True)
            logs.append(pair)
            for i, state in enumerate(pair[1][-1]):
                if state != -1 and mask & (1 << i):
                    change = ((pair[0][1] >> i) & 1)-((pair[1][1] >> i) & 1)
                    table[state][{1: 0, -1: 1, 0: 2}[change]] += 1
    work = [[sum(p[k][2][j] for p in logs) for j in range(4)] for k in range(2)]
    return dict(counts=table, policy=[int(w-l > 0) for w, l, _ in table], work=work, trace=digest(logs))


def trial(seed, cell, foreign, gates, policy):
    data = [course(seed, w, cell, foreign, gates, policy) for w in v['W']]
    logs, work, proofs = zip(*data, strict=True)
    costs = [[sum(t[k][j] for t in work) for j in range(4)] for k in range(len(arms))]
    return seed, logs, costs, digest(proofs)


def check(actual, expected):
    if wire(actual) != wire(expected):
        raise ValueError('different JK training, actions, work or trace')


def verify():
    gates = je['calibration']()[0]
    trained = training(gates)
    panels = []
    for start in (26848, 26880, 26944, 26976):
        foreign = start < 26944
        for cell in cells if foreign else (cells[1],):
            trials = [trial(i, cell, foreign, gates, trained['policy']) for i in range(start, start+32)]
            panels.append((start, cell, trials))
    result = dict(schema='vw-refresh-1', published=0, calibration=je['BASE'],
                  arms=arms, trained=trained, panels=panels)
    if wire(result)+b'\n' != (HERE/'jk.json').read_bytes():
        raise ValueError('different JK archive')


if __name__ == '__main__':
    verify()
    print('JK verified 7168 training actions and 125440 transfer actions')
