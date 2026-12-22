"""PT11AA: selective sharing with precommitted dream guards and sealed exams."""
from copy import deepcopy
from time import perf_counter
import numpy as np

from experience11u import size
from host11s import clone
from host11aa import bank
from lineage11aa import main, compare, protected, require, digest, memory_kib
from trial_dream11v import exams
from trial_dream11y import guards_for_indices, WITHDRAW
from trial_retention11x import course, develop, signature
from trial_share11z import assess
from vibeweights.compact11aa import compact
from vibeweights.retention11x import share
from vibeweights.sharing11w import routes, successes


def prepare(seed, norm, result):
    pool, records, events = result
    guards, audit = guards_for_indices(seed, norm, pool, records,
                                       [e['lesson'] for e in events])
    active, ai = compact(pool, guards['active'])
    random, ri = compact(pool, guards['random'])
    neutral, ni, _, _ = share(pool, records)
    require(sum(len(r['rare'][0]) for r in guards['active']) ==
            sum(len(r['rare'][0]) for r in guards['random']), 'guard budget drift')
    # The independent all-expert guard is stronger than the packing route guard.
    for nets, rs in ((active, guards['active']), (random, guards['random'])):
        require(all(not (successes(old, r) & ~successes(new, r)).any()
                    for old, new in zip(pool, nets) for r in rs), 'guard loss')
    return (active, ai), (random, ri), (neutral, ni), audit


def fingerprint(prepared):
    return digest([[info, [m.state() for m in nets]] for nets, info in prepared[:3]] + [prepared[3]])


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        parents = digest([m.state() for m in models])
        data = course(seed, norm)
        original = develop(seed, models[-1], data)
        pool, records, events = original
        archive = digest([m.state() for m in pool])
        prepared = prepare(seed, norm, original)
        checkpoint = develop(seed, models[-1], data, stop=3)
        resumed = develop(seed, models[-1], data, checkpoint=deepcopy(checkpoint))
        require(signature(original) == signature(resumed) and
                fingerprint(prepared) == fingerprint(prepare(seed, norm, resumed)), 'restart drift')
        revised = develop(seed, models[-1], data, checkpoint=deepcopy(checkpoint), omit=WITHDRAW)
        fresh = develop(seed, models[-1], data, omit=WITHDRAW)
        require(signature(revised) == signature(fresh) and signature(revised) != signature(original) and
                fingerprint(prepare(seed, norm, revised)) == fingerprint(prepare(seed, norm, fresh)),
                'withdrawal drift')
        cold = [clone(m) for m in pool]
        require(digest([m.state() for m in cold]) == archive, 'cold recovery drift')
        # No independent test labels are accessed before every release decision.
        checks = list(exams('aa/compact/'+str(seed), norm, live.pupil.meanings))
        ids = list(range(len(pool)))
        unit = size(pool[0])
        active, random, neutral = prepared[:3]
        capacity = min(len(pool), active[1]['parameter_bytes']//unit)
        require(capacity >= 1, 'empty matched archive')
        subset = sorted(np.random.default_rng(seed*71).choice(len(pool), capacity, replace=False).tolist())
        arms = {}
        for name, nets, indexes, byte_count, index_bytes in (
                ('full', pool, ids, unit*len(pool), 0),
                ('active', active[0], ids, active[1]['parameter_bytes'], active[1]['index_bytes']),
                ('random_guard', random[0], ids, random[1]['parameter_bytes'], random[1]['index_bytes']),
                ('neutral', neutral[0], ids, neutral[1]['parameter_bytes'], neutral[1]['index_bytes']),
                ('budget', [pool[i] for i in subset], subset, unit*len(subset), 0)):
            choose = lambda cue, nets=nets: routes(nets, [dict(cue=cue)])[0]
            arms[name] = dict(weight_bytes=byte_count, index_bytes=index_bytes, ids=indexes,
                              scores=assess(nets, indexes, checks, choose))
        # Paired sealed outcomes expose regressions even when totals cancel.
        for name, arm in arms.items():
            arm['changes_from_full'] = {}
            for key, score in arm['scores'].items():
                ref = arms['full']['scores'][key]
                n = score['n']
                before = np.unpackbits(np.frombuffer(bytes.fromhex(ref['mask']), dtype=np.uint8))[:n].astype(bool)
                after = np.unpackbits(np.frombuffer(bytes.fromhex(score['mask']), dtype=np.uint8))[:n].astype(bool)
                arm['changes_from_full'][key] = dict(lost=int((before & ~after).sum()),
                                                     gained=int((~before & after).sum()))
        cold_scores = assess(cold, ids, checks, lambda cue: routes(cold, [dict(cue=cue)])[0])
        require(cold_scores == arms['full']['scores'], 'cold evaluation drift')
        require(parents == digest([m.state() for m in models]) and
                archive == digest([m.state() for m in pool]), 'archive changed')
        proof.update(restart=True, withdrawal=True, removed=WITHDRAW,
                     originals_preserved=True, cold_recovery=True)
    return dict(seed=seed, lessons=lessons, proof=proof, challenge=prepared[3],
                selection={'active': active[1], 'random_guard': random[1]},
                answers_per_guard=16*len(records), candidate_cases=128*len(records),
                cold_archive_bytes=unit*len(pool), arms=arms), dict(experiment=perf_counter()-start, peak_kib=memory_kib())


def contrasts(rows):
    def score(row, arm):
        return sum(row['arms'][arm]['scores'][w+'/separate']['hits'] for w in ('floor', 'mirror'))
    return {f'active-{arm}': compare(rows, lambda r: score(r, 'active')-score(r, arm))
            for arm in ('random_guard', 'neutral', 'full', 'budget')}


if __name__ == '__main__':
    main(run, contrasts)
