"""Post-hoc exposure audit of a frozen dream proposal. No new fitting or release."""
import json
from time import perf_counter
import numpy as np
from lineage11ac import DATA, main, memory_kib, protected, require, digest, encode
from trial_joint11ab import train, prepare, materials, build, course, initial, sample, targets, predict
from vibeweights.dream11ac import forward, losses


def run(seed, folder):
    start = perf_counter()
    evidence = json.loads((DATA/'dream11ac.json').read_text(encoding='utf-8'))
    row, = [v for v in evidence['rows'] if v['seed'] == seed]
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        stock = build(seed, dict(materials(seed, base)), True)
        require(stock[2][1] == row['weights'], 'unrelated archive')
        paths = json.loads(stock[2][0])[2]
        births = [e['j'] for e in stock[1] if e['added']]
        plan = row['proposal']
        used = {i for _, i in row['routes']}
        check = []
        for i in plan['pair']:
            j = births[i]
            w = list(course(seed))[j][0]
            direct = i+2
            affected = {direct}
            for event in stock[1]:
                if event['added'] and affected.intersection(event['inputs']):
                    affected.add(2+births.index(event['j']))
            rng = np.random.default_rng([seed, 715, i])
            x = np.column_stack((sample(f'ac/routes/{seed}/{i}', 'boundary', 256),
                                 rng.normal(size=(256,3))))
            h = initial(base, x)
            a = predict(h, x, paths)[1][:, direct]
            b = forward(h, x, paths, plan)[:, direct]
            y = targets(x, w)
            lost, gained = losses(a, b, y)
            check.append(dict(route=direct, lesson=j, effect=w, selected=direct in used,
                              reached=bool(affected.intersection(used)), original=int(((a >= .5) == y).sum()),
                              shared=int(((b >= .5) == y).sum()), lost=int(lost.sum()), gained=int(gained.sum())))
        require(before == digest(base.state()) and digest(paths) == digest(json.loads(stock[2][0])[2]),
                'archive changed')
        proof.update(archive=stock[2][1], proposal=digest(plan))
    return dict(seed=seed, checks=check, proof=proof), dict(seconds=perf_counter()-start, peak_kib=memory_kib())


def totals(rows):
    return {k:sum(v[k] for r in rows for v in r['checks'])
            for k in ('selected','reached','original','shared','lost','gained')}


if __name__ == '__main__':
    main(run, totals)
