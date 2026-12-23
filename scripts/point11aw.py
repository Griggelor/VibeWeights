"""Probe the informational value of the matched video, on whole unseen lectures."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from vibeweights.campus11au import Learner,seal
from worksheet11aw import HERE,SEEDS,require


def load(root):
    meta=json.loads((root/'pointing.json').read_text())
    with np.load(root/'pointing.npz',allow_pickle=False) as pack:
        require({k:sha256(pack[k].tobytes()).hexdigest() for k in pack.files}==meta['hashes'],'changed input')
        num,t,y,point=pack['events'].T
        x=pack['text'].astype(float)
        v=pack['image'].astype(float)
    tr=np.flatnonzero(num%4!=0)
    te=np.flatnonzero(num%4==0)
    require(not set(num[tr])&set(num[te]) and len(np.unique(num[te]))>=2,'invalid split')
    v=np.clip((v-v[tr].mean(0))/np.maximum(v[tr].std(0),.0001),-4,4)
    v/=np.sqrt(np.mean((v[tr]**2).sum(1))/np.mean((x[tr]**2).sum(1)))
    swap=np.arange(len(y))
    for k in np.unique(num[te]):
        ids=np.flatnonzero(num==k)
        swap[ids]=np.roll(ids,len(ids)//2)
    require((num[swap]==num).all(),'off-course shuffle')
    return num,y,point,tr,te,x,v,swap,meta['hashes']


def count(p,y,mask):
    idx=np.flatnonzero(mask)
    q=p[idx]
    return [int((q.argmax(1)==y[idx]).sum()),len(idx),
            round(float(-np.log(q[np.arange(len(idx)),y[idx]].clip(1.e-20)).sum()),6)]


def probe(root):
    num,y,point,tr,te,x,v,swap,hashes=load(root)
    freq=np.bincount(y[tr],minlength=10)
    allx={'text':x,'video':v,'both':np.hstack([x,v])}
    result=dict(train=len(tr),test=len(te),distribution=freq.tolist(),hashes=hashes,lines=[])
    for seed in SEEDS:
        rng=np.random.default_rng([seed,987])
        nets={k:Learner(a.shape[1],10,seed+7,32) for k,a in allx.items()}
        for _ in range(8):
            order=rng.permutation(tr)
            for start in range(0,len(order),64):
                ids=order[start:start+64]
                for k,net in nets.items():
                    net.learn(allx[k][ids],y[ids])
        preds={k:m.scores(allx[k][te]) for k,m in nets.items()}
        preds['wrong']=nets['both'].scores(np.hstack([x[te],v[swap[te]]]))
        preds['prior']=np.tile((freq+1)/(freq.sum()+10),(len(te),1))
        info=dict(seed=seed,state=seal({}, {k+str(j):b for k,m in nets.items() for j,b in enumerate(m.arrays())}))
        groups={'all':np.ones(len(te),bool),'reference':point[te]==1,'other':point[te]==0}
        groups.update({str(n):num[te]==n for n in np.unique(num[te])})
        info['results']={k:{g:count(p,y[te],m) for g,m in groups.items()} for k,p in preds.items()}
        result['lines'].append(info)
    return result


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('root',type=Path)
    args.add_argument('--record',action='store_true')
    opt=args.parse_args()
    res=probe(opt.root)
    for k in ('prior','text','video','both','wrong'):
        for g in ('all','reference'):
            a,b,l=np.sum([r['results'][k][g] for r in res['lines']],axis=0)
            print(k,g,a,b,round(a/b,4),round(l/b,4))
    if opt.record:
        (opt.root/'probe.json').write_text(json.dumps(res,indent=1)+'\n')
    else:
        require(res==json.loads((HERE/'probe.json').read_text()),'lecture replay')
