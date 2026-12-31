"""Recompute the post-hoc JU source vetoes using exact integer thresholds."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ju = runpy.run_path(str(HERE/'verify_ju.py'))
jo,js = ju['jo'],ju['js']
wire = jo['wire']
BASE = 'ecbf64fc560972ac67ebc8a19b86df592d329491fdbc0bd1576fc9aa20969af6'


def veto(strategy,hits,n,nonempty,false):
    if any(type(x) is not int for x in (hits,n,nonempty,false)) or not (
            0<=hits<=nonempty<=n and n>0 and 0<=false<=2*n):
        raise ValueError('inconsistent source counts')
    if strategy=='quarter':
        return int(hits*4>=n)
    if strategy=='present':
        return int(nonempty>0 and hits*4>=nonempty)
    if strategy=='adaptive':
        # Square only after checking the sign. Equality is a rejection.
        margin = 2*hits-false
        return int(margin>0 and n*margin**2>4*false*(2*n-false))
    if strategy=='own':
        return 0
    if strategy in ('oracle','learned'):
        return 1
    raise ValueError('unknown source policy')


def fit(seed,name,blocks):
    ids = [Random(f'ju-{name}-{seed}-{i}').sample(range(len(block)),32)
           for i,block in enumerate(blocks)]
    stack = np.stack([block[rows] for block,rows in zip(blocks,ids,strict=True)])
    def head(lo,hi):
        return jo['normalize'](jo['ridge'](stack[:,lo:hi]))
    first,second = head(20,26),head(26,32)
    threshold = ju['calibrate'](first,second)
    accepted = jo['products'](first,second)>threshold
    np.fill_diagonal(accepted,False)
    false = int(accepted.any(axis=0).sum()+accepted.any(axis=1).sum())
    return ids,head(20,32),(head(0,10),head(10,20)),threshold,false


def received(seed,name,k,mode,donor,alien):
    rng = Random(f'ju-map-{name}-{seed}-{k}')
    n,m = len(donor),len(alien)
    size = dict(all=n,half=n-n//2,tenth=n//10,one=1,alien=0)[mode]
    order = rng.sample(range(n),n)[:size]
    distant = rng.sample(range(m),m)[:n-size]
    rows = np.zeros_like(donor)
    rows[:size] = donor[order]
    rows[size:size+len(distant)] = alien[distant]
    truth = [-1]*n
    for pos,label in enumerate(order):
        truth[label] = pos
    return rows,truth


def assign(local,donor,t):
    gain = np.maximum(jo['products'](local,donor)-t,0)
    gain[:,~donor.any(axis=1)] = 0
    return [j if gain[i,j] else -1 for i,j in enumerate(js['optimum'](gain))]


def school(seed,name,sets,fitted,previous):
    _,exam,gold = sets[name]
    ids,own,donors,t,fp = fitted[name]
    if (previous['seed']!=seed or previous['dataset']!=name or previous['threshold']!=t
            or previous['split']!=sha256(wire(ids)).hexdigest() or previous['size']!=len(gold)):
        raise ValueError('different JU inputs or threshold')
    foreign = fitted['bank' if name=='clinc' else 'clinc'][2]
    base = jo['products'](exam,own).argmax(axis=1)==gold
    n = len(own)
    cases = {}
    for mode in ('all','half','tenth','one','alien'):
        banks,truth = zip(*(received(seed,name,j,mode,donors[j],foreign[j]) for j in (0,1)),
                          strict=True)
        available = [int(w.any(axis=1).sum()) for w in banks]
        chosen = [assign(own,w,t) for w in banks]
        counts = [sum(slot>=0 for slot in row) for row in chosen]
        scores = {}
        for rule in ('own','learned','quarter','present','adaptive','oracle'):
            kept = [veto(rule,count,n,size,fp) for count,size in zip(counts,available,strict=True)]
            source = truth if rule=='oracle' else chosen
            maps = [slots if active else [-1]*n for slots,active in zip(source,kept,strict=True)]
            head = ju['combine'](own,banks,maps)[0]
            accepted = [(slot,actual) for row,answers in zip(maps,truth,strict=True)
                        for slot,actual in zip(row,answers,strict=True) if slot>=0]
            logits = jo['products'](exam,head)
            outcomes = logits.argmax(axis=1)
            correct = outcomes==gold
            tied = (logits==logits.max(axis=1,keepdims=True)).sum(axis=1)>1
            mark = dict(hits=int(correct.sum()),ties=int(tied.sum()),gain=int((correct&~base).sum()),
                        loss=int((base&~correct).sum()),answers=jo['digest'](outcomes),weights=jo['digest'](head))
            if mode in ('all','half','alien') and rule in ('own','learned','oracle'):
                old = previous['cases'][mode]
                if (old['scores'][rule]!=mark or rule!='own' and wire(old['assign'][rule])!=wire(maps)):
                    raise ValueError('JU replay mismatch')
            scores[rule] = dict(mark,keep=kept,used=len(accepted),right=sum(i==j for i,j in accepted))
        cases[mode] = dict(nonempty=available,scores=scores)
    return dict(seed=seed,dataset=name,threshold=t,false=fp,cases=cases)


def expected(sets):
    raw = (HERE/'ju.json').read_bytes()
    if sha256(raw).hexdigest()!=BASE:
        raise ValueError('unexpected JU history')
    prior = iter(json.loads(raw)['schools'])
    for seed in range(27844,27848):
        fitted = {name:fit(seed,name,data[0]) for name,data in sets.items()}
        for name in ('clinc','bank'):
            yield school(seed,name,sets,fitted,next(prior))


def verify(raw,schools):
    data = json.loads(raw)
    result = dict(schema='vw-veto-1',published=0,base=BASE,schools=[])
    if (type(data) is not dict or type(data.get('schools')) is not list
            or len(data['schools'])!=8 or wire({**data,'schools':[]})!=wire(result)):
        raise ValueError('different JW manifest')
    for observed,item in zip(data['schools'],schools,strict=True):
        if wire(observed)!=wire(item):
            raise ValueError(f"wrong veto or impact at {item['dataset']} {item['seed']}")
        result['schools'].append(item)
    if wire(result)+b'\n'!=raw:
        raise ValueError('noncanonical JW archive')


def check(raw,path):
    verify(raw,expected(ju['prepared'](path)))
    print('JW verified 8 schools, 40 paired layouts, 24 JU replays')


if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('usage: verify_jw.py record input_directory')
    check(Path(sys.argv[1]).read_bytes(),sys.argv[2])
