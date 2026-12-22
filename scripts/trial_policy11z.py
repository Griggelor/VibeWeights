"""Follow-up with independent choices, downstream feedback and purchases per policy."""
import json
from time import perf_counter
from lineage11z import compare, digest, main, memory_kib, protected, require, DATA, SEEDS
from trial_route11z import course, curriculum, materials, prepare, train, verify

ARMS = ('neural', 'brier', 'guard')


def run(seed, folder):
    stored = json.loads((DATA/'route11z.json').read_text(encoding='utf-8'))['rows'][SEEDS.index(seed)]
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        args = seed, base, materials(seed), digest([seed, before, proof['parent'], curriculum(seed)]), 'diagnose'
        arms, costs = {}, {}
        for mode in ARMS:
            start = perf_counter()
            result = course(*args, mode)
            costs[mode] = perf_counter()-start
            r = result[0]
            if mode == 'neural':
                require(stored['seed'] == seed and stored['proof']['parent'] == proof['parent']
                        and stored['arms']['diagnose'] == r, 'primary drift')
            if mode == 'guard':
                proof.update(verify((*args, mode), result))
            events = r['events']
            arms[mode] = dict(hits=sum(e[4] for e in events), transfer=sum(e[5] for e in events),
                              bought=sum(e[7] for e in events), paths=r['paths'], bytes=r['weight_bytes'],
                              trust=r.get('trust', 80), deviations=r.get('deviations'),
                              balance=r.get('balance'), chosen=[e[0] for e in events],
                              receipt=r['receipt'], held=sum(e[3] for e in events))
        require(base.state() == before, 'parent drift')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, arms=arms), costs


def contrasts(rows):
    return {f'{a}-{b}-{k}': compare(rows, lambda r:
            r['arms'][a][k]-r['arms'][b][k]) for a, b in
            [('guard', 'neural'), ('guard', 'brier'), ('neural', 'brier')] for k in ('hits', 'transfer')}


if __name__ == '__main__':
    main(run, contrasts)
