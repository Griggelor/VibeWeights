"""KK development checks. Retain one aggregate per school, setting and price."""
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
from scripts import holdout11ks as ks, select11lb as lb, select11ku as ku, live11ko as ko
from vibeweights import transfer11kn as kn
from vibeweights.portable11jo import predict

kr, kl = ks.kr, ks.kl


def score(exam, heads, classes):
    right = []
    gold = np.arange(classes).repeat(10)
    for head in heads:
        answer = predict(exam,head)[0]
        if not np.array_equal(answer,(exam.astype(np.int64) @ head.T).argmax(axis=1)):
            raise ArithmeticError('integer check failed')
        right.append(answer == gold)
    hit = right[0]
    return int(hit.sum()), [[int((r & ~hit).sum()),int((hit & ~r).sum())] for r in right]


def square(x, bank, exam, policies, model):
    c = len(x)
    state = kl.jy.Local.fit(x)
    features = kr.prepare(x,state,bank)
    heads = [kr.compile_one(m,x,state,bank,model) for m in kr.METHODS]
    picks = []
    for price in (1,4):
        own,chosen,name = lb.balanced(x,bank,policies['learned'],price,model)
        selected = kr.METHODS.index(name)
        age = replace(policies['age'],classes=c).choose([features],price)[0]
        if not np.array_equal(chosen,heads[selected]) or not np.array_equal(own,heads[0]):
            raise ArithmeticError('different selected path')
        picks.append([selected,age])
    base,effects = score(exam,heads,c)
    return dict(base=base,effects=effects,picks=picks)


def unequal(block):
    """KN uses the JV normal equations, also when the class counts differ."""
    def fit(groups):
        x = np.concatenate(groups).astype(float)
        y = np.repeat(np.eye(len(groups)),list(map(len,groups)),axis=0)
        weights = x.T @ np.linalg.solve(x@x.T + np.eye(len(x))*np.sum(x*x)/len(x), y)
        return kl.jy.ju.unit(np.rint(weights.T*10**9).astype('i8'))
    groups = [np.stack(sorted(g[10:13+i%3],key=lambda v:v.astype('<i2').tobytes()))
              for i,g in enumerate(block)]
    folds = []
    for side in range(3):
        keep = [g[np.arange(len(g))%3!=side] for g in groups]
        probe = [g[side::3] for g in groups]
        labels = np.repeat(np.arange(len(groups)),list(map(len,probe)))
        folds.append((fit(keep),np.concatenate(probe),labels))
    return kn.Local([str(i) for i in range(len(groups))],fit(groups),'',tuple(folds))


def rectangle(local,bank,exam):
    standard = kn.project(local,{'offer':bank})[0]
    outputs = [lb.rectangular(local,bank,price) for price in (1,4)]
    if not np.array_equal(standard,outputs[0]):
        raise ArithmeticError('price one changed KN')
    half = local.own.copy()
    rows = {kn.kf.row_key(x):x for x in bank}
    for i,k in kn.pairs(local.own,rows).items():
        half[i] = kl.jy.ju.unit((2*local.own[i]+rows[k])[None])[0]
    base,effects = score(exam,[local.own,half,*outputs],len(local.own))
    return dict(base=base,effects=effects)


def measure(train,exam):
    policies = ks.policies(ku.HISTORY.read_bytes())
    model = kl.kd.load(kl.kd.ARCHIVE/'kd_fit.json')
    for s,(school,held) in enumerate(zip(train,exam,strict=True)):
        for c in (2,4,6,8,12,16):
            test = held[:c].reshape(-1,2048)
            for mode in ('all','half'):
                if mode=='half' and c+c//2>len(school):
                    continue
                sources = school[:c] if mode=='all' else np.concatenate((school[:c//2],school[c:c+c//2]))
                bank = kl.teach(sources[:,:10])
                bank = lb.jv.unpack(lb.jv.payload(bank,anonymous=True))
                for n in (2,6,12):
                    x = ko._sort(school[:c,10:10+n])
                    yield dict(s=s,c=c,mode=mode,n=n,**square(x,bank,test,policies,model))
        for c in (3,5,9):
            local = unequal(school[:c])
            for width in (c-1,c+1):
                bank = kl.teach(school[:width,:10])
                result = rectangle(local,bank,held[:c].reshape(-1,2048))
                yield dict(s=s,c=c,mode='kn',n=width,**result)


def summarize(rows,price):
    index = {1:0,4:1}[price]
    groups = defaultdict(lambda:defaultdict(lambda:defaultdict(int)))
    for row in rows:
        mode = row['mode']
        target = groups[row['c'],mode][row['s']]
        if mode=='kn':
            mapping = {'local':0,'half':1,'lb':2+index}
        else:
            mapping = {**{k:j for j,k in enumerate(kr.METHODS)},
                       'lb':row['picks'][index][0],'age':row['picks'][index][1]}
        for k,j in mapping.items():
            r,h = row['effects'][j]
            target[k] += r-price*h
    for key, schools in groups.items():
        total = {k:sum(s[k] for s in schools.values()) for k in schools[0]}
        best = max((k for k in total if k!='lb'),key=total.get)
        diff = [s['lb']-s[best] for s in schools.values()]
        print(price,*key,total['lb'],best,total[best],sum(v>0 for v in diff),
              sum(v<0 for v in diff),sum(sorted(diff)[:-2]))


if __name__ == '__main__':
    if len(sys.argv)==2:
        rows = list(measure(*kl.pools(sys.argv[1])))
        if len(rows)!=288:
            raise ValueError('incomplete school schedule')
        print(kl.jo.wire(dict(schema='vw-scale-1',kk=kl.KK,kr=ks.KR,published=0,rows=rows)).decode())
    else:
        import json
        rows = json.loads(Path(__file__).with_name('lb.json').read_bytes())['rows']
        for price in (1,4):
            summarize(rows,price)
