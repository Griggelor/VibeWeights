"""Mechanism checks after the primary observation, on the same population."""
import json
from time import perf_counter
from lineage11y import DATA, SEEDS, compare, digest, main, memory_kib, protected, require
from trial_course11y import train, prepare, materials, curriculum, course, verify

ARMS = ('reference', 'mute', 'random', 'quiet', 'own')


def summarize(result, order):
    events = result['events']
    return dict(hits=sum(e[5] for e in events), transfer=sum(e[6] for e in events),
                anchor=sum(e[5] for w, e in zip(order, events) if w == 'anchor'),
                anchor_transfer=sum(e[6] for w, e in zip(order, events) if w == 'anchor'),
                purchases=sum(e[9] for e in events), proposals=sum(e[3] for e in events),
                paths=result['paths'], weight_bytes=result['weight_bytes'],
                escalations=sum(e[3] == 5 for e in events),
                receipt=result['receipt'], choices=digest(events))


def run(seed, folder):
    stored = json.loads((DATA/'course11y.json').read_text(encoding='utf-8'))['rows'][SEEDS.index(seed)]
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        order = curriculum(seed)
        args = seed, base, materials(seed), digest([seed, proof['parent'], before, order]), 'adaptive'
        require(seed == stored['seed'] and proof['parent'] == stored['proof']['parent'], 'wrong control')
        results, costs, plan = {}, {}, None
        for arm in ARMS:
            variant = {'own': 'random', 'reference': None}.get(arm, arm)
            t = perf_counter()
            result = course(*args, None if arm == 'own' else plan, intervention=variant)
            costs[arm] = perf_counter()-t
            if arm == 'reference':
                require(result[0] == stored['arms']['adaptive'], 'changed primary result')
                proof.update(verify(args, result))
                plan = [e[9] for e in result[0]['events']]
            if arm != 'own':
                require(plan == [e[9] for e in result[0]['events']], 'changed payment plan')
            results[arm] = summarize(result[0], order)
        require(base.state() == before, 'parent drift')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, arms=results), costs


def contrasts(rows):
    return {f'reference-{m}-{k}': compare(rows, lambda r:
            r['arms']['reference'][k]-r['arms'][m][k])
            for m in ARMS[1:] for k in ('hits', 'transfer', 'anchor', 'anchor_transfer')}


if __name__ == '__main__':
    main(run, contrasts)
