"""Fixed two-direction linearized logit-control diagnostic, not semantic learning."""
import numpy as np
from .lgm_reference import solve
from .fsa_reference import conditional_gram,array

def design(logits,jacobians):
    if len(logits)!=3 or len(jacobians)!=3:raise ValueError("fixed calibration coverage")
    a=[];g=[];pairs=[]
    for z,j in zip(logits,jacobians,strict=True):
        z,j=array(z,1),array(j,2)
        if j.shape!=(len(z),2) or len(z)<2:raise ValueError("two directions and full vocabulary")
        ids=np.lexsort((np.arange(len(z)),-z))[:2]
        a.append(j[ids[1]]-j[ids[0]])
        g.append(conditional_gram(z,j));pairs.append(ids.tolist())
    a=np.stack(a);g=np.stack(g).mean(axis=0)
    scale=float(np.sqrt(np.mean(a*a)))
    gs=float(np.trace(g)/2)
    if not np.isfinite([scale,gs]).all() or min(scale,gs)<=0:raise ValueError("nonzero finite geometry")
    # Normalize design and Fisher separately. Fixed dimensionless synthetic goal.
    return a/scale,np.full(3,.25),g/gs,pairs,scale,gs

def controls(a,b,g,material_gram):
    m=array(material_gram,2)
    if m.shape!=(2,2) or not np.allclose(m,m.T) or np.linalg.eigvalsh(m).min()<=0:raise ValueError("independent material directions")
    def norm(c):return float(np.sqrt(c@m@c))
    def bounded(c):return c/max(1.,float(np.linalg.norm(c)))
    ridge=bounded(solve(a,b,.1)["coefficients"])
    fisher=bounded(solve(a,b,.1,1.,g)["coefficients"])
    matched=ridge*norm(fisher)/norm(ridge) if norm(ridge)>0 else np.zeros(2)
    # Adam on exactly the same LINEAR surrogate, not native CE.
    c=np.zeros(2);u=c.copy();v=c.copy()
    for i in range(1,17):
        grad=2*(a.T@(a@c-b)+.1*c)
        u=.9*u+.1*grad;v=.999*v+.001*grad**2
        c-=.02*(u/(1-.9**i))/(np.sqrt(v/(1-.999**i))+1e-8)
    arms=dict(ridge=ridge,fisher=fisher,matched=matched,adam_linear=bounded(c),parent=np.zeros(2))
    if any(np.linalg.norm(c)>2 for c in arms.values()):raise ValueError("bounded diagnostic displacement")
    return {k:dict(coefficients=c.tolist(),fit=float(np.linalg.norm(a@c-b)**2),material_norm=norm(c),
                   normalized_fisher=float(c@g@c)) for k,c in arms.items()}
