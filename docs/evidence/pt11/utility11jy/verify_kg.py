"""Reconstruct the KG source-pair choices and withdrawals, without product imports."""
from hashlib import sha256
from itertools import product
from math import isqrt
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
KD = runpy.run_path(str(HERE/'verify_kd.py'))
JY = KD['JY']
wire, fit, dot = KD['wire'], KD['fit'], KD['dot']
PAIRS = list(product(range(5), repeat=2))
RULES = ('off', 'quarter', 'half', 'kd2', 'kd')
MODEL = 'c7923c29760ab23abc3470cf4a5d1caddf191fbb45cf3cbd036c2280c6302b90'
DATA = '2c65a50bf5d7efd4bad7b20d0d91f5027789e93f774e4620fc4cf2e0977b768b'


def select(effects, order):
    """Choose over the feasible set, keeping the incoming indices throughout."""
    table = dict(zip(PAIRS, effects, strict=True))

    def best(candidates, price=1, penalty=True, early=False):
        ranking = []
        for pair in candidates:
            gain, loss = table[pair][2:] if early else table[pair][:2]
            margin = gain - price*loss
            if penalty and gain + loss:
                margin -= isqrt(gain+loss-1) + 1
            if margin > 0:
                key = (-margin, loss, sum(pair), pair[order[0]], pair[order[1]])
                ranking.append((key, pair))
        return min(ranking)[1] if ranking else (0, 0)

    a = best([(k, 0) for k in range(5)])[0]
    b = best([(0, k) for k in range(5)])[1]
    return dict(kg=best(PAIRS), kg2=best(PAIRS, 2), kg4=best(PAIRS, 4),
                raw=best(PAIRS, penalty=False), same=best([(k, k) for k in range(5)]),
                separate=(a, b), early=best(PAIRS, early=True))


def options(model, local, bank, truth):
    ids, x = KD['inputs'](local, bank)
    methods = KD['policies'](model, ids, x)
    _, split, _ = JY['match'](local, bank)
    methods.update(off=(ids, np.zeros_like(ids)), quarter=(ids, 1*(ids >= 0)),
                   half=(ids, 2*(ids >= 0)), halfsplit=(ids, 2*split),
                   oracle=(truth, 2*(truth >= 0)))
    return {name: (bank, truth, pair) for name, pair in methods.items()}


def effect_table(own, arms, extra):
    """Compare every complete pair of heads on the same six new lessons."""
    examples = extra.reshape(-1, extra.shape[-1])
    gold = np.arange(len(examples)) // 6
    first = np.arange(len(examples)) % 6 < 3
    previous = dot(examples, own).argmax(axis=1) == gold
    deltas = []
    for arm in arms:
        by_level = []
        for key in RULES:
            bank, _, (ids, scales) = arm[key]
            by_level.append(np.where((scales > 0)[:, None], bank[ids] * scales[:, None], 0))
        deltas.append(by_level)
    result = []
    for a, b in PAIRS:
        left, right = deltas[0][a], deltas[1][b]
        raw = 4*own + left + right
        active = (left.any(axis=1) | right.any(axis=1)) & raw.any(axis=1)
        head = own.copy()
        if active.any():
            head[active] = JY['unit'](raw[active])
        correct = dot(examples, head).argmax(axis=1) == gold
        gain, loss = correct & ~previous, previous & ~correct
        result.append([int(mask.sum()) for mask in (gain, loss, gain & first, loss & first)])
    return result


def identity(bank):
    return tuple(sorted(row.tobytes() for row in bank.astype('<i4')))


def case(model, old, updated, offers, extra, exam, gold):
    keys = [identity(bank) for bank, _ in offers]
    if len(set(keys)) != 2 or any(identity(local[1]) in keys for local in (old, updated)):
        raise ValueError('repeated KG source')
    order = sorted(range(2), key=keys.__getitem__)
    arms = [options(model, old, *packet) for packet in offers]
    effects = effect_table(old[1], arms, extra)
    selected = select(effects, order)
    later = [options(model, updated, *packet) for packet in offers]
    own = updated[1]
    baseline = dot(exam, own).argmax(axis=1) == gold

    def assess(contributions):
        return JY['measure'](own, exam, gold, baseline, contributions)

    scores = {'own': assess([])}
    for rule in ('quarter', 'half', 'kd', 'kd2', 'halfsplit', 'oracle'):
        scores[rule] = assess([source[rule] for source in later])
    for name, pair in selected.items():
        scores[name] = assess([later[i][RULES[act]] for i, act in enumerate(pair)])
    a, b = selected['separate']
    return dict(effects=effects, order=order, selected=selected, scores=scores,
                first=assess([later[0][RULES[a]]]), single=assess([later[1][RULES[b]]]))


def expected(folder):
    raw = (HERE/'kd_fit.json').read_bytes()
    if sha256(raw).hexdigest() != MODEL:
        raise ValueError('KG requires frozen KD weights')
    x, y, _ = KD['training'](folder)
    model = KD['model_record'](x, y)
    KD['verify_model'](raw, model)
    groups, remote, manifest = JY['JZ']['build'](folder)
    data = wire(manifest)+b'\n'
    if sha256(data).hexdigest() != DATA or data != (HERE/'jz.json').read_bytes():
        raise ValueError('KG study split mismatch')
    distant = [fit(part) for part in np.split(remote, 2, axis=1)]
    schools = []
    for seed in range(27868, 27876):
        draws = [Random('kg-%d-%d' % (seed, i)).sample(list(range(len(g[0]))), 32)
                 for i, g in enumerate(groups)]
        signature = sha256(wire(draws)).hexdigest()
        samples = np.array([group[0][indices] for group, indices in zip(groups, draws, strict=True)],
                           dtype=np.int64)
        teachers = [[fit(block) for block in np.split(samples[s::2, :20], 2, axis=1)]
                    for s in range(2)]
        for side in range(2):
            subset = groups[side::2]
            extra = np.array([group[1][:6] for group in subset], dtype=np.int64)
            test = np.vstack([group[4][:10] for group in subset]).astype(np.int64)
            gold = np.arange(200) // 10
            lessons = samples[side::2, 20:]
            old = KD['local_model'](lessons)
            updated = KD['local_model'](np.concatenate([lessons, extra], axis=1))
            packets = {mode: [] for mode in JY['SIZES']}
            for i in range(2):
                order = Random('kg-map-%d-%d-%d' % (seed, side, i)).sample(list(range(20)), 20)
                for mode, count in JY['SIZES'].items():
                    other = distant[i] if mode == 'far' else teachers[1-side][i]
                    rows = other[order].copy()
                    if mode == 'solo':
                        rows.fill(0)
                    indices = order[:count]
                    rows[:count] = teachers[side][i][indices]
                    truth = np.full(20, -1, dtype=np.int64)
                    truth[indices] = np.arange(count)
                    packets[mode].append((rows, truth))
            cases = {mode: case(model, old, updated, pair, extra, test, gold)
                     for mode, pair in packets.items()}
            schools.append(dict(seed=seed, side=side, draw=signature,
                                cutoff=[old[2], updated[2]], cases=cases))
    return dict(schema='vw-pair-1', published=0, data=DATA, fit=MODEL, schools=schools)


def verify(raw, result):
    if raw != wire(result)+b'\n':
        raise ValueError('KG input, trial, rule, score or withdrawal mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_kg.py KGJSON INPUTDIR')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11KG OK: 16 schools/sides, 112 cases, 2800 trials')
