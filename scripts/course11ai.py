"""Long matched courses on four rebuilt lines with a frozen downstream exam."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import tempfile
import numpy as np
from episodes11ah import capture
from photo11ag import samples, encoder
from video11ah import visible
from course11ah import prepare_one, SEEDS
from methods11ai import run as methods
from retention11ag import (reference, sealed, initial, TURNS, restore, panel, text_probe, text,
                           require, digest, encode, read, COUNT, audit)
from vibeweights.evidence11ag import EvidenceLedger
from vibeweights.school11ag import School
from vibeweights.course11ai import SUBJECTS, lessons, pack, teach, withdraw, same, predict, transfer


def material(folder, archive, weights, clips):
    rows, _, labels = capture(clips)
    require(labels == [1,2,3,4,5,6,7,8,9,10,12], 'film vocabulary')
    groups, manifest = samples(archive, EvidenceLedger(folder/'journal.jsonl'), extra_eval=32)
    groups['eval'] = [r for i, r in enumerate(groups['eval']) if i % 80 >= 64]
    net = encoder(weights)
    def data(images, films):
        pics, vids = groups[images], rows[films]
        return dict(flower=(pack(net([r[0] for r in pics])), np.array([r[1] for r in pics])),
                    film=(pack(np.stack([r[0] for r in visible(vids)])), np.array([r[0] for r in vids])))
    sources = [(person, label) for label, person, camera, frames in rows['train']]
    return data('train','train'), data('calibration','cal'), data('eval','test'), sources, manifest


def experiment(seed, data, reader, prompts):
    train, cal, test, sources, manifest = data
    old = {p:reader(p) for p in prompts}
    school = School(reader)
    plan = lessons(seed, train)
    results, private = {}, None
    for shared in (False, True):
        for block in (False, True):
            key = ('shared' if shared else 'private')+('_block' if block else '_alternate')
            heads, stats = teach(seed, train, plan, test, shared=shared, block=block, restart=True)
            require(stats['steps'] == 1024, 'unequal teaching budget')
            results[key] = stats
            if not block and not shared:
                private = heads
                school.heads.update(private)
            if not block:
                repeated, _ = teach(seed, train, plan, shared=shared)
                require(all(same(heads[c], repeated[c]) for c in SUBJECTS), 'restart differs')
    shuffled = {c:(x, np.random.default_rng(seed+201+i).permutation(y))
                for i,(c,(x,y)) in enumerate(train.items())}
    control, _ = teach(seed, shuffled, plan)
    probe = transfer(seed, private, control, cal, test)
    predicted = {c:predict(private[c], c, x) for c,(x,y) in test.items()}
    tasks = methods(predicted, {c:y for c,(x,y) in test.items()})
    # Withdraw every view and take of the same actor performing this action.
    key = sources[0]
    kept, removed = withdraw(plan, sources, key)
    rebuilt, _ = teach(seed, train, kept, restart=True)
    mask = np.array([s != key for s in sources])
    reduced = dict(train, film=tuple(arr[mask] for arr in train['film']))
    mapping = mask.cumsum()-1
    clean_plan = dict(plan, film=[[int(mapping[i]) for i in batch if mask[i]] for batch in plan['film']])
    clean, _ = teach(seed, reduced, clean_plan)
    require(all(same(clean[c], rebuilt[c]) for c in SUBJECTS) and
            same(private['flower'], rebuilt['flower']) and
            len(private['film'].x)-len(rebuilt['film'].x) == len(removed) and
            any(not np.array_equal(a,b) for a,b in zip(private['film'].params, rebuilt['film'].params)),
            'linked withdrawal failed')
    for p, expected in old.items():
        actual = school.query(p)
        require(all(np.array_equal(v,actual[k]) for k,v in expected.items()), 'text changed')
    return dict(arms=results, transfer=probe, methods=tasks, text=len(prompts)*128, manifest=manifest,
                sizes={c:[len(d[c][0]) for d in (train, cal, test)] for c in SUBJECTS},
                restart=True, withdrawn=len(removed), clean_replay=True)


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
        data = material(folder, *sys.argv[1:])
        for seed in SEEDS:
            result = line(seed,folder,data)
            print('PT11AI COURSE '+encode(result), flush=True)
