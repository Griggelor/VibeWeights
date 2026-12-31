"""Estimate source value and project signed evidence into a single portable row.

The binary task reveals the true bit from an answer and its correctness. Do
not reuse this observation model when the action changes the target.
"""
from dataclasses import dataclass
from math import isqrt, sumprod
from threading import Lock

import numpy as np

from .choice11ht import project
from .effort11hy import Learner
from .specialists11gh import UNIT, name, normalized, rounded, vector
from .transfer11gz import Decision

CAL = 16
CONTEXT = 24
SIZE = 6*CONTEXT
RIDGE = 2000000


def _total(rows, width):
    return tuple(map(sum,zip(*rows,strict=True))) if rows else (0,)*width


def _signed(x, y):
    return tuple(v*y for v in x)


def _mean(values):
    return rounded(sum(values),len(values)) if values else 0


def _cos(a,b):
    # Thousandths. Multiply before the integer square root.
    norm = isqrt(UNIT*sumprod(a,a)*sumprod(b,b))
    return rounded(UNIT*sumprod(a,b),norm) if norm else 0


def _accuracy(row,history):
    return _mean([100 if (sumprod(x,row)<0)==(y<0) else -100 for x,y in history])


def _quality(q,initial,peers,own,observed,margins):
    first = _accuracy(q,initial)
    angle = rounded(_cos(q,own),10)
    agreement = _mean([rounded(_cos(q,v),10) for v in peers])
    results = _accuracy(q,observed)
    excess = _mean(margins)
    opening = _accuracy(q,observed[:len(observed)//3])
    return (100,first,angle,agreement,results,excess,opening,
            first*first//100,angle*angle//100,agreement*agreement//100,
            first*agreement//100,angle*agreement//100,results*agreement//100,
            results*first//100,abs(results),opening*first//100)


@dataclass(frozen=True, slots=True)
class Ballot:
    chosen: Decision
    votes: tuple
    omitted: tuple


@dataclass(frozen=True, slots=True)
class Model:
    gates: tuple
    motion: tuple

    def __post_init__(self):
        vector(self.gates,CAL)
        vector(self.motion,SIZE)


def fit(samples,width):
    """Single-output ridge. Integer inputs and integer serialized result."""
    records = tuple(samples)
    if not records or width not in (CAL,SIZE):
        raise ValueError('missing or unknown regression')
    for row,value in records:
        vector(row,width)
        if type(value) is not int or abs(value)>2000:
            raise ValueError('invalid paid target')
    data = np.asarray([r for r,_ in records],dtype=np.float64)
    labels = np.asarray([v for _,v in records],dtype=np.float64)
    gram = data.T@data + RIDGE*np.eye(width)
    return tuple(round(float(c)*UNIT) for c in np.linalg.solve(gram,data.T@labels))


class Receiver:
    """One activity. Removal replays only retained evidence in a new receiver."""
    def __init__(self,word,initial,sources):
        self.word = name(word)
        if type(initial) is not tuple or not initial or type(sources) is not tuple:
            raise ValueError('expected initial observations and named sources')
        size = None
        for record in initial:
            if (type(record) is not tuple or len(record)!=2 or not any(vector(record[0],size))
                    or type(record[1]) is not int or record[1] not in (-1,1)):
                raise ValueError('invalid initial observation')
            size = len(record[0])
        if (any(type(s) is not tuple or len(s)!=2 or not name(s[0])
                or not any(vector(s[1],size)) for s in sources)
                or len(dict(sources))!=len(sources)):
            raise ValueError('ambiguous source')
        self.initial,self.sources = initial,tuple(sorted(sources))
        self.own = _total([_signed(*item) for item in initial],size)
        self._width = size
        self._seen = {x for x,_ in initial}
        if len(self._seen)!=len(initial):
            raise ValueError('duplicate initial observation')
        unit = tuple(normalized(q) for _,q in self.sources)
        self._full = tuple(4*a+b for a,b in zip(_total(unit,size),normalized(self.own),strict=True))
        self._omit = tuple(tuple(a-4*b for a,b in zip(self._full,r,strict=True)) for r in unit)
        self._pending = None
        self._events = []
        self._differences = [[] for _ in unit]
        self._lock = Lock()

    def ballot(self,x):
        if not any(vector(x,self._width)):
            raise ValueError('zero question')
        bit = int(sumprod(self._full,x)<0)
        return Ballot(Decision(x,bit),tuple(int(sumprod(q,x)<0) for _,q in self.sources),
                      tuple(int(sumprod(v,x)<0) for v in self._omit))

    def issue(self,x):
        with self._lock:
            ticket = self.ballot(x)
            if self._pending is not None or x in self._seen:
                raise ValueError('duplicate or pending question')
            self._pending = ticket
            return ticket

    def settle(self,ticket,success):
        with self._lock:
            if self._pending is None or self._pending is not ticket:
                raise ValueError('unexpected or consumed ballot')
            x = ticket.chosen.feature
            y = None
            if success is not None:
                _,y = ticket.chosen.observe(success)
                for log,v in zip(self._differences,ticket.omitted,strict=True):
                    log.append(100*(int(success)-int(v==int(y<0))))
            self._events.append((x,y))
            self._seen.add(x)
            self._pending = None

    def _ready(self):
        if self._pending is not None:
            raise ValueError('outstanding feedback')

    def evidence(self):
        with self._lock:
            self._ready()
            observed = tuple((x,y) for x,y in self._events if y is not None)
            features = tuple(_quality(row,self.initial,[v for k,v in self.sources if k!=key],
                                      self.own,observed,deltas)
                             for (key,row),deltas in zip(self.sources,self._differences,strict=True))
            return Evidence(self.word,self.initial,self.sources,tuple(self._events),features)

    def without(self,key):
        with self._lock:
            self._ready()
            if name(key) not in dict(self.sources):
                raise ValueError('source not present')
            other = Receiver(self.word,self.initial,tuple(s for s in self.sources if s[0]!=key))
            for x,y in self._events:
                ticket = other.issue(x)
                other.settle(ticket,None if y is None else ticket.chosen.answer==int(y<0))
            return other


@dataclass(frozen=True, slots=True)
class Evidence:
    word: str
    initial: tuple
    sources: tuple
    events: tuple
    features: tuple

    def credits(self,gates):
        vector(gates,CAL)
        return tuple(min(1000,max(0,rounded(sumprod(gates,x),UNIT))) for x in self.features)

    def prior(self,credits):
        if credits or self.sources:
            if min(vector(credits,len(self.sources)))<0 or max(credits)>1000:
                raise ValueError('invalid credit')
        n = len(self.initial[0][0])
        local = normalized(_total([_signed(*p) for p in self.initial],n))
        rows = [local]+[normalized(q) for _,q in self.sources]
        return tuple(sumprod((250,*credits),v) for v in zip(*rows,strict=True))

    def bank(self,credits):
        learner = Learner(self.word,self.prior(credits))
        for x,y in self.events:
            t = learner.issue(x)
            learner.finish(t,None if y is None else t.answer==int(y<0))
        return learner.snapshot().bank

    def design(self,credits):
        base = normalized(self.prior(credits))
        seen = [(x,y) for x,y in self.events if y is not None]
        n = len(seen)
        signed = [_signed(x,y) for x,y in seen]
        hit = [100 if (sumprod(x,base)<0)==(y<0) else -100 for x,y in seen]
        errors = [z for z,h in zip(signed,hit,strict=True) if h<0]
        older = _mean(hit[:n//3])
        tail = _mean(hit[n//3:])
        end = _mean(hit[-max(1,n//3):])
        rate = _mean(hit)
        prior = _accuracy(base,self.initial)
        # Interactions distinguish reversal from a short run of isolated errors.
        context = (100,100//(1+n),100*(len(self.events)-n)//max(1,len(self.events)),
                   prior,rate,older,tail,end,abs(rate),abs(tail),abs(end),
                   rate**2//100,tail**2//100,end**2//100,older*tail//100,tail*end//100,
                   100*int(tail<=-75),100*int(end==-100),100*int(tail==100),
                   100*int(rate>=75),100*int(n<=4),_mean(hit[-2:]),
                   rounded(_cos(base,_total(signed,len(base))),10),
                   rounded(_cos(base,_total(signed[n//3:],len(base))),10))
        warm = base
        for item in seen:
            warm = project(warm,item)
        axes = [base,warm]+[normalized(_total(g,len(base))) for g in
                            (signed,signed[n//3:],signed[-3:],errors)]
        return tuple(tuple(rounded(z*c,100000) for z in col for c in context)
                     for col in zip(*axes,strict=True))

    def compile(self,model):
        if type(model) is not Model:
            raise ValueError('missing calibration')
        return tuple(sumprod(row,model.motion) for row in self.design(self.credits(model.gates)))
