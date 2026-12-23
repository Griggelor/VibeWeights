"""Learn document-to-measurement heads from probe outcomes, never from test answers."""
import numpy as np
from documents11bb import documents
from vibeweights.compiler11bb import words,numbers,note


def states(rng,n):
    x=rng.normal(size=(n,3))
    return x/np.linalg.norm(x,axis=1,keepdims=True)


def reference(rows,x):
    # Direct trace of a noisy quantum effect on the input density matrices.
    p=np.array([[[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]]])
    rho=(np.eye(2)+np.einsum('ij,jkl->ikl',x,p))/2
    out=[]
    for row in rows:
        operator=p['XYZ'.index(row['axis'])]
        sign=1 if row['sign']=='Plus' else -1
        project=(np.eye(2)+sign*operator)/2
        f=row['rate']/100
        effect=(1-f)*project+f*(np.eye(2)-project)
        out.append(np.einsum('ijk,kj->i',rho,effect).real)
    return np.array(out)


def learn_tags(texts,labels):
    # Keep words present across every training paraphrase of one class only.
    groups=[words(t) for t in texts]
    result=[]
    for j in sorted(set(labels)):
        pos=set.intersection(*(g for g,v in zip(groups,labels) if v==j))
        neg=set.union(*(g for g,v in zip(groups,labels) if v!=j))
        result.append(sorted(pos-neg))
    if not all(result):
        raise ValueError('not enough anchors')
    return result


def factorize(texts,w):
    axes=abs(w[:,1:]).argmax(1)
    gain=w[np.arange(len(w)),1+axes]
    nums=np.array([numbers(t)[0] for t in texts])
    fit=np.linalg.lstsq(np.c_[nums,np.ones(len(nums))],abs(gain),rcond=None)[0]
    return dict(axis=learn_tags(texts,axes),sign=learn_tags(texts,gain>0),
                units=sorted(set.intersection(*(words(t) for t in texts))),
                fit=fit.round(12).tolist(),center=round(float(w[:,0].mean()),12),
                low=float(nums.min()),high=float(nums.max()))


def kernel_read(k,y):
    # Nonlinear readout of layer similarity to the training documents.
    k=(1+np.asarray(k))**3
    return k@np.linalg.solve(k[:len(y)]+.03*np.eye(len(y)),y)


def score(w,ref,aug):
    pred=w@aug.T
    i=abs(w[:,1:]).argmax(1)
    return dict(rmse=float(np.sqrt(np.mean((pred-ref)**2))),outside=int(((pred< -1.e-8)|(pred>1+1.e-8)).sum()),
                maxerr=float(abs(pred-ref).max()),outside_some_state=int(((w[:,0]-np.linalg.norm(w[:,1:],axis=1)<-1.e-8)|
                             (w[:,0]+np.linalg.norm(w[:,1:],axis=1)>1+1.e-8)).sum()))


def experiment(cache):
    rows=documents()
    texts=[r['text'] for r in rows]
    if texts!=cache['texts'] or cache['train']!=72:
        raise ValueError('layer corpus does not match')
    n=cache['train']
    m=n+sum(r['split']=='cal' for r in rows)
    learn,cal,test=rows[:n],rows[n:m],rows[m:]
    rng=np.random.default_rng(5508)
    x=states(rng,24)
    w=np.linalg.lstsq(np.c_[np.ones(len(x)),x],reference(learn,x).T,rcond=None)[0].T
    pred={k:kernel_read(v,w) for k,v in cache['gram'].items()}
    contexts=list(pred)
    rule=factorize(texts[:n],w)
    refused=[]
    for i,text in enumerate(texts[m:]):
        try:
            note(text,rule,expanded=False)
        except ValueError:
            refused.append(i)
    pred['local']=np.stack([note(t,rule) for t in texts])
    pred['permuted']=kernel_read(cache['gram']['final'],rng.permutation(w))
    # Lexical baseline with no factorization.
    bag=sorted(set.union(*(words(t) for t in texts[:n])))
    lex=np.array([[float(k in words(t)) for k in bag]+[numbers(t)[0]/40] for t in texts])
    lex-=lex[:n].mean(0)
    lex/=np.linalg.norm(lex,axis=1,keepdims=True)
    pred['lexical']=kernel_read(lex@lex[:n].T,w)
    dev=states(rng,64)
    control=reference(cal,dev)
    quality={k:score(v[n:m],control,np.c_[np.ones(len(dev)),dev])['rmse'] for k,v in pred.items()}
    layer=min(contexts,key=quality.get)
    chosen=min([layer,'local','lexical'],key=quality.get)
    saved=pred[chosen][m:].copy()
    new=states(rng,256)
    targets=reference(test,new)
    scores={k:score(v[m:],targets,np.c_[np.ones(len(new)),new]) for k,v in pred.items()}
    # Compare one wording switch with changing an axis, sign or rate.
    def distances(v):
        a,b=np.split(v[m:],2)
        return dict(paraphrase=float(np.linalg.norm(a-b,axis=1).mean()),
          sign=float(np.linalg.norm(a-a[np.arange(len(a))^1],axis=1).mean()),
          rate=float(np.linalg.norm(a[:18]-a[6:],axis=1).mean()))
    return dict(layer=layer,chosen=chosen,calibration=quality,test=scores,
                changes={k:distances(pred[k]) for k in [layer,chosen,'lexical']},
                strict_refusals=refused,counts=[n,m-n,len(test)]),rule,saved,new,targets
