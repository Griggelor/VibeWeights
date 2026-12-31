"""One-time directional assimilation into signed ridge moments, in the laboratory."""
from dataclasses import dataclass
from io import BytesIO

import numpy as np
if __package__:
    from . import cumulative11le as le
else:
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cumulative11le as le


def links(lessons, bank):
    """Only the first two lessons fit the teacher for the subsequent row trials."""
    from . import utility11jy as jy
    le._examples(lessons, 6)
    initial = jy.Local.fit(lessons[:,:2])
    if (type(bank) is not np.ndarray or bank.shape != initial.own.shape
            or bank.dtype.kind != 'i' or not bank.any(axis=1).all()):
        raise ValueError('incompatible bank')
    candidates = jy.ju.links(initial.own, bank, 0)['mutual']
    exam = lessons[:,2:].reshape(-1,bank.shape[1])
    gold = np.arange(len(bank)).repeat(4)
    paid = jy.effects(initial.own,bank,candidates,exam,gold)[:,jy.LEVELS.index(2)]
    accepted = np.where(paid[:,0]>paid[:,1], candidates, -1)
    final = jy.Local.fit(lessons)
    latest = jy.ju.links(final.own, bank, 0)['mutual']
    partial = jy.assigned(final.own, bank, final.cutoff)
    return dict(selected=accepted, early=candidates, latest=latest, partial=partial,
                shifted=np.roll(accepted,1))


def impulse(block, bank, mapping):
    """A fixed additive term, in units of X.T @ Y. Keep no bank in the student."""
    x = le._examples(block, 6)
    c,_,d = block.shape
    if (type(bank) is not np.ndarray or bank.shape != (c,d) or bank.dtype.kind != 'i'
            or bank.min() < -32768 or bank.max() > 32768 or not bank.any(axis=1).all()
            or type(mapping) is not np.ndarray or mapping.shape != (c,) or mapping.dtype.kind!='i'
            or mapping.min() < -1 or mapping.max() >= c
            or len(set(mapping[mapping>=0])) != np.count_nonzero(mapping>=0)):
        raise ValueError('invalid directional prior')
    penalty = np.sum(x*x)/len(x)
    w = x.T @ np.linalg.solve(x@x.T+penalty*np.eye(len(x)),np.eye(c).repeat(6,axis=0))
    scale = np.linalg.norm(w,axis=0)*penalty/2
    directions = bank.astype(float)
    directions /= np.linalg.norm(directions,axis=1,keepdims=True)
    return directions[mapping].T * np.where(mapping>=0,scale,0)


@dataclass(frozen=True)
class Student:
    """One or more independent students sharing the same local input factor."""
    count: int
    energy: int
    factor: np.ndarray
    signed: np.ndarray

    def __post_init__(self):
        f,b = self.factor,self.signed
        if (type(self.count) is not int or type(self.energy) is not int
                or not 0 < self.count <= self.energy < 2**53
                or any(type(a) is not np.ndarray or a.dtype!=np.float64 or not a.size
                       or not np.isfinite(a).all() for a in (f,b))
                or b.ndim!=3 or b.shape[-1]<2 or self.count<6*b.shape[-1]
                or self.count%(2*b.shape[-1]) or f.shape!=(min(self.count,len(b)),len(b))
                or not np.isclose(np.sum(f*f),self.energy,rtol=1e-10,atol=1e-8)):
            raise ValueError('inconsistent signed moments')
        f.setflags(write=False)
        b.setflags(write=False)

    @classmethod
    def start(cls, block, additions):
        x = le._examples(block, 6)
        c,_,d = block.shape
        if (type(additions) is not np.ndarray or additions.dtype!=np.float64
                or additions.ndim!=3 or additions.shape[::2]!=(d,c)
                or not additions.size or additions[:,0].any()):
            raise ValueError('invalid signed impulses')
        b = block.sum(axis=1,dtype=float).T[:,None,:]+additions
        return cls(len(x),int(np.sum(x*x)),le._factor(x),b)

    def advance(self, block):
        x = le._examples(block,2)
        d,_,c = self.signed.shape
        if block.shape!=(c,2,d):
            raise ValueError('changed local shape')
        return Student(self.count+len(x),self.energy+int(np.sum(x*x)),
                       le._factor(np.vstack((self.factor,x))),
                       self.signed+block.sum(axis=1,dtype=float).T[:,None,:])

    def heads(self):
        d,k,c = self.signed.shape
        f = self.factor
        b = self.signed.reshape(d,-1)
        p = self.energy/self.count
        y = np.linalg.solve(f@f.T + p*np.eye(len(f)), f@b)
        with np.errstate(over='raise',invalid='raise'):
            w = np.rint(((b-f.T@y)/p).T.reshape(k,c,d)*10**9).astype('i8')
            norm = np.linalg.norm(w,axis=2,keepdims=True)
            return np.rint(w*32768./np.where(norm==0,1,norm)).astype('i8')

    def withdraw(self):
        """Keep only the independently accumulated hard target track."""
        return Student(self.count,self.energy,self.factor.copy(),self.signed[:,:1].copy())

    def dump(self):
        out = BytesIO()
        np.savez(out,meta=np.array([self.count,self.energy],dtype='<i8'),
                 factor=self.factor,signed=self.signed)
        return out.getvalue()

    @classmethod
    def load(cls, raw):
        with np.load(BytesIO(raw),allow_pickle=False) as data:
            if sorted(data.files)!=['factor','meta','signed']:
                raise ValueError('unexpected signed state')
            meta = data['meta']
            if meta.shape!=(2,) or meta.dtype!=np.dtype('<i8'):
                raise ValueError('invalid signed metadata')
            return cls(*meta.tolist(),data['factor'],data['signed'])


def _resume():
    with np.load(BytesIO(sys.stdin.buffer.read()),allow_pickle=False) as data:
        if sorted(data.files)!=['lessons','state']:
            raise ValueError('unexpected inputs')
        state = Student.load(data['state'].tobytes())
        later = data['lessons']
    if later.ndim!=3 or later.shape[1]!=20 or state.count!=6*len(later):
        raise ValueError('unexpected lesson schedule')
    local = state.withdraw()
    if not np.array_equal(state.heads()[0],local.heads()[0]):
        raise ArithmeticError('inconsistent withdrawal')
    history = [state.heads()]
    for lesson in np.split(later,10,axis=1):
        state = state.advance(lesson)
        local = local.advance(lesson)
        if not np.array_equal(state.withdraw().signed,local.signed):
            raise ArithmeticError('withdrawn moment diverged')
        history.append(state.heads())
    out = BytesIO()
    np.save(out,np.stack(history),allow_pickle=False)
    sys.stdout.buffer.write(out.getvalue())


if __name__ == '__main__':
    _resume()
