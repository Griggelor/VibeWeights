"""Private study controller and trainable heads. No curriculum or exam keys here."""
import json
from hashlib import sha256
from pathlib import Path
import numpy as np


class Agenda:
    """Compare learning progress, recent mistakes and time away in a growing registry."""
    def __init__(self, names, seed, mode='free'):
        if mode not in ('free','cycle'):
            raise ValueError(mode)
        self.mode = mode
        self.rng = np.random.default_rng(seed)
        self.stats = {}
        self.t = 0
        self.record = []
        for name in names:
            self.add(name)

    def add(self, name):
        if not name or name in self.stats:
            raise ValueError('duplicate or empty subject')
        self.stats[name] = [0, self.t, .5, .5, 0.]

    def choose(self):
        names = list(self.stats)
        if self.mode == 'cycle':
            return names[self.t % len(names)]
        n, last, recent, slow, progress = np.asarray(list(self.stats.values())).T
        # A declining error rewards productive practice. A relapse invites review.
        wait = (self.t-last)/len(names)
        value = (.42*recent + 1.8*np.abs(slow-recent) + .55*progress
                 + .22*np.log1p(wait) + .7/np.sqrt(1+n))
        # Sample, keeping every registered subject reachable.
        return names[int(np.argmax(value + self.rng.gumbel(0,.14,len(names))))]

    def observe(self, name, loss):
        if not 0 <= loss <= 1:
            raise ValueError('invalid feedback')
        n, _, recent, slow, progress = self.stats[name]
        self.t += 1
        self.stats[name] = [n+1,self.t, .78*recent+.22*loss,.97*slow+.03*loss,
                            .85*progress+.15*max(0.,recent-loss)]
        self.record.append([name,round(float(loss),6)])

    def state(self):
        return dict(mode=self.mode,stats=list(self.stats.items()),t=self.t,
                    rng=self.rng.bit_generator.state,record=self.record)

    @classmethod
    def load(cls, d):
        obj = cls([],0,d['mode'])
        obj.stats = {k:list(v) for k,v in d['stats']}
        obj.t, obj.record = d['t'], list(d['record'])
        obj.rng.bit_generator.state = d['rng']
        if obj.t != sum(r[0] for r in obj.stats.values()) or obj.t != len(obj.record):
            raise ValueError('agenda count')
        return obj


class Learner:
    """A small private neural predictor per input/output interface, with resumable Adam."""
    def __init__(self, width, outputs, seed, hidden=64):
        rng=np.random.default_rng(seed)
        self.w=[rng.normal(0,width**-.5,(width,hidden)), np.zeros(hidden),
                rng.normal(0,.04,(hidden,outputs)),np.zeros(outputs)]
        self.m=[np.zeros_like(p) for p in self.w]
        self.v=[np.zeros_like(p) for p in self.w]
        self.t=0

    def forward(self,x):
        a,b,c,d=self.w
        h=np.tanh(x@a+b)
        z=h@c+d
        p=np.exp(z-z.max(1,keepdims=True))
        return h,p/p.sum(1,keepdims=True)

    def scores(self,x):
        return self.forward(x)[1]

    def learn(self,x,y):
        h,p=self.forward(x)
        if len(y)!=len(x) or y.min()<0 or y.max()>=p.shape[1]:
            raise ValueError('bad labels')
        loss=float(np.mean(p.argmax(1)!=y))
        grad=p.copy()
        grad[np.arange(len(y)),y]-=1
        grad/=len(y)
        back=(grad@self.w[2].T)*(1-h*h)
        self.t+=1
        for param,m,v,g in zip(self.w,self.m,self.v,
                               [x.T@back,back.sum(0),h.T@grad,grad.sum(0)]):
            m*=.9
            m+=.1*g
            v*=.999
            v+=.001*g*g
            param-=.003*(m/(1-.9**self.t))/(np.sqrt(v/(1-.999**self.t))+1e-8)
        return loss

    def arrays(self):
        return [*self.w,*self.m,*self.v,np.array(self.t)]

    @classmethod
    def load(cls, arrays):
        obj=cls.__new__(cls)
        obj.w,obj.m,obj.v=arrays[:4],arrays[4:8],arrays[8:12]
        obj.t=int(arrays[12])
        return obj


def basis(x):
    """Reusable low-degree interaction features. No exercise or subject identifier."""
    a,b,c,d = np.asarray(x,dtype=float).T
    values=[a,b,c,d]
    features=[np.ones(len(a)), *values]
    for i, u in enumerate(values):
        for v in values[i:]:
            features.append(u*v)
        features.append(u**3)
        for j,v in enumerate(values):
            if i!=j:
                features.extend((u/v,u*v*v))
    features.extend((a*b*c,a*b*d,a*c*d,b*c*d))
    return np.column_stack(features)


class Function:
    """Incremental regression from numerical demonstrations. No answer lookup."""
    def __init__(self,width):
        self.xx=np.zeros((width,width))
        self.xy=np.zeros(width)
        self.w=np.zeros(width)
        self.n=0

    def learn(self,x,y):
        y=np.asarray(y,dtype=float)
        self.xx+=x.T@x
        self.xy+=x.T@y
        self.n+=len(x)
        scales=np.sqrt(np.maximum(np.diag(self.xx),1e-12))
        gram=self.xx/scales[:,None]/scales
        self.w=np.linalg.solve(gram+np.eye(len(scales))*1e-11,self.xy/scales)/scales

    def arrays(self):
        return [self.xx,self.xy,self.w,np.array(self.n)]

    @classmethod
    def load(cls,a):
        obj=cls.__new__(cls)
        obj.xx,obj.xy,obj.w=a[:3]
        obj.n=int(a[3])
        return obj


def seal(meta, arrays):
    h=sha256(json.dumps(meta,allow_nan=False,sort_keys=True,separators=(',',':')).encode())
    for name in sorted(arrays):
        a=arrays[name]
        h.update(str((name,str(a.dtype),a.shape)).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def write(path,meta,arrays):
    path=Path(path)
    token=seal(meta,arrays)
    if path.exists():
        raise FileExistsError(path)
    with path.open('xb') as f:
        np.savez_compressed(f,meta=json.dumps(meta,allow_nan=False),seal=token,**arrays)
    return token


def read(path,expected):
    with np.load(path,allow_pickle=False) as record:
        meta=json.loads(str(record['meta']))
        arrays={k:record[k] for k in record.files if k not in ('meta','seal')}
        if seal(meta,arrays)!=str(record['seal']) or expected!=str(record['seal']):
            raise ValueError('checkpoint drift')
    return meta,arrays
