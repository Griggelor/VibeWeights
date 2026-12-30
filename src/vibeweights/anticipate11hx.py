"""Estimate reliability on the next contact using past prediction errors only."""
from dataclasses import dataclass

import numpy as np

from .choice11ht import mixture
from .specialists11gh import dot, vector


def decode(code):
    if type(code) is not int or not 0<=code<2048:
        raise ValueError('invalid forecast')
    label = ((code>>9)&1) ^ int(code<1024)
    return tuple(int((code>>k)&1!=label) for k in range(9))


def features(trace):
    # History may grow. Include a short estimate alongside cumulative evidence.
    errors = tuple(map(decode,trace))
    n = len(errors)
    bad = [row[7]==0 for row in errors]  # inverse of the initial GP2 won
    recent = bad[-4:]
    def rate(seq):
        return 100*sum(seq)//max(1,len(seq))
    return (100,100//(1+n),rate(bad),rate(recent),100*int(sum(recent)>=3),
            100*int(bool(bad) and bad[-1]),
            *(rate([row[k] for row in errors]) for k in range(9)),
            *(rate([row[k] for row in errors[-4:]]) for k in range(9)))


def fit(traces):
    x,y = [],[]
    for trace in traces:
        for i,code in enumerate(trace):
            x.append(features(trace[:i]))
            y.append([1-v for v in decode(code)])
    if not x:
        raise ValueError('no observed forecasts')
    a = np.array(x,dtype=np.float64)/100
    coef = np.linalg.solve(a.T@a+24*np.eye(a.shape[1]),a.T@np.array(y))
    return tuple(tuple(round(float(v)*10000) for v in row) for row in coef.T)


@dataclass(frozen=True,slots=True)
class Router:
    beta: tuple

    def __post_init__(self):
        if type(self.beta) is not tuple or len(self.beta)!=9:
            raise ValueError('missing routes')
        for r in self.beta:
            vector(r,24)

    def weights(self,trace):
        x = features(trace)
        # 50% is chance. Keep weak alternatives with small positive mass.
        return tuple(max(10000,dot(x,r)-500000)**3 for r in self.beta)

    def compile(self, panel, trace):
        if tuple(p.key for p in panel)!=('gp2','local','grid','grid_hl','wide','wide_hl',
                                         'short','inverse','project'):
            raise ValueError('different forecast order')
        return mixture(panel,self.weights(trace))


def shortcut(base,projected,lessons):
    recent = lessons[-4:]
    errors = sum((dot(base,x)<0)!=(y<0) for x,y in recent)
    return tuple(-v for v in projected) if 2*errors>len(recent) else projected
