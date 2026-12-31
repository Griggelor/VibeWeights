"""One-versus-one handwriting transfer. Compile centering into each intercept."""
from dataclasses import dataclass
from itertools import combinations
from math import sumprod
from random import Random

import numpy as np
from . import source11is as s
from .choice11ht import fuse
from .fused11gm import Head
from .specialists11gh import normalized, vector

PAIRS=tuple(combinations(range(10),2))
ARMS=('is','fixed','if','gate_if','gp2','mistakes','mean','own','ridge','ridge_mean','reverse','one','none')


def split(labels,seed):
    if type(seed) is not int or any(type(y) is not int or not 0<=y<10 for y in labels):
        raise ValueError('class or seed')
    return tuple(tuple(Random(f'iy-split-{seed}-{k}').sample([i for i,y in enumerate(labels) if y==k],73))
                 for k in range(10))


def center(x,origin):
    return tuple(6*a-b for a,b in zip(x,origin,strict=True))


def export(rows,origins):
    """Plain linear head on raw intensities with a final constant of one."""
    if len(rows)!=len(PAIRS) or len(origins)!=len(PAIRS):
        raise ValueError('incomplete vote')
    return Head.build({str(j):tuple(6*k for k in row)+(-sumprod(row,origins[j]),)
                       for j,row in enumerate(rows)})


def centroid(data):
    x,y=zip(*data,strict=True)
    return tuple(sumprod(col,y) for col in zip(*x,strict=True))


def ridge(data):
    x,y=map(lambda a:np.asarray(a,dtype=np.float64),zip(*data,strict=True))
    gram=x@x.T
    penalty=np.trace(gram)/len(x)
    if not penalty>0:
        raise ValueError('empty image energy')
    weights=x.T@np.linalg.solve(gram+np.eye(len(x))*penalty,y)
    return tuple(round(float(c)*10**9) for c in weights)


@dataclass(frozen=True,slots=True)
class Offer:
    direction: tuple
    fitted: tuple

    def __post_init__(self):
        if not any(vector(self.direction)) or not any(vector(self.fitted,len(self.direction))):
            raise ValueError('empty contribution')

    def inverted(self):
        return Offer(tuple(-v for v in self.direction),tuple(-v for v in self.fitted))


def prepare(images,indices,j,seed):
    a,b=PAIRS[j]
    def portion(i,k):
        return tuple((images[t],label) for key,label in ((a,1),(b,-1)) for t in indices[key][i:k])
    origin=tuple(map(sum,zip(*(x for x,_ in portion(64,67)),strict=True)))
    def samples(i,k):
        return tuple((center(x,origin),y) for x,y in portion(i,k))
    def donor(data):
        return Offer(centroid(data),ridge(data))
    initial=samples(64,67)
    visits=list(samples(67,73))
    Random(f'iy-events-{seed}-{j}').shuffle(visits)
    return origin,initial,tuple(visits),tuple(donor(samples(i,i+32)) for i in (0,32))


def combined(rows):
    return tuple(map(sum,zip(*map(normalized,rows),strict=True)))


def play(j,initial,visits,offers):
    receiver=s.Receiver(str(j),initial,offers)
    for x,label in visits:
        if type(label) is not int or label not in (-1,1):
            raise ValueError('expected binary feedback')
        t=receiver.issue(x)
        receiver.settle(t,t.chosen.answer==int(label<0))
    return receiver


def train(j,initial,visits,offers,beta,model,control):
    """No examiner, global original images or fault map is passed to the receiver."""
    if len(offers)!=2 or not all(type(v) is Offer for v in offers):
        raise ValueError('expected two inputs')
    directions=tuple(t.direction for t in offers)
    named=tuple(zip(('a','b'),directions,strict=True))
    agent=play(j,initial,visits,named)
    ev=agent.evidence()
    credits=ev.credits(model.gates)
    labels=initial+ev.events
    own=centroid(labels)
    linear=ridge(labels)
    def fixed(amounts):
        return tuple(sumprod(z,control) for z in ev.design(amounts))
    counts=[sum((sumprod(x,q)<0)==(y<0) for x,y in labels) for q in directions]
    trusted=tuple(1000*int(n>9) for n in counts)
    flipped=tuple((key,tuple(-v for v in row) if n<9 else row)
                  for (key,row),n in zip(named,counts,strict=True))
    opposite=play(j,initial,visits,flipped).evidence()
    old=s.Learner.from_paid(str(j),initial,directions,beta)
    for x,y in ev.events:
        decision=old.issue(x)
        old.finish(decision,decision.answer==int(y<0))
    one=agent.without('a')
    none=one.without('b')
    if (one.evidence()!=play(j,initial,visits,named[1:]).evidence()
            or none.evidence()!=play(j,initial,visits,()).evidence()):
        raise ArithmeticError('stale handwriting contribution')
    main=ev.compile(model)
    return (main,fixed((1000,1000)),old.snapshot().bank,ev.bank(credits),
            fuse(labels,directions,beta),fixed(trusted),combined((own,*directions)),own,linear,
            combined((linear,offers[0].fitted,offers[1].fitted)),
            main if flipped==named else opposite.compile(model),
            one.evidence().compile(model),none.evidence().compile(model)),credits


def vote(answers):
    if (answers.ndim!=2 or answers.shape[1]!=len(PAIRS) or answers.dtype.kind not in 'iub'
            or not np.isin(answers,(0,1)).all()):
        raise ValueError('invalid tournament')
    scores=np.zeros((len(answers),10),dtype=np.int16)
    for j,(a,b) in enumerate(PAIRS):
        v=answers[:,j].astype(np.int16)
        scores[:,a]+=1-v
        scores[:,b]+=v
    return scores.argmax(axis=1),int(((scores==scores.max(axis=1)[:,None]).sum(axis=1)>1).sum())
