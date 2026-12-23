"""Shared-weight private recurrence for PT11AP regressors. No global learner state."""
import numpy as np
from .experts11ap import Experts
from .course11ai import require


class Reflect:
    def __init__(self,seed,width,source=None,gated=True):
        original = Experts(seed)._new('film',width) if source is None else source
        self.p = {k:np.array(v,float,copy=True) for k,v in original.items()}
        require(self.p['w'].shape==(width,64),'different source dimensions')
        self.p.update(revise=np.zeros((131,64)),gate=np.zeros((131,64)))
        self.gated = gated
        self.step = 0
        self.m = {k:np.zeros_like(v) for k,v in self.p.items()}
        self.v = {k:np.zeros_like(v) for k,v in self.p.items()}

    def save(self):
        return dict(step=self.step,gated=self.gated,**{name:{k:v.tolist() for k,v in d.items()}
                    for name,d in [('p',self.p),('m',self.m),('v',self.v)]})

    @classmethod
    def load(cls,s):
        model = cls(0,len(s['p']['w']),gated=s['gated'])
        for name in ('p','m','v'):
            values = {k:np.array(v,float) for k,v in s[name].items()}
            require(values.keys()==model.p.keys() and all(v.shape==model.p[k].shape and
                    np.isfinite(v).all() for k,v in values.items()),'bad state')
            setattr(model,name,values)
        model.step = s['step']
        return model

    def copy(self):
        from copy import deepcopy
        return deepcopy(self)

    def start(self,x):
        require(x.ndim==2 and len(x)>0 and x.shape[1]==len(self.p['w']) and
                np.isfinite(x).all(),'invalid inputs')
        z = np.clip(np.asarray(x,float),-5.,5.)/np.sqrt(x.shape[1])
        return z,np.tanh(z@self.p['w']+self.p['b'])

    def advance(self,h,s,i,budget):
        context = np.broadcast_to([1.,i/budget,budget/(4.+budget)],(len(h),3))
        u = np.column_stack((s,h,context))
        delta = np.tanh(u@self.p['revise'])
        beta = (.5+.5*np.tanh(u@self.p['gate'])) if self.gated else np.full_like(s,.5)
        gap = (h-s)+delta
        state = s+beta*gap
        out = np.tanh(state@self.p['v']+self.p['c'])
        return state,out,(u,delta,beta,gap)

    def paths(self,x,budget,cache=False):
        require(isinstance(budget,(int,np.integer)) and budget>0,'positive budget required')
        z,h = self.start(x)
        s,ys,tape = h,[],[]
        for i in range(1,budget+1):
            s,out,record = self.advance(h,s,i,budget)
            ys.append(out)
            if cache:
                tape.append(record)
        if cache:
            return z,h,s,out,tape
        return np.stack(ys,axis=1)

    def adaptive(self,x,budget,controller):
        # Compact the active set. Stopped rows receive no further computation.
        _,h = self.start(x)
        active,s = np.arange(len(h)),h
        seen = np.zeros((len(x),budget,32))
        result = np.zeros((len(x),32))
        used = np.zeros(len(x),int)
        for i in range(1,budget+1):
            s,y,_ = self.advance(h,s,i,budget)
            seen[active,i-1] = y
            used[active] = i
            result[active] = y
            keep = controller.more(seen[active,:i],budget)
            if not keep.any():
                break
            active,h,s = active[keep],h[keep],s[keep]
        return result,used

    def gradients(self,x,y,budget):
        z,h,s,out,tape = self.paths(x,budget,True)
        require(y.shape==out.shape and np.isfinite(y).all(),'invalid target')
        d = 2*(out-y)*(1-out*out)/out.size
        grad = {k:np.zeros_like(v) for k,v in self.p.items()}
        grad['v'],grad['c'] = s.T@d,d.sum(0)
        ds = d@self.p['v'].T
        dh = np.zeros_like(ds)
        for u,delta,beta,gap in reversed(tape):
            dr = ds*beta*(1-delta**2)
            grad['revise'] += u.T@dr
            du = dr@self.p['revise'].T
            if self.gated:
                dg = ds*gap*2*beta*(1-beta)
                grad['gate'] += u.T@dg
                du += dg@self.p['gate'].T
            dh += ds*beta+du[:,64:128]
            ds = ds*(1-beta)+du[:,:64]
        pre = (ds+dh)*(1-h*h)
        grad['w'],grad['b'] = z.T@pre,pre.sum(0)
        return grad

    def update(self,grad,lr=.002):
        self.step += 1
        for k,g in grad.items():
            self.m[k] = .9*self.m[k]+.1*g
            self.v[k] = .999*self.v[k]+.001*g*g
            self.p[k] -= lr*(self.m[k]/(1-.9**self.step))/(
                np.sqrt(self.v[k]/(1-.999**self.step))+1.e-8)

    def learn(self,x,y,budget,lr=.002,fast_weight=.2):
        grad = self.gradients(x,y,budget)
        if budget>1 and fast_weight:
            fast = self.gradients(x,y,1)
            for k in grad:
                grad[k] = (1-fast_weight)*grad[k]+fast_weight*fast[k]
        self.update(grad,lr)


def dream(student,anchor,x,steps,kind='self'):
    """Detached next-depth teachers. This interface deliberately has no truth input."""
    require(kind in ('self','shuffled') and student is not anchor,'invalid dream')
    for j,ids in enumerate(steps):
        depth = 1+j%3
        teacher = anchor if depth==3 else student
        target = teacher.paths(x[ids],depth+1)[:,-1].copy()
        if kind=='shuffled':
            target = np.roll(target,1,axis=0)
        student.learn(x[ids],target,depth,lr=.00045,fast_weight=0.)

