"""Local linear-logit cross-entropy quadratic and material-norm trust region.
Synthetic reference only: ignores model-logit second derivatives and BF16 rounding.
"""
import numpy as np
from .fsa_reference import array,logprob,conditional_gram

def _psd(x,n,positive=False):
    a=array(x,2)
    if a.shape!=(n,n) or not np.allclose(a,a.T,rtol=1e-12,atol=1e-14):
        raise ValueError("matched symmetric geometry")
    a=(a+a.T)*.5
    e,v=np.linalg.eigh(a);scale=max(float(np.max(np.abs(e))),1e-300)
    if e[0]<-1e-12*scale or (positive and e[0]<=1e-12*scale):
        raise ValueError("resolved positive material metric or PSD Fisher")
    return (v*np.maximum(e,0))@v.T

def balanced_weights(lengths,groups,balance=.5):
    """Match token CE / equal-stratum mean sequence CE, including EOS targets."""
    if len(lengths)!=len(groups) or not lengths or not np.isfinite(balance) or not 0<=balance<=1:
        raise ValueError("complete sequence groups")
    if any(type(n) is not int or n<=0 for n in lengths):raise ValueError("positive sequence lengths")
    unique=set(groups)
    return np.concatenate([np.full(n,(1-balance)/sum(lengths)+balance/(len(unique)*groups.count(g)*n)) for n,g in zip(lengths,groups)])

def ce_geometry(logits,jacobians,targets,weights):
    """Exact CE derivatives in a frozen linear-logit model."""
    if not len(logits)==len(jacobians)==len(targets)==len(weights) or not len(logits):
        raise ValueError("complete token positions")
    w=array(weights,1)
    if np.any(w<0) or not np.isclose(w.sum(),1.,rtol=1e-12,atol=1e-14):
        raise ValueError("normalized nonnegative weights")
    n=array(jacobians[0],2).shape[1]
    if n>64:raise ValueError("bounded small coefficient basis")
    g=np.zeros(n);h=np.zeros((n,n));ce=0.
    for z,j,y,v in zip(logits,jacobians,targets,w,strict=True):
        z,j=array(z,1),array(j,2)
        if j.shape!=(len(z),n) or not isinstance(y,(int,np.integer)) or not 0<=y<len(z):
            raise ValueError("matched vocabulary and actual target")
        p=logprob(z)
        ce-=v*p[y];g+=v*(np.exp(p)@j-j[y]);h+=v*conditional_gram(z,j)
    if not np.isfinite(ce) or not np.isfinite(g).all() or not np.isfinite(h).all():raise ValueError("finite local geometry")
    return dict(ce=float(ce),gradient=g,hessian=(h+h.T)*.5)

def trust_step(gradient,hessian,protected,material,lam,mu,radius):
    """Minimize g.c + .5 c.H.c + .5 lambda c.M.c + .5 mu c.F.c
    subject to sqrt(c.M.c)<=radius. Solve via whitening and scalar multiplier.
    """
    g=array(gradient,1);n=len(g)
    if n>64 or not np.isfinite([lam,mu,radius]).all() or lam<=0 or mu<0 or radius<=0:
        raise ValueError("bounded positive regularization and radius")
    h=_psd(hessian,n);f=_psd(protected,n);m=_psd(material,n,positive=True)
    l=np.linalg.cholesky(m)
    # c = L^-T x; norm in material metric is Euclidean norm of x.
    p=np.linalg.solve(l,np.eye(n))
    k=p@(h+mu*f)@p.T+lam*np.eye(n);k=(k+k.T)*.5
    q=p@g
    e,v=np.linalg.eigh(k);qv=v.T@q
    if e[0]<=0 or not np.isfinite(e).all():raise ValueError("resolved positive curvature")
    def x_at(t):return -qv/(e+t)
    t=0.;x=x_at(t)
    if np.linalg.norm(x)>radius:
        low=0.;high=max(float(np.linalg.norm(qv)/radius),1e-300)
        if not np.isfinite(high):raise ValueError("unresolved trust radius")
        for _ in range(100):
            mid=(low+high)*.5
            if np.linalg.norm(x_at(mid))>radius:low=mid
            else:high=mid
        t=high;x=x_at(t)
    c=np.linalg.solve(l.T,v@x)
    norm=float(np.sqrt(c@m@c))
    residual=float(np.linalg.norm(g+(h+mu*f+(lam+t)*m)@c))
    if not np.isfinite([norm,residual,t]).all() or norm>radius*(1+1e-10):
        raise ValueError("unresolved material trust step")
    return dict(coefficients=c,material_norm=norm,multiplier=t,stationarity=residual,
        predicted_ce_change=float(g@c+.5*c@h@c),protected_quadratic=float(.5*c@f@c))
