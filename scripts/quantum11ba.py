"""Numerical teaching environment. No physics functions in the exported student."""
import numpy as np


def simulator(x):
    a,b=x.T
    t,u=np.pi*a,np.pi*b
    p=(1+b)/2
    z=np.cos(t)
    h=np.sin(t)
    v=h*np.cos(u)
    e=-np.cos(t-u)
    return np.column_stack(((1+v)/2,(1+h*np.sin(u))/2,(1+z)/2,
             (1+p*z)/2,e,(1+e)/2,1-(1-p*p)*h**2/2,
             2*p*(z+h),p*(1-z)/2,1-v*v,(1+p*h)/2,(1-e)/4))


def matrices(x):
    """Independent density-matrix and tensor-product score for the twelve experiments."""
    eye=np.eye(2)
    X=np.array([[0,1],[1,0]])
    Y=np.array([[0,-1j],[1j,0]])
    Z=np.diag([1,-1])
    zero=(eye+Z)/2
    plus=(eye+X)/2
    singlet=np.array([0,1,-1,0])/np.sqrt(2)
    phi=np.array([1,0,0,1])/np.sqrt(2)
    def axis(t):
        return np.cos(t)*Z+np.sin(t)*X
    def outer(s):
        return np.outer(s,s.conj())
    def ev(r,o):
        return np.trace(r@o).real
    def pair(s,A,B):
        return ev(outer(s),np.kron(A,B))
    def point(a,b):
        t,u=np.pi*a,np.pi*b
        p=(b+1)/2
        psi=np.array([np.cos(t/2),np.sin(t/2)*np.exp(1j*u)])
        r=outer(psi)
        ph=p*r+(1-p)*np.diag(np.diag(r))
        pure=outer(np.array([np.cos(t/2),np.sin(t/2)]))
        interfer=outer(np.array([1,np.exp(1j*t)])/np.sqrt(2))
        A,B=axis(t),axis(u)
        U,V=(eye+A)/2,(eye+B)/2
        werner=p*outer(singlet)+(1-p)*np.eye(4)/4
        bell=np.kron(Z,axis(t)+axis(-t))+np.kron(X,axis(t)-axis(-t))
        k0,k1=np.diag([1,np.sqrt(p)]),np.array([[0,np.sqrt(1-p)],[0,0]])
        damp=k0@r@k0.T+k1@r@k1.T
        return [ev(r,plus),ev(r,(eye+Y)/2),ev(r,zero),ev(p*interfer+(1-p)*eye/2,plus),
                pair(singlet,A,B),pair(singlet,U,V)+pair(singlet,eye-U,eye-V),
                ev(ph,ph),-ev(werner,bell),ev(damp,eye-zero),
                ev(r,X@X)-ev(r,X)**2,ev(p*pure+(1-p)*eye/2,plus),pair(phi,U,V)]
    return np.array([point(*pair_) for pair_ in x])


def candidates(rng):
    # Fixed random-feature networks. Learn all output edges from examples.
    x=rng.uniform(-1,1,(2048,2))
    y=simulator(x)
    w=np.array([(i,j,k,rng.uniform(-np.pi,np.pi)) for i in range(-2,3)
                for j in range(-2,3) for k in range(3) for _ in range(4)])
    rng.shuffle(w)
    h=osc(x,w)
    weights=np.linalg.solve(h.T@h+1e-8*np.eye(len(w)),h.T@y)
    r=rng.normal(size=(192,3))
    g=np.maximum(0,x@r[:,:2].T+r[:,2])
    relu=np.linalg.solve(g.T@g+.003*np.eye(len(r)),g.T@y)
    bad=rng.permutation(weights)
    return [[('osc',w,weights[:,i]),('osc',w,bad[:,i]),('relu',r,relu[:,i])]
            for i in range(y.shape[1])]


def osc(x,w):
    return np.cos(np.pi*(x@w[:,:2].T)+w[:,3])*x[:,1,None]**w[:,2]


def metatrain():
    from vibeweights.reader11az import Reader,terms
    rng=np.random.default_rng(216400)
    grid=np.stack(np.meshgrid(*[np.linspace(-1,1,17)]*2),-1).reshape(-1,2)
    project=np.linalg.pinv(terms(grid))
    samples,targets=[],[]
    for _ in range(768):
        v=rng.normal(size=(rng.choice([16,32,48]),3))
        v[:,2]*=.48
        h=np.maximum(grid@v[:,:2].T+v[:,2],0)
        out=np.linalg.solve(h.T@h+.08*np.eye(len(v)),h.T@terms(grid)@rng.normal(size=15))
        samples.append((v,out))
        targets.append(project@(h@out))
    return Reader().fit(samples,np.stack(targets))
