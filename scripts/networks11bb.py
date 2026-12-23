"""Blind pool of fitted one-layer sine and gated networks. Labels stay with scorer."""
import numpy as np
from quantum11ba import simulator,matrices
from vibeweights.transfer11bb import (grid,rmse,cosine,discover,evaluate,from_behavior,choose,NeuronReader)


class Network:
    def __init__(self,w,r,v=None):
        self.w,self.r,self.v=w,r,v

    def tensors(self,number):
        parts=[self.w.T if number%2 else self.w,self.r]
        if self.v is not None:
            parts.append(self.v)
        return tuple(parts[::-1] if number%3 else parts)

    def __call__(self,x):
        z=x@self.w[:,:2].T+self.w[:,2]
        if self.v is None:
            return np.sin(z)@self.r
        return ((z/(1+np.exp(-z)))*(x@self.v[:,:2].T+self.v[:,2]))@self.r

    def permute(self,p,break_edges=False):
        return Network(self.w[p],self.r if break_edges else self.r[p],None if self.v is None else self.v[p])

    def flat(self):
        return np.concatenate([a.ravel() for a in self.tensors(0)])


def teach(rng,width,gated):
    x=rng.uniform(-1,1,(2600,2))
    w=rng.uniform(-6.9,6.9,(width,3))
    v=rng.normal(size=w.shape) if gated else None
    h=Network(w,np.eye(width),v)(x)
    y=simulator(x)
    coef=np.linalg.solve(h.T@h+.000001*np.eye(width),h.T@y)
    return [Network(w,c,v) for c in coef.T]


def run(seed,reader,old):
    rng=np.random.default_rng(seed)
    sine=teach(rng,139+seed%37,False)
    gate=teach(rng,254+seed%41,True)
    diag=rng.uniform(-1,1,(19,2))
    valid=rng.uniform(-1,1,(32,2))
    base,check=matrices(diag),matrices(valid)
    pool=[]
    evidence=[]
    types=[]
    primary=[]
    for i in range(base.shape[1]):
        # Change which family supplies each target between runs.
        gated=(i+seed)%2
        net=(gate if gated else sine)[i]
        kind='gated' if gated else 'sine'
        p=rng.permutation(len(net.r))
        exact=net.permute(p)
        bad=net.permute(p,True)
        evidence.append(dict(raw=cosine(net.flat(),exact.flat()),equivalent=rmse(net(diag)-exact(diag)),
                       damaged=rmse(net(diag)-bad(diag))))
        pool.extend([exact,bad])
        types.extend([kind,'broken'])
        primary.append(exact)
    order=rng.permutation(len(pool))
    pool=[pool[i] for i in order]
    types=[types[i] for i in order]
    # The learner sees stripped arrays and sampled outputs, never generator metadata.
    responses=np.stack([m(diag) for m in pool])
    guesses=[discover(m.tensors(i),diag,responses[i]) for i,m in enumerate(pool)]
    inventory=[{'found':g[0] if g else None,'rank':len(m.r),'true':t}
               for g,t,m in zip(guesses,types,pool)]
    tasks=sorted(set(range(base.shape[1]))-set(old))
    gains=[]
    for i in tasks:
        distance=np.sqrt(np.mean((responses-base[:,i])**2,axis=1))
        gains.append((float(distance.min()),i,np.argsort(distance)))
    kept,logs={},[]
    for _,i,ranked in sorted(gains):
        if not (np.mean((responses[ranked[0]]-base[:,i])**2)**.5<.03):
            continue
        k=int(ranked[0])
        g=guesses[k]
        trials=[]
        if g is not None and g[0]=='sin':
            try:
                trials.append(('reader',reader.read(g[1],g[2]),0))
            except ValueError:
                pass
        # Probe-driven expansion. Do not query the donor further once it passes.
        winner=choose(trials,valid,check[:,i])
        spent=0
        for n in (6,10,14,18):
            if winner:
                break
            c=from_behavior(pool[k],n)
            spent+=n*n
            trials.append(('behavior',c,spent))
            winner=choose(trials,valid,check[:,i])
        logs.append(dict(slot=i,source=k,match=rmse(responses[k]-base[:,i]),queries=spent,
                         validation=[rmse(evaluate(c,valid)-check[:,i]) for _,c,_ in trials],
                         method=winner[1] if winner else 'declined'))
        if winner:
            kept[i]=winner[2]
    # Freeze all choices before evaluating counterfactuals.
    x=np.vstack((np.random.default_rng(116005).uniform(-1,1,(1024,2)),grid(7),
                 np.stack(np.meshgrid(*[np.linspace(-1,1,7)]*2),-1).reshape(-1,2)))
    gold=matrices(x)
    for entry in logs:
        i,k=entry['slot'],entry['source']
        def score(z):
            return rmse(z-gold[:,i])
        comp={}
        comp['original']=score(pool[k](x))
        comp['direct36']=score(evaluate(from_behavior(lambda t:simulator(t)[:,i],6),x))
        comp['query36']=score(evaluate(from_behavior(pool[k],6),x))
        comp['query196']=score(evaluate(from_behavior(pool[k],14),x))
        comp['wrong196']=score(evaluate(from_behavior(primary[(i+1)%len(primary)],14),x))
        # Equal task-specific evidence (including validation) without additional donor calls.
        h=np.vstack((diag,valid))
        def fit(t):
            a,b=t.T
            return np.stack([a**j*b**l for j in range(6) for l in range(6-j)],1)
        comp['no_donor51']=score(fit(x)@np.linalg.lstsq(fit(h),np.r_[base[:,i],check[:,i]],rcond=None)[0])
        comp['known_rule_grid']=score(evaluate(from_behavior(lambda t:simulator(t)[:,i],14),x))
        if i in kept:
            z=evaluate(kept[i],x)
            comp['actual']=score(z)
            comp['worst']=float(abs(z-gold[:,i]).max())
        entry['test']=comp
    return kept,dict(seed=seed,inventory=inventory,pairs=evidence,decisions=logs,diag_queries=len(pool)*len(diag))
