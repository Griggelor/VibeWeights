"""PT11Y: self-selected guards before private sharing, with sealed exams."""
from copy import deepcopy
from time import perf_counter
from random import Random

import numpy as np

from experience11u import size
from host11s import batch, clone
from host11y import bank
from lineage11y import main, compare, protected, require, digest, memory_kib
from trial_dream11v import exams, outcome
from tasks11r import _sample, partition
from trial_retention11x import course, develop, signature, examine
from vibeweights.dream11y import select_challenges, attribution
from vibeweights.retention11x import share
from vibeweights.sharing11w import routes

COUNT = 16
CANDIDATES = 128
WITHDRAW = 4


def proposals(key, count, reserved):
    rng = Random(key)
    result = []
    for _ in range(500*count):
        x = _sample(rng)
        other = list(x)
        # Counterfactuals change the sign or the boundary, preserving partition.
        if rng.randrange(2):
            other[3] = -other[3]
        else:
            other[5] = rng.randint(3, 25)
        other = tuple(other)
        if x != other and partition(x) == 'probe' and x not in reserved and other not in reserved:
            reserved.update((x, other))
            result.extend((x, other))
            if len(result) == count:
                return result
    raise RuntimeError('missing proposals')


def build(seed, parent, norm, data, *, checkpoint=None, omit=None):
    original = develop(seed, parent, data, checkpoint=checkpoint, omit=omit)
    pool, records, events = original
    # Omission changes record indices, so preserve the original schedule in this replay.
    # The guard seeds and worlds follow the surviving records' actual lesson indices.
    indices = [e['lesson'] for e in events]
    guard_sets, audit = guards_for_indices(seed, norm, pool, records, indices)
    packed = {name: share(pool, rs)[:2] for name, rs in guard_sets.items()}
    return original, packed, audit


def guards_for_indices(seed, norm, pool, records, indices):
    selected = {'active': [], 'random': []}
    audit = []
    reserved = set()
    schedule = ('classic', 'plus', 'floor', 'mirror', 'classic', 'plus', 'floor', 'mirror')
    candidate, _, _, _ = share(pool, records)
    for j, r in zip(indices, records):
        cases = proposals(f'y/{seed}/dream/{j}', CANDIDATES, reserved)
        # Batch features without obtaining truth. Query labels only after commitment.
        x, _ = batch([(case, (0, 0)) for case in cases], norm)
        a, b = select_challenges(pool, x, COUNT, np.random.default_rng(seed*101+j), candidate)
        event = {}
        for name, ids in (('active', a), ('random', b)):
            _, y = batch([(cases[i], outcome(cases[i], schedule[j])) for i in ids], norm)
            selected[name].append(dict(cue=r['cue'], ordinary=r['ordinary'], rare=(x[ids], y)))
            p = np.stack([m.predict(x[ids]) >= .5 for m in pool])
            same = (p == p[:1]).all(axis=(0, 2))
            event[name] = dict(labels=len(ids), unanimous=int(same.sum()),
                               unanimous_errors=int((same & (p[0] != y).any(axis=1)).sum()),
                               receipt=digest(ids.tolist()))
        audit.append(event)
    return selected, audit


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parents = digest([m.state() for m in models])
        data = course(seed, norm)
        original, packed, audit = build(seed, models[-1], norm, data)
        pool, records, events = original
        snapshots = digest([m.state() for m in pool])
        checkpoint = develop(seed, models[-1], data, stop=3)
        resumed, restored, audit2 = build(seed, models[-1], norm, data, checkpoint=deepcopy(checkpoint))
        require(signature(original) == signature(resumed) and audit == audit2 and
                digest([packed[k][1] for k in packed]) == digest([restored[k][1] for k in restored]), 'restart drift')
        revised, rp, ra = build(seed, models[-1], norm, data, checkpoint=deepcopy(checkpoint), omit=WITHDRAW)
        fresh, fp, fa = build(seed, models[-1], norm, data, omit=WITHDRAW)
        require(signature(revised) == signature(fresh) and ra == fa and
                digest([rp[k][1] for k in rp]) == digest([fp[k][1] for k in fp]) and
                signature(revised) != signature(original), 'withdrawal drift')
        proof.update(restart=True, withdrawal=True, removed=WITHDRAW)
        cold = [clone(m) for m in pool]
        require(snapshots == digest([m.state() for m in cold]), 'cold restore drift')
        checks = list(exams('y/'+str(seed), norm, live.pupil.meanings))
        unit = size(pool[0])
        ids = list(range(len(pool)))
        arms = {'full': dict(weight_bytes=unit*len(pool), ids=ids,
                             scores=examine(pool, ids, checks))}
        prior, prior_info, _, _ = share(pool, records)
        arms['prior'] = dict(weight_bytes=prior_info['parameter_bytes'], index_bytes=prior_info['index_bytes'],
                             scores=examine(prior, ids, checks))
        require(examine(cold, ids, checks) == arms['full']['scores'], 'cold recovery failed')
        attrs = {}
        for name, (nets, info) in packed.items():
            capacity = min(len(pool), info['parameter_bytes']//unit)
            require(capacity >= 1, 'insufficient shared budget')
            subset = sorted(np.random.default_rng(seed*71+(0 if name == 'active' else 1)).choice(len(pool), capacity, replace=False).tolist())
            arms[name] = dict(weight_bytes=info['parameter_bytes'], index_bytes=info['index_bytes'],
                              sharing=info, ids=ids, scores=examine(nets, ids, checks))
            if name == 'active':
                arms[name+'_random_subset'] = dict(weight_bytes=unit*capacity, ids=subset,
                        scores=examine([pool[i] for i in subset], subset, checks))
            old = routes(pool, [dict(cue=cue) for _, cue, _ in checks])
            new = routes(nets, [dict(cue=cue) for _, cue, _ in checks])
            attrs[name] = {}
            for (world, cue, tests), a, b in zip(checks, old, new):
                for kind, (x, y) in tests.items():
                    if kind != 'wording':
                        attrs[name][world+'/'+kind] = dict(old_route=a, new_route=b,
                                                           **attribution(pool, nets, a, b, x, y))
        for arm in arms.values():
            for score in arm['scores'].values():
                score['mask'] = np.packbits(score.pop('successes')).tobytes().hex()
        require(parents == digest([m.state() for m in models]) and snapshots == digest([m.state() for m in pool]), 'originals changed')
        proof.update(originals_preserved=True, cold_recovery=True)
    return dict(seed=seed, lessons=lessons, proof=proof, challenge=audit, arms=arms,
                attribution=attrs, cold_archive_bytes=unit*len(pool)), dict(experiment=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    def score(row, arm):
        return sum(row['arms'][arm]['scores'][w+'/separate']['hits'] for w in ('floor', 'mirror'))
    return {f'active-{arm}': compare(rows, lambda r: score(r, 'active')-score(r, arm))
            for arm in ('random', 'prior', 'full', 'active_random_subset')}


if __name__ == '__main__':
    main(run, contrasts)
