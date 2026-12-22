"""Paired long course on images and two disjoint cohorts of inertial observations."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import tempfile
import numpy as np
from course11ah import prepare_one, SEEDS
from retention11ag import (reference, sealed, initial, TURNS, restore, panel, text_probe, text,
                           require, digest, encode, read, COUNT, audit)
from vibeweights.school11ag import School
from vibeweights.course11ak import MODES, observe, schedule, teach, withdraw
from vibeweights.roles11ak import evaluate
from material11ak import material


def experiment(seed, data, reader, prompts):
    train, monitor, lesson, test, sources, manifest, people = data
    old = {p:reader(p) for p in prompts}
    school = School(reader)
    plan = schedule(seed, train)
    kept, remapped, reduced, removed = withdraw(plan, train, sources)
    ly, ty = ([y for _, y in v] for v in (lesson, test))
    def ideal(labels):
        return [np.eye(6)[y] for y in labels]
    roles = {'ideal': evaluate(seed, ly, ty, ideal(ly), [ideal(ty)])}
    arms = {}
    for mode in MODES:
        full, stats = teach(mode, seed, train, monitor, plan, restart=True)
        repeated, _ = teach(mode, seed, train, monitor, plan)
        require(all(a.equal(b) for a,b in zip(full, repeated)), 'restart drift')
        rebuilt, _ = teach(mode, seed, train, monitor, kept, restart=True)
        clean, _ = teach(mode, seed, reduced, monitor, remapped)
        require(all(a.equal(b) for a,b in zip(rebuilt, clean)) and not rebuilt[1].equal(full[1]),
                'linked withdrawal drift')
        if mode == 'private':
            for c in (0, 2):
                ids = full[1].active(c)
                require(np.array_equal(full[1].p[ids], rebuilt[1].p[ids]), 'private interference')
        if mode == 'gain':
            school.heads['course'] = full[1]
        scores = [observe(net, test) for net in (*full, rebuilt[1])]
        stats['hits'] = [[int((p.argmax(1) == y).sum()) for p,y in zip(row, ty)] for row in scores]
        arms[mode] = stats
        # Freeze the original reader over the pause. Refit all dependent choices after withdrawal.
        first = evaluate(seed, ly, ty, observe(full[0], lesson), scores[:2])
        after = evaluate(seed, ly, ty, observe(rebuilt[0], lesson), scores[2:])
        for name, row in first.items():
            row['rebuilt_method'] = after[name]['method']
            for start in ('warm', 'cold'):
                for curve, clean_curve in zip(row[start], after[name][start]):
                    curve.extend(clean_curve)
        roles[mode] = first
    require(len({v['parameters'] for k,v in arms.items() if k != 'open'}) == 1 and
            len({v['exposures'] for v in arms.values()}) == 1 and
            all(v['steps'] == 2048 for v in arms.values()), 'unequal budget')
    for p, expected in old.items():
        actual = school.query(p)
        require(all(np.array_equal(v,actual[k]) for k,v in expected.items()),'text changed')
    return dict(arms=arms, roles=roles, text=len(prompts)*128, manifest=manifest, people=people,
                sizes=[[len(y) for _, y in part] for part in (train, monitor, lesson, test)],
                restart=True, withdrawn=removed, clean_replay=True)

def line(seed, folder, data):
    ref = reference(seed)
    with sealed(seed,folder,ref['lineage']) as (live,_,_,_,proof):
        t,_,origin = initial(seed,live)
        book = restore(folder/str(seed), TURNS[-1],ref['seals'][-1])
        x,old,labels,*_ = panel(t)
        result = experiment(seed, data, text_probe(t,book,x,old), [text(t,k) for k in labels])
        require(digest(encode(book)) == ref['seals'][-1] and origin == ref['origin'] and
                digest([t.base.state(),t.stock]) == ref['frozen'], 'changed text weights')
        source = read(folder/str(seed),[seed,'broad',COUNT,origin],ref['seal'])
        again = audit(t,source['state'],book['state'],source['origins'])
        require(all(again[g] == ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                'protected outputs changed')
    require(proof == ref['proof'], 'core drift')
    return dict(result, seed=seed, protection=proof)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        with ProcessPoolExecutor(4) as pool:
            list(pool.map(prepare_one, [(s,folder) for s in SEEDS]))
        print('Four sealed lines verified', flush=True)
        data = material(*sys.argv[1:])
        for seed in SEEDS:
            result = line(seed,folder,data)
            for mode, value in result.pop("roles").items():
                print("PT11AK ROLE " + encode(dict(seed=seed, mode=mode, tasks=value)), flush=True)
            print('PT11AK COURSE '+encode(result), flush=True)
