"""Forty alternating rounds per sealed pupil. Exam results never enter updates."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import tempfile
import numpy as np
from episodes11ah import photos, capture, help_inputs
from apply11ah import routing, plans, applications, help_test
from video11ah import visible, DATA
from vibeweights.learning11ah import Pupil
from vibeweights.perception11ag import LocalHead
from vibeweights.school11ag import School
from rebuild11ah import prepare
from retention11ag import (reference, sealed, initial, TURNS, restore, panel, text_probe, text,
                           require, digest, encode, read, COUNT, audit)

SEEDS = (16521, 16522, 17521, 17522)


def compare(a, b):
    return all(np.array_equal(x,y) for x,y in zip(a.params+a.m+a.v, b.params+b.m+b.v)) and (
        a.step == b.step and a.rng.bit_generator.state == b.rng.bit_generator.state and
        np.array_equal(a.x,b.x) and np.array_equal(a.y,b.y))


def train_private(seed, train, test, read_text, prompts):
    before = {p:read_text(p) for p in prompts}
    school = School(read_text)
    rng = np.random.default_rng(seed)
    ids = {c:np.array_split(rng.permutation(len(train[c][0])), 40) for c in train}
    require(all(min(map(len, batches)) > 0 for batches in ids.values()), 'not enough data')
    heads = {c:Pupil(seed*10+i) for i,c in enumerate(train)}
    # Initial calibration uses only the first batch of training material,
    # never the remaining course. Freeze this scale throughout.
    stats = {}
    for c, (x, y) in train.items():
        first = x[ids[c][0]]
        stats[c] = (first.mean(0), np.maximum(first.std(0), .1))
    def normalize(c, x):
        center, scale = stats[c]
        return np.clip((x-center)/scale, -4., 4.)
    def scores(c, x):
        return school.query(c, normalize(c,x))
    curve = []
    checks = 0
    for j in range(40):
        for c, other in [('flower','film'),('film','flower')]:
            anchor = scores(other,test[other][0]) if other in school.heads else None
            x, y = train[c]
            batch = ids[c][j]
            heads[c].learn(normalize(c,x[batch]),y[batch])
            school.heads[c] = heads[c]
            if anchor is not None:
                require(np.array_equal(anchor,scores(other,test[other][0])), 'inactive head drift')
                checks += len(anchor)
        if j == 19:
            heads = {c:Pupil.load(h.save()) for c,h in heads.items()}
            school = School(read_text)
            school.heads.update(heads)
        if j+1 in (1,5,10,20,30,40):
            curve.append([j+1]+[int((scores(c,x).argmax(1)==y).sum()) for c,(x,y) in test.items()])
    for p, expected in before.items():
        actual = school.query(p)
        require(all(np.array_equal(v,actual[k]) for k,v in expected.items()), 'text changed')
    for i,(c,(x,y)) in enumerate(train.items()):
        def replay(omit):
            fresh = Pupil(seed*10+i)
            for j,batch in enumerate(ids[c]):
                batch = batch[batch != omit]
                if len(batch):
                    fresh.learn(normalize(c,x[batch]),y[batch])
            return fresh
        require(compare(heads[c],replay(-1)), 'restart drift')
        removed = ids[c][21][0]
        # Independent reconstruction from a filtered lesson list.
        without = replay(removed)
        clean = Pupil(seed*10+i)
        for group in ids[c]:
            keep = [k for k in group if k != removed]
            if keep:
                clean.learn(normalize(c,x[keep]), y[keep])
        require(compare(without,clean) and len(without.x)+1 == len(heads[c].x)
                and any(not np.array_equal(a,b) for a,b in zip(heads[c].params,without.params)),
                'withdrawal drift')
    return scores, dict(curve=curve, unchanged=checks, restart=True, withdrawal=True,
                        text=len(prompts)*128, steps=sum(h.step for h in heads.values()))


def line(seed, folder, data, bank):
    train, test, cal, exam, grouping = data
    ref = reference(seed)
    with sealed(seed,folder,ref['lineage']) as (live,_,_,_,proof):
        t,_,origin = initial(seed,live)
        book = restore(folder/str(seed), TURNS[-1],ref['seals'][-1])
        x,old,labels,*_ = panel(t)
        scores, result = train_private(seed,train,test,text_probe(t,book,x,old),[text(t,k) for k in labels])
        reader, result['method'], held = routing()
        predictions = {c:scores(c,x).argmax(1) for c,(x,y) in test.items()}
        truth = {c:y for c,(x,y) in test.items()}
        result['application'] = applications(reader, held, bank, predictions, truth, grouping)
        result['help'] = help_test(cal, exam, lambda x:scores('film',x), grouping['film'], seed)
        views = exam[0][::4]
        a,b = [scores('film', views[:,i]).argmax(1) for i in [0,1]]
        result['conflicting_views'] = int((a!=b).sum())
        result['conflict_answers'] = sum(reader.choose('erkenne Video', {'film'}, contradictory=bool(i!=j))
                                         is not None for i,j in zip(a,b) if i!=j)
        require(digest(encode(book)) == ref['seals'][-1] and origin == ref['origin'] and
                digest([t.base.state(),t.stock]) == ref['frozen'], 'changed text weights')
        source = read(folder/str(seed),[seed,'broad',COUNT,origin],ref['seal'])
        again = audit(t,source['state'],book['state'],source['origins'])
        require(all(again[g] == ref['safety'][str(TURNS[-1])][g] for g in ('rare','dependent')),
                'protected outputs changed')
    require(proof == ref['proof'], 'core drift')
    return dict(result, seed=seed, protection=proof)


def prepare_one(args):
    prepare(*args)


def run(folder, archive, weights, clips):
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(prepare_one, [(s,folder) for s in SEEDS]))
    print('All four protected pupils reproduced', flush=True)
    rows, pairs, labels = capture(clips)
    (fx,fy), (tx,ty), manifest = photos(folder,archive,weights)
    def film(group):
        return np.stack([r[0] for r in visible(rows[group])]), np.array([r[0] for r in rows[group]])
    vx,vy = film('train')
    train = dict(flower=(fx,np.eye(5)[fy]),film=(vx,np.eye(len(labels))[vy]))
    test = dict(flower=(tx,ty),film=film('test'))
    # A supervised binary grouping per vocabulary. The pair operation is never demonstrated.
    groups = {}
    for c,bits in [('flower',[0,0,1,0,1]), ('film',[int(a in (3,4,7,9,10,12)) for a in labels])]:
        units = np.eye(len(bits))
        groups[c] = LocalHead().fit(units,np.eye(2)[bits]).scores(units).argmax(1)
    data = train,test,help_inputs(pairs['cal']),help_inputs(pairs['test']),groups
    bank = plans()
    print('PT11AH MATERIAL '+json.dumps(dict(manifest=manifest, labels=labels,
          sizes={k:len(v) for k,v in rows.items()},pairs={k:len(v) for k,v in pairs.items()})),flush=True)
    for seed in SEEDS:
        result = line(seed,folder,data,bank)
        print('PT11AH COURSE '+json.dumps(result,sort_keys=True),flush=True)
        path = DATA/f'course{seed}.json'
        if path.exists():
            require(result == json.loads(path.read_text()), 'course drift')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        run(Path(work),*sys.argv[1:])
