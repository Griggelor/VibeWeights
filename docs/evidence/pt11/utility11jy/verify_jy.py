"""Reconstruct JY independently from the six JZ sources. No product imports."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
JZ = runpy.run_path(str(HERE/'verify_jz.py'))
JX = runpy.run_path(str(HERE.parent/'transfer11ji'/'verify_jx.py'))
JO, JU = JX['jo'], JX['ju']
dot, unit = JO['products'], JO['normalize']
LEVELS = [0, 1, 2, 4, 8]
SIZES = dict(all=20, half=10, tenth=2, one=1, none=0, far=0, solo=1)


def digest(*arrays):
    mark = sha256()
    for array in arrays:
        mark.update(np.asarray(array, dtype='<i4').tobytes())
    return mark.hexdigest()


def fit(batch):
    """Solve by Cholesky on an exact Gram matrix and check the linear residual."""
    classes, n, width = batch.shape
    x = batch.reshape(-1, width).astype(np.int64)
    gram = dot(x, x)
    system = gram.astype(float)
    system.flat[::len(x)+1] += int(np.trace(gram)) / len(x)
    factor = np.linalg.cholesky(system)
    rhs = np.zeros((len(x), classes))
    rhs[np.arange(len(x)), np.arange(len(x))//n] = 1
    dual = np.linalg.solve(factor.T, np.linalg.solve(factor, rhs))
    if not np.allclose(system @ dual, rhs, rtol=0, atol=1e-11):
        raise ArithmeticError('JY dual residual')
    return unit(np.rint((dual.T @ x.astype(float))*1e9).astype(np.int64))


def prepare(examples):
    def local(block):
        a, b = np.split(block, 2, axis=1)
        return block, fit(block), JU['calibrate'](fit(a), fit(b))
    stages = []
    for r in range(3):
        keep = [k for k in range(examples.shape[1]) if k % 3 != r]
        hold = examples[:, r::3, :]
        labels = np.repeat(np.arange(len(examples)), hold.shape[1])
        stages.append((local(examples[:, keep]), hold.reshape(len(labels), -1), labels))
    return local(examples), stages


def assign(own, offer, cutoff):
    # The optimization sees a canonical row order. Return original wire slots.
    keys = [row.tobytes() for row in offer.astype('<i4')]
    order = sorted(range(len(keys)), key=keys.__getitem__)
    slots = JX['jw']['assign'](own, offer[order], cutoff)
    return [order[slot] if slot >= 0 else -1 for slot in slots]


def match(local, offer):
    samples, own, limit = local
    ids = assign(own, offer, limit)
    votes = JX['votes'](samples, offer, ids)
    return np.array(ids), np.array(votes['split']) >= 0, np.array(votes['mutual']) >= 0


def effects(own, offer, ids, x, y):
    """Re-run argmax over all 20 classes after replacing a single column."""
    result = np.zeros((len(own), 5, 2), dtype=np.int64)
    base = dot(x, own)
    prior = np.argmax(base, axis=1) == y
    used = np.where(ids >= 0)[0]
    if not len(used):
        return result
    for level, scale in enumerate(LEVELS[1:], 1):
        changed = 4*own[used] + scale*offer[ids[used]]
        zero = ~changed.any(axis=1)
        after = unit(changed)
        after[zero] = own[used[zero]]
        columns = dot(x, after)
        for k, i in enumerate(used):
            scores = base.copy()
            scores[:, i] = columns[:, k]
            right = np.argmax(scores, axis=1) == y
            result[i, level] = np.count_nonzero(right & ~prior), np.count_nonzero(prior & ~right)
    return result


def estimate(prepared, offer):
    full, folds = prepared
    tables = defaultdict(lambda: np.zeros((5, 2), dtype=np.int64))
    pools = [[], []]
    for local, exams, gold in folds:
        ids, split, _ = match(local, offer)
        changes = effects(local[1], offer, ids, exams, gold)
        for i, j in enumerate(ids):
            if j >= 0:
                tables[i, j] += changes[i]
                pools[int(split[i])].append(changes[i])
    ids, split, mutual = match(full, offer)
    direct = np.array([tables[i, j] for i, j in enumerate(ids)])
    pooled = np.zeros((2, 5, 2), dtype=np.int64)
    for k in range(2):
        if pools[k]:
            pooled[k] = np.sum(pools[k], axis=0)
    counts = [len(v) for v in pools]
    key = digest(ids, split, mutual, direct, pooled, counts)

    def choose(loss, mode):
        levels = np.zeros(len(ids), dtype=np.int64)
        for i in np.flatnonzero(ids >= 0):
            group = int(split[i])
            surplus = []
            for slot in range(5):
                gain, damage = direct[i, slot].tolist()
                value = gain - damage*loss if mode != 'group' else 0
                if mode != 'single' and counts[group]:
                    gain, damage = pooled[group, slot].tolist()
                    value += Fraction(3*(gain - damage*loss), counts[group])
                surplus.append(value)
            levels[i] = LEVELS[surplus.index(max(surplus))]
        return levels

    rules = {}
    for name, strength in zip(('quarter', 'half', 'ju', 'double'), LEVELS[1:], strict=True):
        rules[name] = ids, strength*(ids >= 0)
    rules['split'] = ids, 4*split
    rules['mutual'] = ids, 4*mutual
    other = np.array(assign(full[1], offer, 214748364))
    rules['fifth'] = other, 4*(other >= 0)
    for name in ['single', 'group', 'jy', 'jy2', 'jy4']:
        rules[name] = ids, choose({'jy2': 2, 'jy4': 4}.get(name, 1), name)
    return key, sum(counts), rules


def incoming(seed, side, source, mode, native, other, far):
    order = Random('jy-map-%d-%d-%d' % (seed, side, source)).sample(list(range(20)), 20)
    n = SIZES[mode]
    pool = far if mode == 'far' else other
    rows = pool[order].copy()
    if mode == 'solo':
        rows.fill(0)
    oracle = np.full(20, -1, dtype=np.int64)
    for pos, index in enumerate(order[:n]):
        rows[pos] = native[index]
        oracle[index] = pos
    return rows, oracle


def measure(own, test, gold, baseline, contributions):
    final = own.copy()
    trace, applied = [], []
    possible = right = 0
    updates = defaultdict(list)
    for bank, truth, (ids, scales) in contributions:
        trace.extend([ids, scales])
        possible += sum(j >= 0 for j in truth.tolist())
        for i, level in enumerate(scales.tolist()):
            if level:
                applied.append(level)
                right += int(truth[i] == ids[i])
                updates[i].append(level * bank[ids[i]])
    for i, values in updates.items():
        total = sum(values, start=4*own[i])
        if total.any():
            final[i] = unit(total[None, :])[0]
    scores = dot(test, final)
    answers = np.argmax(scores, axis=1)
    correct = answers == gold
    tied = np.count_nonzero(scores == np.max(scores, axis=1)[:, None], axis=1) > 1
    counts = [int(np.count_nonzero(v)) for v in (correct, correct & ~baseline, baseline & ~correct, tied)]
    return [*counts, len(applied), right, possible, *[applied.count(s) for s in LEVELS[1:]],
            digest(final, answers, *trace)]


def phase(lessons, offered, test, gold):
    prepared = prepare(lessons)
    _, own, cutoff = prepared[0]
    before = np.argmax(dot(test, own), axis=1) == gold
    local = measure(own, test, gold, before, [])
    cases = {}
    for mode, offers in offered.items():
        evidence, observed = [], []
        methods = defaultdict(list)
        for bank, truth in offers:
            key, size, rules = estimate(prepared, bank)
            evidence.append(key)
            observed.append(size)
            rules['oracle'] = truth, 4*(truth >= 0)
            for name, pair in rules.items():
                methods[name].append((bank, truth, pair))
        scores = {name: measure(own, test, gold, before, packets)
                  for name, packets in methods.items()}
        scores['own'] = local
        retained = measure(own, test, gold, before, methods['jy'][1:])
        cases[mode] = dict(evidence=evidence, observed=observed, scores=scores,
                           single=retained, none=local)
    return dict(cutoff=cutoff, cases=cases)


def expected(folder):
    groups, remote, manifest = JZ['build'](folder)
    archive = JZ['wire'](manifest)+b'\n'
    if (HERE/'jz.json').read_bytes() != archive:
        raise ValueError('incompatible JZ data record')
    distant = [fit(x) for x in np.split(remote, 2, axis=1)]
    schools = []
    for seed in range(27852, 27860):
        draws = [Random('jy-%d-%d' % (seed, i)).sample(list(range(len(g[0]))), 32)
                 for i, g in enumerate(groups)]
        signature = sha256(JZ['wire'](draws)).hexdigest()
        examples = np.array([group[0][choice] for group, choice in zip(groups, draws, strict=True)],
                            dtype=np.int64)
        teachers = [[fit(block) for block in np.split(examples[s::2, :20], 2, axis=1)]
                    for s in range(2)]
        for side in range(2):
            offered = {}
            for mode in SIZES:
                offered[mode] = [incoming(seed, side, i, mode, teachers[side][i],
                                          teachers[1-side][i], distant[i]) for i in range(2)]
            selected = groups[side::2]
            exam = np.concatenate([g[2][:10] for g in selected]).astype(np.int64)
            gold = np.arange(200) // 10
            local = examples[side::2, -12:]
            extra = np.array([g[1][:6] for g in selected], dtype=np.int64)
            revised = np.concatenate([local, extra], axis=1)
            phases = [phase(x, offered, exam, gold) for x in (local, revised)]
            schools.append(dict(seed=seed, side=side, draw=signature, phases=phases))
    return dict(schema='vw-utility-1', published=0, data=sha256(archive).hexdigest(), schools=schools)


def verify(raw, result):
    if raw != JZ['wire'](result)+b'\n':
        raise ValueError('JY source, fold estimate, assignment, head or outcome mismatch')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: verify_jy.py RECORD INPUT_DIRECTORY')
    verify(Path(sys.argv[1]).read_bytes(), expected(sys.argv[2]))
    print('PT11JY OK: 16 schools/sides, 32 phases, 224 cases, 448 evidence tables')
