"""Online compute allocation on restored, sealed PT11AR choice branches."""
from pathlib import Path
from time import perf_counter
import json
import numpy as np
from movie11ar import (DATA, SEEDS, recover, visual_cases, fingerprint, digest, require, Reflect,
                       report, restore, pack, fixed_reader, fresh, batches, select, encode, movies)
from film11ar import load as previous
from film11as import starts, decode, sha, features, motion, descriptors, event_label, load
from vibeweights.budget11as import Gate

AR = DATA.parent/'guest11ar'


def emit(tag, **row):
    line = 'PT11AS '+tag+' '+encode(row)
    require(len(line) < 7300, 'long record')
    print(line, flush=True)


def external(path):
    frames = decode(path.read_bytes())
    views, targets, cheap, log, desc, events = [], [], [], [], [], []
    signature = sha(path)
    for start in starts(len(frames)):
        past, future = frames[start:start+32], frames[start+32:start+37]
        views.append(features(past[-16:]))
        targets.append(motion(future))
        cheap.append(motion(past[-5:]))
        desc.append(descriptors(past))
        events.append(event_label(past[-5:], future))
        log.append([0, 0, signature, start+32])
    return np.stack(views), np.stack(targets), np.stack(cheap), log, np.stack(desc), np.array(events)


def rebuild(seed, raw, prior):
    pupil, obj, _, proof = recover(seed)
    old = visual_cases(pupil.net, raw)
    base_x, base_y = old['train'][:2]
    models, controller, _ = report(seed, 'video', Reflect(seed, base_x.shape[1]), old, return_only=True)
    record, = (r for r in json.loads((DATA/'run.json').read_text())
               if r['media'] == 'video' and r['seed'] == seed)
    anchor, sleep, _ = restore(pack(seed, 'video', proof['seals'][-1], models, controller), record)
    origin = raw['train'][0].astype(float)
    mu, sigma = origin.mean(0), np.maximum(.001, origin.std(0))

    def inputs(a):
        z = np.clip((a-mu)/sigma, -5, 5)
        return np.column_stack([z, pupil.net.forward(0, z)[0]])

    a, targets, last, manifest, d = prior
    x, y = inputs(a), targets.astype(float)*8
    p = np.stack([last.astype(float)*8, fixed_reader(base_x, base_y, x),
                  anchor.paths(x, 1)[:, 0], anchor.paths(x, 4)[:, -1],
                  sleep.paths(x, 1)[:, 0]], axis=1)
    ids = np.array([v[0] for v in manifest])
    history, practice, later = ids < 15, (ids >= 15) & (ids <= 16), ids > 16
    _, chosen, _ = select(d[history], p[history], y[history], d[practice], p[practice])
    teacher = p[practice][np.arange(len(chosen)), chosen]
    clone = fresh(anchor)
    for mask, label, off, steps in [(practice, teacher, 37, 120), (later, y[later], 41, 60)]:
        clone = fresh(Reflect.load(json.loads(encode(clone.save()))))
        examples = x[mask]
        for batch in batches(len(examples), seed+off, steps):
            clone.learn(examples[batch], label[batch], 1, lr=.00045, fast_weight=0.)
    branch, = (r for r in json.loads((AR/'dream.json').read_text()) if r['seed'] == seed)
    seal = branch['arms']['choice']['seal']

    def guard():
        require(digest(clone.save()) == seal, 'AR teacher trajectory changed')
        require(fingerprint(pupil) == proof['origin'] and digest(obj.save()) == proof['seals'][-1],
                'private parent mismatch')
        require(digest(anchor.save()) == record['state'] and digest(sleep.save()) == record['student'],
                'AQ parent mismatch')
        return seal
    guard()
    return lambda v: clone.paths(inputs(v), 4)[:, -1], guard


def policies(gate, d, cheap, calibration):
    begin = perf_counter()
    score = gate.score(d, cheap)
    learned = gate.choose(score)
    seconds = perf_counter()-begin
    # Calibration is a separate copy. Its raw motion threshold uses training only.
    baseline = Gate.load(gate.save())
    baseline.calibration = calibration
    motion_mask = baseline.choose(d[:, 0])
    fixed = np.arange(len(d)) % 4 == 3
    require(learned.sum() == motion_mask.sum() == fixed.sum() == len(d)//4, 'unequal calls')
    return score, [fixed, motion_mask, learned], seconds


def grade(seed, split, data, deep, gate, calibration):
    a, y, last, log, d, events = data
    cheap = last.astype(float)*8
    scores, masks, cost = policies(gate, d, cheap, calibration)
    decisions = np.stack(masks, axis=1).astype(int).tolist()
    emit('ALLOC', seed=seed, split=split, count=len(a), calls=int(masks[0].sum()),
         policy_seconds=cost, allocation=digest(decisions), expected=digest(scores.tolist()))
    for i in range(0, len(a), 180):
        emit('ORDER', seed=seed, split=split, offset=i, masks=decisions[i:i+180],
             scores=np.round(scores[i:i+180], 7).tolist())
    outputs, times = [cheap], []
    for mask in masks:
        begin = perf_counter()
        pred = cheap.copy()
        pred[mask] = deep(a[mask])
        outputs.append(pred)
        times.append(perf_counter()-begin)
    # No test target, event, or subject ID enters either gate or deep path.
    losses = np.stack([((v-y.astype(float)*8)**2).mean(axis=1) for v in outputs], axis=1)
    people = np.array([v[0] for v in log])
    groups = {'all': people >= 0, 'change': events > 0}
    groups.update({'event'+str(i): events == i for i in range(4)})
    groups.update({'person'+str(key): people == key for key in np.unique(people)})
    values = {k: [int(m.sum()), losses[m].mean(0).tolist() if m.any() else None,
                  [int(v[m].sum()) for v in masks]] for k, m in groups.items()}
    emit('VIDEO', seed=seed, split=split, groups=values, deep_seconds=times)


def main():
    raw, prior = movies(), previous('kth')['train']
    parts = load('kth')
    parts['external'] = external(Path('vtest.avi'))
    seen = set()
    for split, (_, _, _, log, _, events) in parts.items():
        recordings = {v[2] for v in log}
        require(not seen.intersection(recordings), 'shared recording')
        seen.update(recordings)
        emit('MATERIAL', split=split, people=sorted({v[0] for v in log}), rows=len(log),
             videos=len(recordings), manifest=digest(log), events=np.bincount(events, minlength=4).tolist(),
             external=sha(Path('vtest.avi')) if split == 'external' else None)
    a, y, last, _, d, _ = parts['train']
    for seed in SEEDS:
        deep, guard = rebuild(seed, raw, prior)
        gate = Gate(seed).fit(d, last.astype(float)*8, deep(a), y.astype(float)*8)
        gate = Gate.load(gate.save())
        calibration = np.quantile(d[:, 0].astype(float), np.linspace(0, 1, 101))
        for split in ('test', 'external'):
            grade(seed, split, parts[split], deep, gate, calibration)
        emit('LINE', seed=seed, seal=guard(), gate=digest(gate.save()))


if __name__ == '__main__':
    main()
