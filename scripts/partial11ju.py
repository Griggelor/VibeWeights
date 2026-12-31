"""Challenge the shared-class assumption on two reserved, disjoint text panels."""
from random import Random
import sys
import numpy as np

from vibeweights import partial11ju as lab
from vibeweights.portable11jo import predict
if __package__:
    from . import banking11js as js
else:
    import banking11js as js

jo = js.jo
NAMES = ('clinc','bank')


def panels(path):
    data = jo.corpus(path)
    seen = set()
    clinc = []
    for split in jo.SPLITS:
        batches = [g for t in data[split].values() for g in t]
        accepted = []
        for batch in batches:
            ids = []
            for i,row in enumerate(batch):
                key = bytes(row)
                if key not in seen and (split!='test' or i>=24):
                    ids.append(i)
                seen.add(key)
            accepted.append(batch[ids])
        if split!='val':
            clinc.append(accepted)
    bank = js.corpus(path)
    bank_seen = {bytes(x) for split in bank for block in split for x in block}
    shared = {bytes(x) for block in clinc[0] for x in block} & {bytes(x) for block in bank[0] for x in block}
    result = {}
    for name,pool,hold,offset,other in [('clinc',*clinc,0,bank_seen),('bank',*bank,32,seen)]:
        train = [np.stack([r for r in block if bytes(r) not in shared]) for block in pool]
        test = [(row,i) for i,block in enumerate(hold) for row in block[offset:] if bytes(row) not in other]
        exam,gold = zip(*test,strict=True)
        if len(set(map(bytes,exam)))!=len(exam) or len(set(gold))!=len(train):
            raise ValueError('duplicate or missing inquiry')
        result[name] = train,np.stack(exam),np.array(gold)
    return result


def offer(seed,name,i,mode,native,other):
    random = Random(f'ju-map-{name}-{seed}-{i}')
    n,m = len(native),len(other)
    order = random.sample(range(n),n)
    foreign = random.sample(range(m),m)
    start = n-{'all':0,'half':n//2,'alien':n}[mode]
    result = np.zeros_like(native)
    result[:start] = native[order[:start]]
    size = min(n-start,m)
    result[start:start+size] = other[foreign[:size]]
    truth = np.full(n,-1,dtype=np.int64)
    truth[order[:start]] = np.arange(start)
    return result,truth


def school(name,seed,batch,donors,foreign,ids,exam,gold):
    local = batch[:,20:]
    own = lab.unit(lab.ridge(local))
    t = lab.calibrate(local)
    base = predict(exam,own)[0]==gold
    def mark(rows):
        preds,ties = predict(exam,rows)
        right = preds==gold
        return dict(hits=int(right.sum()),ties=ties,gain=int((right&~base).sum()),
                    loss=int((base&~right).sum()),weights=jo.stamp(rows),answers=jo.stamp(preds))
    cases = {}
    exported = []
    for mode in ('all','half','alien'):
        rows,truth = zip(*(offer(seed,name,i,mode,donors[i],foreign[i]) for i in range(2)),strict=True)
        mapped = [lab.links(own,r,t) for r in rows]
        choices = {k:[p[k] for p in mapped] for k in mapped[0]}
        choices['oracle'] = truth
        heads = {k:lab.combine(own,rows,p) for k,p in choices.items()}
        heads.update(own=own,js=lab.apply(own,rows,choices['full']))
        after = lab.combine(own,rows[1:],[lab.links(own,rows[1],t)['learned']])
        last = lab.combine(own,[],[])
        if not np.array_equal(last,own):
            raise ArithmeticError('stale copied weights')
        exported.extend([heads['learned'],after,last])
        cases[mode] = dict(assign={k:[a.tolist() for a in v] for k,v in choices.items()},
                           scores={k:mark(v) for k,v in heads.items()},single=mark(after),none=mark(last))
    jo.isolated(exported,exam)
    return dict(seed=seed,dataset=name,size=len(gold),threshold=t,split=jo.digest(jo.wire(ids)),cases=cases)


def run(path):
    data = panels(path)
    schools = []
    for seed in range(27844,27848):
        sources = {}
        for name,(pool,_,_) in data.items():
            ids = [Random(f'ju-{name}-{seed}-{k}').sample(range(len(block)),32)
                   for k,block in enumerate(pool)]
            stack = np.stack([block[rows] for block,rows in zip(pool,ids,strict=True)])
            sources[name] = stack,[lab.unit(lab.ridge(stack[:,i:i+10])) for i in (0,10)],ids
        for name,other in (NAMES,NAMES[::-1]):
            batch,donors,ids = sources[name]
            schools.append(school(name,seed,batch,donors,sources[other][1],ids,*data[name][1:]))
    return dict(schema='vw-partial-1',published=0,files={**jo.FILES,**js.FILES},schools=schools)


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('usage: partial11ju.py INPUT_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
