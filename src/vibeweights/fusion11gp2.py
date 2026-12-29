"""Learn shared linear fusion coefficients from binary feedback on paid uses."""
from dataclasses import dataclass

import numpy as np

from .fused11gm import Head
from .probe11gp import Workshop
from .specialists11gh import UNIT, dot, normalized, reliability, rounded, vector

GRID = 1000
WIDTH = 10
RIDGE = 12


def alignment(x,y):
    # Signed square cosine, well-defined even before any own instruction.
    return reliability(x,y)-reliability(tuple(-v for v in x),y)


def basis(local,count,rows):
    """Build the same representation after any arrival, lesson or withdrawal."""
    own = normalized(vector(local))
    if type(count) is not int or count<0 or type(rows) is not tuple:
        raise ValueError('invalid own experience or deliveries')
    if not rows:
        raise ValueError('a local-only activity needs no fusion fit')
    for row in rows:
        vector(row,len(own))
    n = len(rows)
    support = rounded(count*UNIT,4+count)
    relation = tuple(alignment(local,row) for row in rows)
    agreement = tuple(rounded(sum(alignment(row,v) for j,v in enumerate(rows) if j!=i),max(n-1,1))
                      for i,row in enumerate(rows))
    amount = rounded(sum(relation),n)
    donor = tuple(normalized(row) for row in rows)
    columns = []
    for i,x in enumerate(own):
        features = [x*UNIT,x*support,x*amount]
        weighted = [0]*7
        for d,r,a in zip(donor,relation,agreement,strict=True):
            for k,signal in enumerate((UNIT,support,UNIT*int(not count),r,abs(r),a,rounded(r*a,UNIT))):
                weighted[k] += d[i]*signal
        columns.append(tuple(rounded(v*GRID,UNIT**2) for v in features)
                       +tuple(rounded(v*GRID,n*UNIT**2) for v in weighted))
    return tuple(columns)


def designs(state):
    if type(state) is not Workshop or state.mode!='uniform':
        raise ValueError('expected paid observations on the uniform route')
    counts = dict(state.counts)
    result = {}
    for w,own in state.local.weights:
        rows = tuple(v for _,word,_,_,v in state.deliveries if word==w)
        if rows:
            result[w] = basis(own,counts[w],rows)
    return result


@dataclass(frozen=True,slots=True)
class Use:
    features: tuple
    answer: int

    def __post_init__(self):
        vector(self.features,WIDTH)
        if type(self.answer) is not int or self.answer not in (0,1):
            raise ValueError('expected a binary decision')

    def observe(self,success):
        if type(success) is not bool:
            raise ValueError('expected actual success flag')
        return self.features,1 if (self.answer==0)==success else -1


def predict(state,tasks):
    """The host will score only these committed decisions."""
    rows = designs(state)
    head = state.head()
    uses = []
    for w,x in tasks:
        answer = head.solve(((w,x),))[0]
        if w in rows:
            z = tuple(dot(x,col) for col in zip(*rows[w],strict=True))
        else:
            z = (0,)*WIDTH
        uses.append(Use(z,answer))
    return tuple(uses)


def fit(observations):
    observations = tuple(observations)
    if not observations:
        raise ValueError('no instruction')
    features,targets = zip(*observations,strict=True)
    for x,y in observations:
        vector(x,WIDTH)
        if type(y) is not int or y not in (-1,1):
            raise ValueError('invalid signed result')
    x = np.asarray(features,dtype=np.float64)/GRID
    y = np.column_stack((targets,targets[1:]+targets[:1]))
    solution = np.linalg.solve(x.T@x+RIDGE*np.eye(WIDTH),x.T@y)
    return tuple(tuple(round(float(v)*UNIT) for v in row) for row in solution.T)


def combine(state,weights):
    vector(weights,WIDTH)
    rows = designs(state)
    return Head.build({w:tuple(dot(x,weights) for x in rows[w]) if w in rows else v
                       for w,v in state.local.weights})
