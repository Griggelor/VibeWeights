"""Frozen task lookup, weight readout, distillation and controls on identical split."""
from pathlib import Path
import json,sys
import numpy as np
from studio11ay import Studio,ROOT
from vibeweights.language11az import Tokens,fit,unit,scores,average
from vibeweights.life11ay import LESSONS,formula
D=ROOT/'docs/evidence/pt11/weights11az'
QUESTIONS=json.loads((D/'questions.json').read_text(encoding='utf-8'))
N=len(QUESTIONS['train'])


def keys(x):
    a,b,c,d=x.T
    values=[a+b,a-b,a*b,2*a,(a+b+c)/3,2*(a+b),a*b/2,a/b,a*d*d+b*d+c,2*a*d+b,
            a*d*d/2+b*d,a*c+b*d,a*d-b*c,a+d,(a-b)*c-d,a*(a+1)/2,a*b+c*d,a*b+c+d,
            2*(a+b+c+d),(a-c)**2+(b-d)**2,2*(a*b+a*c+b*c),a*a+b*b+c*c+d*d,a*b+c-d,
            (a+b)*c+d,6*(a+b),(a*b+c*d)/2,a+b*(c+d),(a+b-c-d)**2,2*a*b*c,a*(b+c)-d]
    names=[s.split()[0] for s in (D.parent/'transfer11ax/families.txt').read_text(encoding='utf-8').splitlines()[1:] if s.strip()]
    mapping=dict(zip(names,values,strict=True))
    for i,f in enumerate(LESSONS.values()):
        mapping['fahrt'+str(i)]=f(a,b,c,d)
    mapping.update(wurzel=np.sqrt(a+b),kombination=a*b*c*d)
    result=[]
    for group in ('a','b'):
        file=json.loads((D.parent/f'transfer11ax/{group}.json').read_text(encoding='utf-8'))
        assert QUESTIONS[group]==sum(file.values(),[])
        result.extend(k for k in file for _ in file[k])
    result+=['fahrt'+str(i//2) for i in range(16)]
    result+=json.loads((D/'fresh.json').read_text(encoding='utf-8'))
    return np.stack([mapping[k] for k in result])


def dataset():
    s=Studio(ROOT).model
    x=np.random.default_rng(551202).uniform(.25,23,(256,4))
    assert set(s.work.known)==set(QUESTIONS['train'])
    source=[]
    choices=[]
    def label(op,text=None):
        value=formula(s.work.w,op,x)
        for i,v in enumerate(choices):
            if np.allclose(v,value,rtol=1.e-7,atol=1.e-7):
                return i
        assert text
        source.append(text)
        choices.append(value)
        return len(choices)-1
    train=np.array([label(s.work.known[t],t) for t in QUESTIONS['train']])
    gold=keys(x)
    mask=np.isclose(gold[:,None],np.array(choices)[None,:,:],rtol=1.e-7,atol=1.e-7).all(2)
    assert (mask.sum(1)==1).all(),np.where(mask.sum(1)!=1)
    docs=sum(QUESTIONS.values(),[])
    old=np.array([label(r[0]) for r in s.routes(docs[N:])])
    return np.eye(len(choices))[train],source,mask.argmax(1),docs,old


def report(gold,p):
    correct=p==gold
    return [int(correct[a:b].sum()) for a,b in [(0,90),(90,180),(180,196),(196,228),(212,220),(0,228)]]


if __name__=='__main__':
    y,sources,gold,docs,old=dataset()
    print(y.shape,report(gold,old))
    if len(sys.argv)<3:
        sys.exit(0)
    root,tok=map(Path,sys.argv[1:3])
    rows=json.loads((root/'rows.json').read_text())
    codec=Tokens(tok)
    for t,r in zip(docs,rows,strict=True):
        assert codec.encode(t)==r,(t,r,codec.encode(t))
    results={'local':old}
    rng=np.random.default_rng(78124)
    signals=dict(np.load(root/'signals.npz',allow_pickle=False))
    raw=dict(np.load(root/'weights.npz',allow_pickle=False))
    words=average(rows,**raw)
    signals['lexicon']=words
    signals['shuffled_lexicon']=average(rows,raw['ids'],rng.permutation(raw['w']))
    for name,x in signals.items():
        assert len(x)==len(docs) and np.isfinite(x).all()
        z=unit(x-x[:N].mean(0))
        results[name+'_nearest']=y[(z[N:]@z[:N].T).argmax(1)].argmax(1)
        results[name]=scores(x[N:],fit(x[:N],y)).argmax(1)
    full=signals['final']
    teacher=fit(full[:N],y)
    results['shuffled_routes']=scores(full[N:],fit(full[:N],rng.permutation(y))).argmax(1)
    soft=scores(full[:N],teacher)
    from vibeweights.transfer11ax import kernel
    k=kernel(docs[:N],docs)
    plain=np.linalg.solve(k[:N]+.12*np.eye(N),y)
    pupil=np.linalg.solve(k[:N]+.12*np.eye(N),soft)
    results['student_only']=(k[N:]@plain).argmax(1)
    results['student_soft']=(k[N:]@pupil).argmax(1)
    results['distilled']=scores(words[N:],fit(words[:N],soft)).argmax(1)
    # A student limited to the vocabulary in the original lessons.
    subset=np.unique(np.concatenate(rows[:N]))
    m=np.isin(raw['ids'],subset)
    vocab=raw['ids'][m]
    w=raw['w'][m]
    fallback=w.mean(0)
    lookup={i:v for i,v in zip(vocab,w)}
    closed=np.stack([np.mean([lookup.get(i,fallback) for i in r[:-1]],axis=0) for r in rows])
    results['closed']=scores(closed[N:],fit(closed[:N],y)).argmax(1)
    results['closed_distilled']=scores(closed[N:],fit(closed[:N],soft)).argmax(1)
    result={k:report(gold,v) for k,v in results.items()}
    for k,v in result.items():
        print(k,v)
    for key in ('local','lexicon','final','distilled','closed','closed_distilled'):
        a,b=old==gold,results[key]==gold
        print(key,'fixed',sum(~a&b),'lost',sum(a&~b))
    for k,v in [('summary',result),('predictions',dict(sources=sources,gold=gold.tolist(),**{k:v.tolist() for k,v in results.items()}))]:
        (D/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=1 if k=='summary' else None)+'\n',encoding='utf-8')
