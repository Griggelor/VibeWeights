"""Test across previously unseen networks. No forward call in the reader."""
import json
from pathlib import Path
import numpy as np
from vibeweights.reader11az import Reader,terms


def activations(x,v):
    return np.maximum(x@v[:,:2].T+v[:,2],0)


def experiment(seed):
    rng=np.random.default_rng(seed)
    grid=np.stack(np.meshgrid(*[np.linspace(-1,1,17)]*2),-1).reshape(-1,2)
    design=terms(grid)
    project=np.linalg.pinv(design)
    def donor(n):
        v=rng.normal(size=(n,3))
        v[:,2]*=.48
        h=activations(grid,v)
        # Different functions and independently initialised hidden weights.
        y=design@(rng.normal(size=15)/np.array([1+i+j for i in range(5) for j in range(5-i)]))
        out=np.linalg.solve(h.T@h+.08*np.eye(n),h.T@y)
        return v,out
    train=[donor(rng.choice([16,32,48])) for _ in range(768)]
    targets=np.stack([project@(activations(grid,v)@w) for v,w in train])
    reader=Reader().fit(train,targets)
    broken=Reader().fit(train,rng.permutation(targets))
    test=[donor(rng.choice([24,64,96])) for _ in range(128)]
    predicted=np.stack([reader.read(t) for t in test])
    changed=[]
    for v,w in test:
        p=rng.permutation(len(v))
        scale=np.exp(rng.uniform(-3,3,len(v)))
        changed.append(reader.read((v[p]*scale[:,None],w[p]/scale)))
    deviation=float(np.abs(changed-predicted).max())
    assert deviation<1.e-8
    # Only from this point on use the held-out donors for scoring and baselines.
    x=rng.uniform(-1,1,(1024,2))
    def evaluate(x):
        return np.stack([activations(x,v)@w for v,w in test])
    truth=evaluate(x)
    means=truth.mean(1,keepdims=True)
    total=np.sum((truth-means)**2,axis=1)
    def score(params):
        diff=params@terms(x).T-truth
        r2=1-np.sum(diff**2,axis=1)/total
        return dict(r2=float(1-np.sum(diff**2)/total.sum()),median=float(np.median(r2)),
                    p10=float(np.quantile(r2,.1)),rmse=float(np.sqrt((diff**2).mean())))
    results=dict(seed=seed,invariance=deviation,read=score(predicted),shuffled=score(np.stack(
        [reader.read((v,rng.permutation(w))) for v,w in test])),
        mismatched=score(np.stack([broken.read(t) for t in test])),
        projection=score(evaluate(grid)@project.T))
    samples=rng.uniform(-1,1,(128,2))
    for n in (8,32,128):
        d=terms(samples[:n])
        results['query'+str(n)]=score(evaluate(samples[:n])@d@np.linalg.inv(d.T@d+.05*np.eye(15)))
    return results


if __name__=='__main__':
    dest=Path('docs/evidence/pt11/weights11az/meta.json')
    runs=[experiment(s) for s in (21791,21792,21793)]
    dest.write_text(json.dumps(runs,indent=2)+'\n')
    for r in runs:
        print({k:round(v['r2'],5) if isinstance(v,dict) else v for k,v in r.items()})
