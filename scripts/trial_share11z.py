"""PT11Z: fixed-weight sharing with private, visible-guard routing repair."""
from copy import deepcopy
from time import perf_counter
import numpy as np

from experience11u import size
from host11s import clone
from host11z import bank
from lineage11z import main, compare, protected, require, digest, memory_kib
from trial_dream11v import exams
from trial_dream11y import guards_for_indices, WITHDRAW
from trial_retention11x import course, develop, signature
from vibeweights.dream11y import attribution
from vibeweights.retention11x import share
from vibeweights.share11z import train_router, route, pair_success, router_bytes
from vibeweights.sharing11w import routes


def prepare(seed, norm, pool, records, events):
    guards, audit = guards_for_indices(seed, norm, pool, records,
                                      [e['lesson'] for e in events])
    # Neutral packing keeps either set of extra answers out of the weight selection.
    shared, info, _, _ = share(pool, records)
    repairs = {name: train_router(shared, selected) for name, selected in guards.items()}
    require(repairs['active']['examples'] == repairs['random']['examples'], 'answer budget drift')
    return shared, info, repairs, audit


def assess(pool, ids, checks, chooser):
    result = {}
    for world, cue, tests in checks:
        j = chooser(cue)
        for kind, (x, y) in tests.items():
            if kind == 'wording':
                continue
            bits = pair_success(pool[j], x, y)
            result[world+'/'+kind] = dict(route=ids[j], hits=int(bits.sum()), n=len(bits),
                                           mask=np.packbits(bits).tobytes().hex())
    return result


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parents = digest([m.state() for m in models])
        data = course(seed, norm)
        original = develop(seed, models[-1], data)
        pool, records, events = original
        archive = [m.state() for m in pool]
        shared, info, routers, audit = prepare(seed, norm, pool, records, events)
        checkpoint = develop(seed, models[-1], data, stop=3)
        resumed = develop(seed, models[-1], data, checkpoint=deepcopy(checkpoint))
        require(signature(original) == signature(resumed), 'restart drift')
        revised = develop(seed, models[-1], data, checkpoint=deepcopy(checkpoint), omit=WITHDRAW)
        fresh = develop(seed, models[-1], data, omit=WITHDRAW)
        require(signature(revised) == signature(fresh) and signature(revised) != signature(original),
                'withdrawal drift')
        a = prepare(seed, norm, *revised)
        b = prepare(seed, norm, *fresh)
        require(a[1] == b[1] and a[3] == b[3] and all(
            np.array_equal(a[2][k][field], b[2][k][field])
            for k in a[2] for field in a[2][k]), 'repair replay drift')
        cold = [clone(m) for m in pool]
        require(digest([m.state() for m in cold]) == digest(archive), 'archive recovery drift')
        # Sealed checks are created only after all guards, packing and router fitting.
        checks = list(exams('z/'+str(seed), norm, live.pupil.meanings))
        ids = list(range(len(pool)))
        unit = size(pool[0])
        capacity = min(len(pool), info['parameter_bytes']//unit)
        require(capacity >= 1, 'empty matched archive')
        subset = sorted(np.random.default_rng(seed*71).choice(len(pool), capacity, replace=False).tolist())
        bounded = [pool[i] for i in subset]
        def base(nets):
            return lambda cue: routes(nets, [dict(cue=cue)])[0]
        arms = {}
        for name, nets, indexes, choose, byte_count in (
                ('full', pool, ids, base(pool), unit*len(pool)),
                ('shared', shared, ids, base(shared), info['parameter_bytes']),
                ('repair', shared, ids, lambda cue: route(routers['active'], cue), info['parameter_bytes']),
                ('random_guard', shared, ids, lambda cue: route(routers['random'], cue), info['parameter_bytes']),
                ('budget', bounded, subset, base(bounded), unit*len(subset))):
            arms[name] = dict(weight_bytes=byte_count, ids=indexes, scores=assess(nets, indexes, checks, choose),
                              router_bytes=router_bytes(routers['active' if name == 'repair' else 'random'])
                              if name in ('repair', 'random_guard') else 0)
        require(assess(cold, ids, checks, base(cold)) == arms['full']['scores'], 'cold evaluation drift')
        attrs = {}
        for world, cue, tests in checks:
            old = base(pool)(cue)
            default = base(shared)(cue)
            repaired = route(routers['active'], cue)
            for kind, (x, y) in tests.items():
                if kind != 'wording':
                    attrs[world+'/'+kind] = dict(old_route=old, default_route=default, repaired_route=repaired,
                        default=attribution(pool, shared, old, default, x, y),
                        repair=attribution(pool, shared, old, repaired, x, y))
        require(parents == digest([m.state() for m in models]) and
                digest(archive) == digest([m.state() for m in pool]), 'archive changed')
        require(not any(np.shares_memory(m.params['w2'], x.params['w2']) for m in shared for x in pool),
                'shared storage aliases archive')
        proof.update(restart=True, withdrawal=True, removed=WITHDRAW, cold_recovery=True,
                     originals_preserved=True)
    return dict(seed=seed, lessons=lessons, proof=proof, challenge=audit, sharing=info,
                training_answers={k: v['examples'] for k, v in routers.items()}, arms=arms,
                attribution=attrs, cold_archive_bytes=unit*len(pool)), dict(experiment=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    def score(row, arm):
        return sum(row['arms'][arm]['scores'][w+'/separate']['hits'] for w in ('floor', 'mirror'))
    return {f'repair-{arm}': compare(rows, lambda r: score(r, 'repair')-score(r, arm))
            for arm in ('shared', 'random_guard', 'full', 'budget')}


if __name__ == '__main__':
    main(run, contrasts)
