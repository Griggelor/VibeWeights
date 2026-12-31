"""Estimate signed reliability from paid observations and export a replacement."""
from dataclasses import dataclass
from math import sumprod
from .specialists11gh import name,vector,rounded,normalized,UNIT
from .source11is import _accuracy,_cos,_mean,_total
from .transfer11gz import Decision

WIDTH=17


def fit(records):
    import numpy as np
    design,target=zip(*records,strict=True)
    for x,y in zip(design,target,strict=True):
        vector(x,WIDTH)
        if type(y) is not int or y not in (-1000,1000):
            raise ValueError('invalid sign')
    a=np.asarray(design,dtype=np.float64)
    rhs=a.T@np.asarray(target,dtype=np.float64)
    weights=np.linalg.solve(a.T@a+2000000*np.eye(WIDTH),rhs)
    return tuple(round(float(c)*UNIT) for c in weights)


@dataclass(frozen=True,slots=True)
class Snapshot:
    own: tuple
    offers: tuple
    examples: tuple

    def __post_init__(self):
        n=len(vector(self.own))
        if (not any(self.own) or type(self.offers) is not tuple
                or any(type(p) is not tuple or len(p)!=2 or not name(p[0])
                       or not any(vector(p[1],n)) for p in self.offers)
                or len(dict(self.offers))!=len(self.offers)
                or type(self.examples) is not tuple or not self.examples
                or any(type(p) is not tuple or len(p)!=2 or not any(vector(p[0],n))
                       or type(p[1]) is not int or p[1] not in (-1,1) for p in self.examples)
                or len(set(x for x,_ in self.examples))!=len(self.examples)):
            raise ValueError('invalid transfer evidence')

    def without(self,key):
        if name(key) not in dict(self.offers):
            raise ValueError('unknown source')
        return Snapshot(self.own,tuple(p for p in self.offers if p[0]!=key),self.examples)

    def design(self):
        rows=[row for _,row in self.offers]
        result=[]
        for i,q in enumerate(rows):
            peers=rows[:i]+rows[i+1:]
            a=_accuracy(q,self.examples)
            b=rounded(_cos(q,self.own),10)
            c=_mean([rounded(_cos(q,r),10) for r in peers])
            e=_mean([_accuracy(r,self.examples) for r in peers])
            omitted=_total([normalized(r) for r in peers],len(self.own))
            whole=tuple(map(sum,zip(omitted,normalized(q),strict=True)))
            d=_mean([100*y*(int(sumprod(omitted,x)<0)-int(sumprod(whole,x)<0))
                     for x,y in self.examples])
            result.append((100,a,b,c,d,e,abs(a),abs(b),abs(c),abs(e),a*abs(a)//100,b*abs(b)//100,
                           c*e//100,a*abs(c)//100,b*abs(c)//100,a*abs(e)//100,c*abs(e)//100))
        return tuple(result)

    def weights(self,beta):
        vector(beta,WIDTH)
        return tuple(max(-1000,min(1000,rounded(sumprod(b,beta),UNIT))) for b in self.design())

    def combine(self,amounts,local=True):
        if type(local) is not bool or type(amounts) is not tuple or len(amounts)!=len(self.offers) or any(
                type(x) is not int or abs(x)>1000 for x in amounts):
            raise ValueError('invalid signed influence')
        columns=zip(normalized(self.own),*(normalized(r) for _,r in self.offers),strict=True)
        return tuple(sumprod((1000*int(local),*amounts),row) for row in columns)

    def compile(self,beta):
        return self.combine(self.weights(beta))

    def predict(self,x):
        if not any(vector(x,len(self.own))) or any(x==old for old,_ in self.examples):
            raise ValueError('invalid calibration question')
        votes=tuple(int(sumprod(q,x)<0) for _,q in self.offers)
        return Decision(x,int(sumprod(self.own,x)<0)),votes


def targets(decision,votes,success):
    """Only the executed binary decision is answered."""
    if type(decision) is not Decision or type(votes) is not tuple or any(
            type(b) is not int or b not in (0,1) for b in votes):
        raise ValueError('unexpected forecast')
    label=decision.observe(success)[1]
    return tuple(1000 if bit==int(label<0) else -1000 for bit in votes)
