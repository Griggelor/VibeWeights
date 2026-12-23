"""Learning decisions are made from observed gaps and trial results. No exercise IDs."""
import numpy as np
from .reader11az import terms


def read_osc(w,out):
    # Align reflected frequencies, absorb phase, merge equivalent neurons.
    if w.shape!=(len(out),4) or not np.isfinite(w).all() or not np.isfinite(out).all():
        raise ValueError('invalid network')
    table={}
    for (a,b,d,t),weight in zip(w,out):
        if not (a==int(a) and b==int(b) and d==int(d) and 0<=d<=32):
            raise ValueError('incompatible basis')
        if a<0 or (a==0 and b<0):
            a,b,t=-a,-b,-t
        key=(int(a),int(b),int(d))
        pair=table.setdefault(key,[0.,0.])
        pair[0]+=float(weight*np.cos(t))
        if a or b:
            pair[1]-=float(weight*np.sin(t))
    return [list(k)+v for k,v in sorted(table.items()) if max(map(abs,v))>1.e-6]


def predict(spec,x):
    if spec['type']=='cheb':
        return terms(x)@spec['weights']
    if spec['type']!='osc':
        raise ValueError('unknown representation')
    a,b=x.T
    y=np.zeros(len(x))
    for i,j,d,c,s in spec['weights']:
        angle=np.pi*(i*a+j*b)
        y+=b**d*(c*np.cos(angle)+s*np.sin(angle))
    return y


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def score_gaps(x,y,v,truth):
    # Diagnostic baseline is fitted on examples isolated from the acceptance trials.
    h=lambda t:np.column_stack((np.ones(len(t)),t,t*t,t[:,0]*t[:,1]))
    pred=h(v)@np.linalg.lstsq(h(x),y,rcond=None)[0]
    return np.sqrt(np.mean((truth-pred)**2,axis=0))


def acquire(networks,reader,x,y,v,truth,budget,rng,random=False):
    gaps=score_gaps(x,y,v,truth)
    remain=list(range(len(networks)))
    kept,history={},[]
    while remain and len(kept)<budget:
        i=int(rng.choice(remain)) if random else max(remain,key=lambda j:gaps[j])
        remain.remove(i)
        trials=[]
        for j in rng.permutation(len(networks[i])):
            kind,w,out=networks[i][j]
            if kind=='osc':
                spec=dict(type=kind,weights=read_osc(w,out))
            elif kind=='relu':
                spec=dict(type='cheb',weights=reader.read((w,out)).tolist())
            else:
                raise ValueError('unsupported donor')
            error=rms(predict(spec,v)-truth[:,i])
            count=len(spec['weights'])*(5 if kind=='osc' else 1)
            trials.append((error+1.e-6*count,int(j),error,spec))
        _,j,error,spec=min(trials,key=lambda t:t[0])
        ok=bool(error<min(.03,gaps[i]))
        if ok:
            kept[i]=spec
        history.append(dict(slot=i,gap=float(gaps[i]),errors={str(k):e for _,k,e,_ in trials},
                            chosen=j if ok else None))
    return kept,history


def lesson_space(train,pool):
    from .child11ba import features
    from collections import Counter
    docs=[features(q) for q in train+pool]
    freq=Counter(k for t in docs for k in t)
    words=sorted(freq)
    idx={k:i for i,k in enumerate(words)}
    scale=np.array([np.log1p(len(docs)/freq[k]) for k in words])
    def vectors(phrases):
        x=np.zeros((len(phrases),len(words)))
        for i,text in enumerate(phrases):
            for k,v in features(text).items():
                if k in idx:
                    x[i,idx[k]]=v
        x*=scale
        return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-10)
    return words,scale,vectors


def soften(scores):
    z=(scores-np.max(scores))/.055
    z=np.exp(z)
    return z/z.sum()


def decide(k,targets,ask,calibration,budget,rng,random=False):
    """Rank by ambiguity, novelty and density. Pick a teacher by calibration draws."""
    n=len(targets)
    q=len(k)-n
    if budget>q or budget<0:
        raise ValueError('question budget')
    indexes=list(range(n))
    history=[]
    unseen=list(range(q))
    labels=list(targets)
    for _ in range(budget):
        s=np.array(unseen)+n
        cross=k[np.ix_(s,indexes)]
        head=np.linalg.solve(k[np.ix_(indexes,indexes)]+.12*np.eye(len(indexes)),np.array(labels))
        z=np.partition(cross@head,-2,axis=1)
        margin=z[:,-1]-z[:,-2]
        density=np.maximum(0,k[np.ix_(s,s)]).sum(1)
        score=(1-cross.max(1))*np.sqrt(density)/(1+margin)
        priority=rng.integers(len(s)) if random else np.argmax(score*rng.uniform(.96,1.04,len(s)))
        index=unseen.pop(int(priority))
        arm=max(calibration,key=lambda a:rng.beta(1+calibration[a][0],1+calibration[a][1]-calibration[a][0]))
        y=ask(arm,index)
        history.append(dict(index=index,teacher=arm,margin=float(margin[priority]),priority=float(score[priority]),
                            taught=int(np.argmax(y))))
        indexes.append(n+index)
        labels.append(soften(y))
    return history


def projector(x,k,y,indices,values):
    ids=list(range(len(y)))+[len(y)+int(i) for i in indices]
    goals=np.vstack((y,values)) if len(indices) else y
    coefficients=np.linalg.solve(k[np.ix_(ids,ids)]+.12*np.eye(len(ids)),goals)
    return x[ids].T@coefficients


def export(words,scale,head,names,skills,parent):
    # Fuse IDF and classifier into an 8-bit per-feature native readout.
    table={}
    for word,row in zip(words,scale[:,None]*head):
        fact=float(np.max(abs(row)))/127
        if fact>1.e-12:
            table[word]=[float('%.9g'%fact),np.rint(row/fact).astype(int).tolist()]
    import base64,json,zlib
    packed=json.dumps(table,separators=(',',':'),allow_nan=False).encode()
    return dict(format='VibeWeights-PT11BA-1',names=names,
                lexicon=base64.b64encode(zlib.compress(packed,9)).decode(),
                skills={str(k):v for k,v in skills.items()},parent=parent)


def retain(k,y,ids,goals):
    """Tune update size by withholding each new example and its whole putative class."""
    n=len(y)
    ids=np.asarray(ids,dtype=int)+n
    initial=np.arange(n)
    labels=goals.argmax(1)
    def trial(excluded):
        kept=np.setdiff1d(np.arange(len(ids)),excluded)
        ix=np.r_[initial,ids[kept]]
        a=np.linalg.solve(k[np.ix_(ix,ix)]+.12*np.eye(len(ix)),np.vstack((y,goals[kept])))
        return k[np.ix_(ids[excluded],ix)]@a
    start=trial(np.arange(len(ids)))
    single=np.vstack([trial([i]) for i in range(len(ids))])
    group=np.zeros_like(single)
    for label in np.unique(labels):
        indices=np.flatnonzero(labels==label)
        group[indices]=trial(indices)
    rows=[]
    for f in (0.,.25,.5,.75,1.):
        counts=[int((((1-f)*start+f*x).argmax(1)==labels).sum()) for x in (single,group)]
        rows.append(dict(factor=f,one=counts[0],group=counts[1]))
    winner=max(rows,key=lambda u:u['one']+u['group'])
    return winner['factor'],rows
