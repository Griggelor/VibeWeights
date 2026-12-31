"""Learn shared row construction from binary consequences, independent of input width."""
from dataclasses import dataclass
from threading import Lock

import numpy as np

from .effort11hy import Learner, average
from .specialists11gh import UNIT, dot, normalized, rounded, vector
from .transfer11gz import Decision

CONTEXT = 8
BASIC = CONTEXT*7
EXTENDED = CONTEXT*9


def columns(learner):
    """Integer design per coordinate. No query or future outcome is involved."""
    snapshot = learner.snapshot()
    rows = learner.candidates()
    prior = rows[0]
    past = snapshot.lessons
    errors,confirmed = [],[]
    for x,y in past:
        group = confirmed if (dot(prior,x)<0)==(y<0) else errors
        group.append(tuple(y*z for z in x))
    def total(items):
        return tuple(map(sum,zip(*items,strict=True))) if items else (0,)*len(prior)
    extra = total(errors),total(confirmed[-4:])
    s = snapshot.signals
    context = (100,s[1],s[2],s[3],s[4],s[10],s[11],s[17])
    axes = tuple(map(normalized,(*rows,snapshot.bank,*extra)))
    return tuple(tuple(rounded(z*c,100000) for z in axis for c in context)
                 for axis in zip(*axes,strict=True))


def example(design,x,action,success):
    """One realized application yields one regression target."""
    if type(action) is not Decision or action.feature!=x:
        raise ValueError('unbound use')
    y = action.observe(success)[1]
    return tuple(dot(x,col) for col in zip(*design,strict=True)),1000*y


def fit(samples):
    records = tuple(samples)
    if not records:
        raise ValueError('missing paid applications')
    for row,y in records:
        vector(row,EXTENDED)
        if type(y) is not int or y not in (-1000,1000):
            raise ValueError('invalid signed target')
    features,targets = zip(*records,strict=True)
    full = np.asarray(features,dtype=np.float64)
    def solve(n):
        a = full[:,:n]
        beta = np.linalg.solve(a.T@a+2000000*np.eye(n),a.T@targets)
        return tuple(round(float(c)*UNIT) for c in beta)
    return solve(BASIC),solve(EXTENDED)


def compiled(learner,coefficients):
    if type(coefficients) is not tuple or len(coefficients)!=2:
        raise ValueError('invalid pair of fits')
    io,ip = coefficients
    vector(io,BASIC)
    vector(ip,EXTENDED)
    design = columns(learner)
    s = learner.snapshot()
    return (s.projected,s.bank,tuple(dot(row[:BASIC],io) for row in design),
            tuple(dot(row,ip) for row in design))


@dataclass(frozen=True,slots=True)
class Forecast:
    decision: Decision
    votes: tuple


class Composer:
    """The bank and the second-level weights consume the same observed outcome."""
    def __init__(self,word,initial,offers,beta,coefficients):
        self._word = word
        self._initial = initial
        self._offers = offers
        self._beta = beta
        self._labels = []
        self._inner = Learner.from_paid(word,initial,offers,beta)
        self._fit = coefficients
        self._lock = Lock()
        self._mass = (1,3,2,2)
        self._pending = None
        self._rows = compiled(self._inner,coefficients)

    def issue(self,x):
        with self._lock:
            if self._pending is not None:
                raise ValueError('waiting for one result')
            choice = Decision(x,int(dot(average(self._rows,self._mass),x)<0))
            votes = tuple(int(dot(v,x)<0) for v in self._rows)
            ticket = Forecast(choice,votes)
            self._pending = ticket,self._inner.issue(x)
            return ticket

    def settle(self,ticket,success):
        with self._lock:
            if self._pending is None or self._pending[0] is not ticket:
                raise ValueError('incorrect or repeated application')
            inner = self._pending[1]
            if success is None:
                self._inner.finish(inner,None)
            else:
                y = ticket.decision.observe(success)[1]
                self._inner.finish(inner,inner.answer==int(y<0))
                updated = tuple(m*(3 if vote==int(y<0) else 1)
                                for m,vote in zip(self._mass,ticket.votes,strict=True))
                total = sum(updated)
                self._mass = tuple(rounded(UNIT*(124*m+total),128*total) for m in updated)
            self._labels.append((ticket.decision.feature,None if success is None else int(y<0)))
            self._rows = compiled(self._inner,self._fit)
            self._pending = None

    def state(self):
        with self._lock:
            if self._pending is not None:
                raise ValueError('unfinished use')
            return (*self._rows,average(self._rows,self._mass)),self._mass

    def without(self,index):
        """Build a replacement from the current ordered purchases and retained labels.

        Callers own the previous state. No previous votes or learned masses
        may cross this boundary. Index refers to the current tuple of offers.
        """
        with self._lock:
            if self._pending is not None or type(index) is not int or not 0<=index<len(self._offers):
                raise ValueError('unfinished use or unknown offer')
            keep = self._offers[:index]+self._offers[index+1:]
            revised = Composer(self._word,self._initial,keep,self._beta,self._fit)
            trace = []
            for x,label in self._labels:
                ticket = revised.issue(x)
                bit = ticket.decision.answer
                revised.settle(ticket,None if label is None else bit==label)
                trace.append(sum(v<<i for i,v in enumerate((*ticket.votes,bit))))
            return revised,trace
