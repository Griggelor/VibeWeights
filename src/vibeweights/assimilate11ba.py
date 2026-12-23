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
