"""Reconstruct the PT11KD value model from prior tasks. No product imports."""
from hashlib import sha256
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
JY = runpy.run_path(str(HERE/'verify_jy.py'))
JU = JY['JU']
wire, fit, dot = JY['JZ']['wire'], JY['fit'], JY['dot']


def local_model(examples):
    mid = examples.shape[1]//2
    threshold = JU['calibrate'](fit(examples[:, :mid]), fit(examples[:, mid:]))
    return examples, fit(examples), threshold


def inputs(local, bank):
    examples, model, cutoff = local
    ids, split, mutual = JY['match'](local, bank)
    selected = np.flatnonzero(ids >= 0)
    scores = dot(model, bank)
    within = dot(model, model)
    response = dot(examples.sum(axis=1), bank)
    n, size = examples.shape[:2]
    norm = 32768**2
    rows = []
    for i in selected.tolist():
        j = int(ids[i])
        value = int(scores[i, j])
        col = max(scores[k, j] for k in range(n) if k != i)
        row = max(scores[i, k] for k in range(n) if k != j)
        closest = max(within[i, k] for k in range(n) if k != i)
        rows.append([value/norm, (value-cutoff)/norm, (value-col)/norm, (value-row)/norm,
                     int(split[i]), int(mutual[i]), len(selected)/n, int(split.sum())/n,
                     size/20, closest/norm, response[i, j]/(size*32768*1024)])
    return ids, np.asarray(rows, dtype=float).reshape(-1, 11)


def draw(name, seed, train):
    rng = Random('kd-lesson-%s-%d' % (name, seed))
    categories = rng.sample([i for i, block in enumerate(train) if len(block) >= 36], 40)
    slots = [rng.sample(list(range(len(train[k]))), 36) for k in categories]
    bank = np.stack([train[k][idx] for k, idx in zip(categories, slots, strict=True)])
    order = Random('kd-offer-%s-%d' % (name, seed)).sample(list(range(20)), 20)
    teachers = [fit(part[:, :10])[order] for part in np.split(bank, 2)]
    cases = bank[:20, 28:36].reshape(160, -1)
    gold = np.arange(160)//8
    for width in (12, 18):
        local = local_model(bank[:20, 10:10+width])
        for common in (20, 10, 2, 1, 0):
            received = np.concatenate([teachers[0][:common], teachers[1][common:]])
            links, features = inputs(local, received)
            effects = JY['effects'](local[1], received, links, cases, gold)
            outcomes = effects[links >= 0, 1:].reshape(-1, 8)
            yield width, common, features, outcomes


def design(z, width):
    if width == 1:
        return np.ones((len(z), 1))
    columns = [np.ones(len(z)), *z.T]
    if width == 78:
        columns.extend(z[:, i]*z[:, j] for i in range(11) for j in range(i, 11))
    return np.column_stack(columns)


def solve(x, y):
    """Augment with explicit penalty rows. No normal equations or inverse."""
    center = x.mean(axis=0)
    spread = np.sqrt(((x-center)**2).mean(axis=0))
    spread[spread == 0] = 1
    z = (x-center)/spread
    models = {}
    for p in (1, 12, 78):
        features = design(z, p)
        penalty = np.eye(p)[1:] * np.sqrt(len(x)/100)
        target = np.concatenate([y, np.zeros((p-1, 8))])
        matrix = np.concatenate([features, penalty])
        estimate, _, rank, _ = np.linalg.lstsq(matrix, target, rcond=None)
        if rank != p or not np.allclose(matrix.T @ (matrix @ estimate-target), 0, atol=1e-6):
            raise ArithmeticError('KD least-squares residual')
        models[p] = estimate
    return center, spread, models


def training(folder):
    sets = JU['prepared'](folder)
    x, y, sizes = [], [], []
    for name in ('clinc', 'bank'):
        for seed in range(81000, 81012):
            for width, common, features, outcomes in draw(name, seed, sets[name][0]):
                x.append(features)
                y.append(outcomes)
                sizes.append([name, seed, width, common, len(features)])
    return np.vstack(x), np.vstack(y), sizes


def model_record(x, y):
    center, spread, models = solve(x, y)

    def quantize(values):
        return np.rint(values * 100000000).astype(np.int64).tolist()
    return dict(schema='vw-estimator-1', published=0, rows=len(x), outcomes=y.sum(axis=0).tolist(),
                center=quantize(center), scale=quantize(spread), linear=quantize(models[12]),
                quadratic=quantize(models[78]))


def verify_model(raw, model):
    if raw != wire(model) + b'\n':
        raise ValueError('KD counts, calibration, coefficients or metadata mismatch')


def policies(model, ids, x):
    """Use the archived decimal coefficients and work in extended precision."""
    center = np.asarray(model['center'], dtype=np.longdouble) / 10**8
    scale = np.asarray(model['scale'], dtype=np.longdouble) / 10**8
    averages = np.asarray(model['outcomes'], dtype=np.longdouble) / model['rows']
    z = (x - center) / scale
    forecasts = {'constant': np.tile(averages, (len(x), 1))}
    for key, width in [('linear', 12), ('quadratic', 78)]:
        weights = np.array(model[key], dtype=np.longdouble) / 10**8
        forecasts[key] = design(z, width) @ weights
    methods = {}
    for key, values in forecasts.items():
        rounded = np.rint(np.clip(values, 0, None) * 10**6).astype(np.int64)
        for loss in ([1, 2, 4] if key == 'quadratic' else [1]):
            gains = rounded[:, ::2] - loss * rounded[:, 1::2]
            winner = np.argmax(np.column_stack([np.zeros(len(x), dtype=np.int64), gains]), axis=1)
            amounts = np.zeros(len(ids), dtype=np.int64)
            amounts[ids >= 0] = np.asarray(JY['LEVELS'])[winner]
            name = {1: 'kd', 2: 'kd2', 4: 'kd4'}[loss] if key == 'quadratic' else key
            methods[name] = ids, amounts
    return methods


def phase(model, local, offers, exam, gold):
    prepared = JY['prepare'](local)
    full, _ = prepared
    _, own, threshold = full
    baseline = dot(exam, own).argmax(axis=1) == gold

    def assess(contributions):
        return JY['measure'](own, exam, gold, baseline, contributions)

    cases = {}
    for mode, pair in offers.items():
        groups = {}
        for bank, truth in pair:
            _, _, jy = JY['estimate'](prepared, bank)
            slots, features = inputs(full, bank)
            if not np.array_equal(slots, jy['jy'][0]):
                raise ValueError('incompatible KD and JY assignment')
            rules = policies(model, slots, features)
            rules.update({key: jy[key] for key in ('quarter', 'half', 'ju', 'double', 'split', 'jy')})
            rules['halfsplit'] = slots, jy['split'][1]//2
            rules['oracle'] = truth, 2*(truth >= 0)
            for name, result in rules.items():
                groups.setdefault(name, []).append((bank, truth, result))
        scores = {name: assess(inputs_) for name, inputs_ in groups.items()}
        scores['own'] = assess([])
        cases[mode] = dict(scores=scores, single=assess(groups['kd'][1:]), none=assess([]))
    return dict(cutoff=threshold, cases=cases)


def expected(folder, model):
    groups, remote, manifest = JY['JZ']['build'](folder)
    jz = wire(manifest)+b'\n'
    if (HERE/'jz.json').read_bytes() != jz:
        raise ValueError('KD split differs from JZ')
    distant = [fit(block) for block in np.split(remote, 2, axis=1)]
    schools = []
    for seed in range(27860, 27868):
        draws = [Random('kd-%d-%d' % (seed, i)).sample(list(range(len(g[0]))), 32)
                 for i, g in enumerate(groups)]
        signature = sha256(wire(draws)).hexdigest()
        examples = np.array([g[0][choice] for g, choice in zip(groups, draws, strict=True)],
                            dtype=np.int64)
        teachers = [[fit(block) for block in np.split(examples[s::2, :20], 2, axis=1)]
                    for s in range(2)]
        for side in range(2):
            offers = {name: [] for name in JY['SIZES']}
            for i in range(2):
                order = Random('kd-map-%d-%d-%d' % (seed, side, i)).sample(list(range(20)), 20)
                for name, k in JY['SIZES'].items():
                    other = distant[i] if name == 'far' else teachers[1-side][i]
                    rows = other[order].copy()
                    if name == 'solo':
                        rows.fill(0)
                    rows[:k] = teachers[side][i][order[:k]]
                    truth = np.full(20, -1, dtype=np.int64)
                    truth[order[:k]] = np.arange(k)
                    offers[name].append((rows, truth))
            selected = groups[side::2]
            exam = np.concatenate([g[3][:10] for g in selected]).astype(np.int64)
            gold = np.arange(200) // 10
            local = examples[side::2, -12:]
            extra = np.array([g[1][:6] for g in selected], dtype=np.int64)
            revised = np.concatenate([local, extra], axis=1)
            early = {name: offers[name] for name in ('half', 'none')}
            phases = [phase(model, local, early, exam, gold), phase(model, revised, offers, exam, gold)]
            schools.append(dict(seed=seed, side=side, draw=signature, phases=phases))
    return dict(schema='vw-assess-1', published=0, data=sha256(jz).hexdigest(),
                fit=sha256(wire(model)+b'\n').hexdigest(), schools=schools)


def verify(raw, result):
    if raw != wire(result)+b'\n':
        raise ValueError('KD inputs, strength, withdrawal or prediction mismatch')


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        raise SystemExit('usage: verify_kd.py KDFIT INPUT_DIR [KDJSON]')
    features, outcomes, _ = training(sys.argv[2])
    model = model_record(features, outcomes)
    verify_model(Path(sys.argv[1]).read_bytes(), model)
    print('PT11KD fit OK:', len(features), 'training rows')
    if len(sys.argv) == 4:
        verify(Path(sys.argv[3]).read_bytes(), expected(sys.argv[2], model))
        print('PT11KD OK: 16 schools/sides, 32 phases, 144 cases')
