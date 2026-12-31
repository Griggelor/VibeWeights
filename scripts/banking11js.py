"""Cross-school ridge transfer on Banking77. Sources and split specified in PT11JS_PLAN."""
from hashlib import sha256
from pathlib import Path
import csv
import io
import json
import sys

import numpy as np

if __package__:
    from . import intent11jo as jo
else:
    import intent11jo as jo

FILES = {'train.csv':'b06e26ac675513959a63135f11b94ea7786ed02da65db93a5650d8838cbc664b',
         'test.csv':'d12d6e3bc4c3103966ae786dc435913c0c563dfa328f5a3646d0e62cfeeb474d',
         'categories.json':'53261da888122daf2d120d925458631d9619e15d82e56052e7a42e535ce32b63'}


def corpus(path):
    def read(name):
        data = (Path(path)/name).read_bytes()
        if sha256(data).hexdigest()!=FILES[name]:
            raise ValueError('unexpected Banking77 release')
        return data.decode('utf-8')
    labels = json.loads(read('categories.json'))
    seen = set()
    result = []
    for split in ('train','test'):
        entries = csv.DictReader(io.StringIO(read(split+'.csv'),newline=''))
        groups = {k:[] for k in labels}
        for item in entries:
            words = jo.tokens(item['text'])
            if not words:
                continue
            row = jo.encode(words)
            key = row.astype('<i2').tobytes()
            if key not in seen:
                groups[item['category']].append(row)
                seen.add(key)
        result.append(tuple(np.stack(rows) for rows in groups.values()))
    return tuple(result)


def layout(seed,i,count):
    from random import Random
    ids = list(range(77))
    rotated = Random(f'js-order-{seed}-{i}').sample(ids,count)
    for a,b in zip(rotated,rotated[1:]+rotated[:1],strict=True):
        ids[a] = b
    return ids


def assessment(weights,exam):
    from vibeweights.portable11jo import predict
    pred,ties = predict(exam,weights)
    return dict(hits=int((pred==np.arange(77).repeat(16)).sum()),total=len(pred),ties=ties,
                weights=jo.stamp(weights),answers=jo.stamp(pred))


def phase(rows,centers,learner,prototype,raw,central,oracle,exam,initial):
    from vibeweights.intent11jo import lookup,unit
    from vibeweights.assignment11js import optimal,apply
    lookup_rows = [lookup(learner,m) for m in rows]
    mapping = {k:[d[k] for d in lookup_rows] for k in ('greedy','mutual')}
    mapping['optimal'] = [optimal(learner,r) for r in rows]
    mapping['stable'] = mapping['optimal'] if initial is None else initial
    mapping['center'] = [optimal(prototype,c) for c in centers]
    mapping['jo'] = [lookup(prototype,c)['mutual'] for c in centers]
    heads = {k:apply(learner,rows,v) for k,v in mapping.items() if k!='jo'}
    heads['jo'] = unit(apply(prototype,centers,mapping['jo']))
    heads.update(external=heads['optimal']-learner,declared=learner+sum(rows),oracle=oracle,
                 own=learner,raw=raw,prototype=prototype,central=central)
    record = dict(scores={name:assessment(w,exam) for name,w in heads.items()},
                  assign={k:[i.tolist() for i in v] for k,v in mapping.items()})
    return record,heads['optimal'],mapping['optimal']


def school(seed,pool,exam):
    from random import Random
    from vibeweights.intent11jo import ridge,unit
    from vibeweights.assignment11js import optimal,apply,statistics,pooled
    from vibeweights.portable11jo import predict
    slots = [Random(f'js-{seed}-{k}').sample(range(len(block)),32) for k,block in enumerate(pool)]
    x = np.stack([block[ids] for block,ids in zip(pool,slots,strict=True)])
    donors = (x[:,:10],x[:,10:20])
    teacher = [unit(ridge(r)) for r in donors]
    center = [unit(r.sum(axis=1)) for r in donors]
    parts = [statistics(r) for r in donors]
    cases = []
    packages = []
    prior = {}
    for n in (4,12):
        local = x[:,20:20+n]
        raw = ridge(local)
        own = unit(raw)
        prototype = unit(local.sum(axis=1))
        joint = pooled(parts+[statistics(local)])
        if not np.array_equal(joint,ridge(x[:,:20+n])):
            raise ArithmeticError('pooled regression changed')
        for count in (0,38,77):
            maps = [layout(seed,i,count) for i in range(2)]
            def reported(values):
                return [r[t] for r,t in zip(values,maps,strict=True)]
            rows = reported(teacher)
            record,model,assignment = phase(rows,reported(center),own,prototype,raw,joint,
                                          own+sum(teacher),exam,prior[count][2] if n==12 else None)
            packages.append(model)
            if n==4:
                choices,_ = predict(x[:,24:].reshape(-1,x.shape[2]),model)
                prior[count] = record,jo.stamp(choices),assignment
                continue
            before,lessons,_ = prior[count]
            def withdraw(keep):
                result = apply(own,keep,[optimal(own,r) for r in keep])
                packages.append(result)
                return assessment(result,exam)
            cases.append(dict(shift=count,map=jo.digest(jo.wire(maps)),before=before,after=record,
                              lessons=lessons,single=withdraw(rows[1:]),other=withdraw(rows[:1]),
                              none=withdraw([])))
            if cases[-1]['none']!=record['scores']['own']:
                raise ArithmeticError('residual offer')
    jo.isolated(packages,exam)
    return dict(seed=seed,split=jo.digest(jo.wire(slots)),cases=cases)


def run(path):
    train,test = corpus(path)
    exam = np.concatenate([group[:16] for group in test])
    return dict(schema='vw-banking-1',published=0,files=FILES,
                schools=[school(seed,train,exam) for seed in range(27840,27844)])


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: banking11js.py BANKING_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
