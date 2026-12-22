"""Compact a private language-guided repertoire, retain its cold original."""
from time import perf_counter
import json
import numpy as np
from lineage11ab import main, protected, require, memory_kib, encode, digest, compare
from trial_joint11ab import (train, prepare, materials, build, teach, course, initial, sample,
                            targets, Reader, predict)
from vibeweights.lesson11ab import tokens
from vibeweights.pack11ab import store, restore, propose, release


def check(seed, base, paths, reader_state, omit=None):
    original = digest(paths)
    reader = Reader(reader_state)
    archives = [store(paths, b) for b in (4,8)]
    versions = [restore(json.loads(encode(a))) for a, _ in archives]+[paths]
    scores, records = [], []
    unique = {}
    for j, (world, text, _) in enumerate(course(seed)):
        if omit is None or j not in omit:
            unique.setdefault(tokens(text)[-1], (world, text))
    # Evaluate each distinct meaning-bearing token pair once.
    orders = []
    for key in sorted(unique):
        world, text = unique[key]
        rng = np.random.default_rng([seed, 1253, *key.encode()])
        orders.append(rng.permutation(64).tolist())
        route = int(reader.risk(text, len(paths)+2).round(12).argmin())
        prefix = f'ab/storage/{seed}/{key}/'
        def draw(split, n):
            return np.column_stack((sample(prefix+split, split, n), rng.normal(size=(n, 3))))
        x = np.vstack((draw('stream',64), draw('scale',8), draw('boundary',64)))
        records.append((route, world, x))
    examples = np.vstack([v[2] for v in records])
    hidden = initial(base, examples)
    outputs = []
    for version in versions:
        p = predict(hidden, examples, version)[1].reshape(len(records), 136, -1)
        outputs.append(np.concatenate([row[:, route] for row, (route, _, _) in zip(p, records)]))
    probes = dict(sensitive=[], random=[])
    validation, tests = [], []
    for j in range(len(records)):
        start = 136*j
        p = [v[start:start+64] for v in outputs]
        ids = propose(p[2], p[:2], orders[j])
        for name in probes:
            probes[name].extend([start+i for i in ids[name]])
        validation.extend(range(start+64, start+72))
        tests.extend(range(start+72, start+136))
    # No test labels are evaluated until both release decisions are fixed.
    answers = np.concatenate([np.r_[targets(x[:72], w), np.full(64, -1)] for _, w, x in records])
    decisions = {m:release(outputs[2], outputs[:2], lambda idx: answers[idx], ids, validation)
                 for m, ids in probes.items()}
    y = np.concatenate([targets(x[72:], w) for _, w, x in records])
    for v in outputs:
        bits = (v[tests] >= .5) == y
        scores.append(np.packbits(bits).tobytes().hex())
    require(original == digest(paths), 'cold archive drift')
    cold = json.loads(encode(paths))
    restored = predict(hidden, examples, cold)[1].reshape(len(records),136,-1)
    require(np.array_equal(outputs[2], np.concatenate([p[:, r] for p,(r,_,_) in zip(restored,records)])),
            'archive recovery')
    return dict(choices={k:v[1] for k,v in decisions.items()},
                provisional={k:v[0] for k,v in decisions.items()}, bytes=[n for _, n in archives], masks=scores,
                questions=digest(probes), descriptions=len(records), answers=16*len(records))


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        data = dict(materials(seed, base))
        stock = build(seed, data, True)
        def run_check(stock, omit=None):
            stream, events, saved, total = stock
            reply, state = teach(seed, stream, 'dream')
            result = check(seed, base, json.loads(saved[0])[2], json.loads(state[0])[1], omit)
            return dict(**result, full_bytes=total, weights=saved[1], reader=reply['reader'])
        ref = run_check(stock)
        # Withdraw the final consolidation source. Recompute question selection,
        # confirmation and storage decisions over the remaining descriptions.
        source = list(course(seed))[-1][1]
        excluded = tokens(source)[-1]
        indices = [j for j, (_, text, _) in enumerate(course(seed)) if tokens(text)[-1] == excluded]
        paths = json.loads(stock[2][0])[2]
        state = json.loads(teach(seed, stock[0], 'dream')[1][0])[1]
        one = check(seed, base, paths, state, set(indices))
        two = check(seed, base, json.loads(encode(paths)), json.loads(encode(state)), set(indices))
        require(one == two and one['descriptions'] == ref['descriptions']-1, 'release withdrawal')
        require(before == digest(base.state()), 'prior changed')
        proof.update(restart=True, withdrawal=True, cold=True, removed=excluded)
    return dict(seed=seed, proof=proof, **ref), dict(seconds=perf_counter()-t,peak_kib=memory_kib())


def contrasts(rows):
    return {f'{m}-full':compare(rows, lambda r:
             int(r['masks'][r['choices'][m]],16).bit_count()-int(r['masks'][2],16).bit_count())
            for m in ('sensitive','random')}


if __name__ == '__main__':
    main(run, contrasts)
