"""CF1/2. Compare isolated corrections and replay a selective withdrawal."""
import argparse
import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile

import numpy as np
import separate11bz as bz
from vibeweights.campus11au import Learner
from vibeweights.revise11cf import ARMS, answers, apply, replay, revoke, space

SEEDS = range(132800, 132805)
HISTORY = ('A', 'AB', 'ABC', 'AC')
OBJECTS = np.repeat(np.arange(bz.N), 16)
MOVES = np.tile(np.arange(16), bz.N)


def design(seed, mixed):
    facts, held, seen, _ = bz.world(seed)
    groups = np.stack([np.flatnonzero(facts == i) for i in range(4)])
    targets = groups[:3, 0]
    known = ~np.isin(np.arange(bz.N), groups[:, -1])
    fit = known[OBJECTS] & ~(np.isin(OBJECTS, targets) & (MOVES >= 12))
    basis = np.eye(bz.WIDTH)
    if mixed:
        rng = np.random.default_rng(seed+700000)
        basis = np.linalg.qr(rng.normal(size=basis.shape))[0]
    log = tuple((i+1, int(obj), next(j for j in range(4) if j not in (facts[obj], held[obj])))
                for i, obj in enumerate(targets))
    return facts, held, seen, groups[:, 1:4], known, fit, basis, log


def train(seed, facts, seen, fit, basis):
    closed, y = bz.examples(facts, np.full((bz.N, 1), -1))
    opened, z = bz.examples(facts, seen)
    x = np.vstack((closed[fit], opened[fit.repeat(3)])) @ basis
    labels = np.r_[y[fit], z[fit.repeat(3)]]
    model = Learner(bz.WIDTH, 4, seed+200000, hidden=128)
    rng = np.random.default_rng(seed+100000)
    for _ in range(96):
        order = rng.permutation(len(labels))
        for start in range(0, len(order), 256):
            batch = order[start:start+256]
            model.learn(x[batch], labels[batch])
    return tuple(model.w)


def prepare(seed, mixed, base):
    facts, held, seen, anchors, known, _, basis, log = design(seed, mixed)
    eligible = known & ~np.isin(np.arange(bz.N), [e[1] for e in log])
    ctx = space(basis[:bz.N], anchors, eligible, basis[-8]+basis[-4], base, seed+900000)
    closed, y = bz.examples(facts, np.full((bz.N, 1), -1))
    explicit, z = bz.examples(facts, held[:, None])
    supplied, seen_y = bz.examples(facts, seen)
    queries = (ctx.keys, np.vstack((closed, explicit, supplied)) @ basis,
               np.r_[OBJECTS, OBJECTS, OBJECTS.repeat(3)], np.arange(len(y)*5) >= len(y))
    return ctx, log, queries, (facts, known, y, z, ctx.keys @ base[0], seen_y)


def score(original, actual, material, log, withdrawn):
    facts, known, y, z, features, seen_y = material
    before, prior, old_seen = np.split(original, [len(y), 2*len(y)])
    after, current, new_seen = np.split(actual, [len(y), 2*len(y)])
    ids = [e[1] for e in log]
    active = np.isin(OBJECTS, ids)
    others = known[OBJECTS] & ~active
    unknown = ~known[OBJECTS]
    goal = y.copy()
    nearest = []
    for _, obj, target in log:
        select = OBJECTS == obj
        goal[select] = (y[select] - facts[obj] + target) % 4
        dist = np.linalg.norm(features-features[obj], axis=1)
        dist[~known | np.isin(np.arange(bz.N), ids)] = np.inf
        nearest.append(dist.argmin())

    def pair(hit, mask):
        return [int(np.count_nonzero(hit & mask)), int(mask.sum())]

    def lost(mask):
        return pair(after != y, mask & (before == y))

    def overridden(mask):
        return pair(current != z, mask & (prior == z))

    result = dict(known=pair(after == goal, active & (MOVES < 12)),
                  held=pair(after == goal, active & (MOVES >= 12)),
                  source=lost(others & np.isin(facts[OBJECTS], facts[ids])),
                  destination=lost(others & np.isin(facts[OBJECTS], [e[2] for e in log])),
                  nearest=lost(np.isin(OBJECTS, nearest)), others=lost(others),
                  conflict=overridden(active), explicit=overridden(others),
                  unseen=overridden(unknown), drift=pair(after != before, unknown))
    result['seen_loss'] = pair(new_seen != seen_y, active.repeat(3) & (old_seen == seen_y))
    result['seen_switch'] = pair(new_seen != old_seen, active.repeat(3))
    result['conflict_switch'] = pair(current != prior, active)
    if withdrawn is not None:
        result['withdrawn'] = lost(OBJECTS == withdrawn)
    for seq, obj, _ in log:
        for name, mask in [('known', MOVES < 12), ('held', MOVES >= 12)]:
            result[f'{seq}_{name}'] = pair(after == goal, (OBJECTS == obj) & mask)
    return result


def pack(states, log):
    arrays = {'log': np.asarray(log, dtype=np.uint8).reshape(-1, 3)}
    for arm, (weights, table) in states.items():
        arrays[arm] = np.asarray(sorted(table.items()), dtype=np.uint8).reshape(-1, 2)
        for i, w in enumerate(weights):
            arrays[arm+str(i)] = w
    return arrays


def check(snapshot, reference):
    if set(snapshot) != set(reference):
        raise ValueError('incomplete snapshot')
    for key, expected in reference.items():
        item = snapshot[key]
        if (item.shape != expected.shape or item.dtype != expected.dtype
                or item.tobytes() != expected.tobytes() or not np.isfinite(item).all()):
            raise ValueError('checkpoint mismatch: '+key)


def resume(root, stage):
    """Load a persisted state in a new interpreter, verify it, then advance."""
    for mixed in (False, True):
        for seed in SEEDS:
            path = root / f'{seed}-{mixed}'
            with np.load(path / 'base.npz', allow_pickle=False) as data:
                base = tuple(data[f'arr_{i}'] for i in range(4))
            ctx, events, queries, material = prepare(seed, mixed, base)
            if stage == 0:
                states = {arm: (base, {}) for arm in ARMS}
                log = ()
            else:
                name = HISTORY[stage-1]
                # Independent reference, built without the saved journal or weights.
                expected = tuple(events['ABC'.index(letter)] for letter in name)
                ref = {arm: replay(base, ctx, arm, expected) for arm in ARMS}
                with np.load(path / (name+'.npz'), allow_pickle=False) as data:
                    check(data, pack(ref, expected))
                    states = {arm: (tuple(data[arm+str(i)] for i in range(4)),
                                    dict(data[arm].tolist())) for arm in ARMS}
                    log = tuple(map(tuple, data['log'].tolist()))
                before = answers(base, {}, *queries)
                rows = {}
                for arm, (ws, table) in states.items():
                    actual = answers(ws, table, *queries)
                    withdrawn = events[1][1] if name == 'AC' else None
                    item = score(before, actual, material, log, withdrawn)
                    item['changed'] = sum(int(np.count_nonzero(w != v))
                                          for w, v in zip(ws, base, strict=True))
                    rows[arm] = item
                mask = material[1][OBJECTS]
                baseline = [int(((p == y) & mask).sum())
                            for p, y in zip(np.split(before[:2*len(mask)], 2), material[2:4], strict=True)]
                report = dict(seed=seed, baseline=baseline, verified=True, arms=rows,
                              revisions=log, base_bytes=sum(w.nbytes for w in base))
                (path / (name+'.json')).write_text(json.dumps(report))
            if stage == len(HISTORY):
                continue
            if stage == 3:
                log = revoke(log, 2, bz.N)
                states = {arm: replay(base, ctx, arm, log) for arm in ARMS}
            else:
                event = events[stage]
                log = (*log, event)
                states = {arm: apply(*state, arm, ctx, event) for arm, state in states.items()}
            np.savez(path / (HISTORY[stage]+'.npz'), **pack(states, log))


def summarize(rows):
    if [r['seed'] for r in rows] != list(SEEDS) or not all(r['verified'] for r in rows):
        raise ValueError('missing or duplicate run')
    baseline = np.sum([r['baseline'] for r in rows], axis=0).tolist()
    denominator = len(rows)*92*16
    eligible = 20*min(baseline) >= 19*denominator
    totals = {}
    for arm in ARMS:
        data = [r['arms'][arm] for r in rows]
        metrics = {k: np.sum([r[k] for r in data], axis=0).tolist() for k in data[0]}
        failed = []
        for key, counts in metrics.items():
            if key in ('changed', 'drift', 'seen_loss', 'seen_switch', 'conflict_switch') or key[0].isdigit():
                continue
            n, d = counts
            if not d or (20*n < 19*d if key in ('known', 'held') else 100*n > d):
                failed.append(key)
        totals[arm] = dict(metrics=metrics, failed=failed, passed=eligible and not failed)
    return dict(baseline=baseline, denominator=denominator, eligible=eligible,
                totals=totals, rows=rows)


def run(root):
    for mixed in (False, True):
        for seed in SEEDS:
            path = root / f'{seed}-{mixed}'
            path.mkdir()
            facts, _, seen, _, _, fit, basis, _ = design(seed, mixed)
            np.savez(path / 'base.npz', *train(seed, facts, seen, fit, basis))
    for stage in range(len(HISTORY)+1):
        subprocess.run([sys.executable, '-c',
                        'from revise11cf import resume; import sys; from pathlib import Path; '
                        'resume(Path(sys.argv[1]), int(sys.argv[2]))', str(root), str(stage)],
                       check=True, timeout=120,
                       env={**os.environ, 'PYTHONPATH': os.pathsep.join(map(str, sys.path))})
    return {encoding: {name: summarize([
        json.loads((root / f'{seed}-{mixed}' / (name+'.json')).read_text()) for seed in SEEDS])
                       for name in HISTORY} for mixed, encoding in [(False, 'original'), (True, 'mixed')]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        result = run(Path(work))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(result, out, allow_nan=False, separators=(',', ':'))
        out.write('\n')
