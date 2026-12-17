"""Fixed synthetic Pareto study; no native or held selection."""
import numpy as np
from .lgm_reference import solve,displacement
from .fsa_reference import conditional_gram,kl
MUS=(0.,.01,.1,1.,10.,100.)
def study():
    rows=[]
    for seed in range(12):
        rng=np.random.default_rng(seed)
        a=rng.normal(size=(8,4));b=rng.normal(size=8)
        d=rng.normal(size=(12,4));z=rng.normal(size=9);j=rng.normal(size=(9,4))
        j[:,0]*=8
        g=conditional_gram(z,j)
        base=solve(a,b,.1)["coefficients"]
        for mu in MUS:
            r=solve(a,b,.1,mu,g);c=r["coefficients"]
            scale=np.linalg.norm(displacement(d,c))/np.linalg.norm(displacement(d,base))
            m=base*scale
            rows.append(dict(seed=seed,mu=mu,fit=r["fit"],fisher=r["fisher"],kl=kl(z,z+j@c),
                matched_fit=float(np.linalg.norm(a@m-b)**2),matched_fisher=float(m@g@m),matched_kl=kl(z,z+j@m),
                material_norm=float(np.linalg.norm(d@c)),matched_norm=float(np.linalg.norm(d@m))))
    return rows
