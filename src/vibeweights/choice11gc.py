"""Estimate the value of a paid intervention from delayed factual returns.

The host binds a single executed plan to a ticket and authenticates observations.
Only the decision features and fitted rows travel to a new application.
"""
from dataclasses import dataclass
from math import fsum, isfinite
import re

import numpy as np

from .assess11fa import ACTIONS, PRICE, encode, pin
from .demand11fr import finish
from .shared11ff import Offer, allocate
from .tensor11cn import parse_json

SCALE = 128
WIDTH = 22


def _integer(x):
    return type(x) is int and x >= 0


def _confirmed(digest):
    return type(digest) is str and re.fullmatch('[a-f0-9]{64}',digest) is not None


def _offers(offers):
    if (type(offers) is not tuple or any(type(o) is not Offer for o in offers)
            or len(set(o.case.key for o in offers)) != len(offers)):
        raise ValueError('invalid or duplicate offers')


def features(offers,reported):
    """Report density and known outcomes are available before buying anything."""
    _offers(offers)
    if not _integer(reported) or reported>len(offers):
        raise ValueError('invalid visible offers')
    disputed = [o.case for o in offers[:reported]]
    rate = (1+reported)/(2+len(offers))
    confirmed = (1+sum(c.status=='confirmed' for c in disputed))/(2+reported)
    returned = (1+sum(c.status=='withdrawn' for c in disputed))/(2+reported)
    rows = []
    for i,o in enumerate(offers):
        c = o.case
        own = int(i>=reported)
        if own and (o.free!='keep' or tuple(dict(o.gains)) != ('check',)):
            raise ValueError('invalid proactive offer')
        row = (*c.features(),own,own*c.previous,own*c.original_value,own*c.other_value,
               rate,confirmed,returned,rate*own,c.previous*rate,c.original_value*c.previous)
        rows.append(tuple(round(SCALE*v) for v in row))
    return tuple(rows)


def validate(offers,first,plan,left,*,exact=False):
    _offers(offers)
    if (type(exact) is not bool or type(first) is not tuple or type(plan) is not tuple or not _integer(left)
            or len(plan)!=len(offers) or len(first)!=len(offers)):
        raise ValueError('invalid order')
    spent = 0
    for o,initial,a in zip(offers,first,plan,strict=True):
        if (type(a) is not str or type(initial) is not str or
                (a!=o.free and a not in dict(o.gains)) or
                initial!=o.free and initial!=a):
            raise ValueError('unavailable action or changed first order')
        spent += PRICE[a]-PRICE[initial]
    if spent>left or exact and spent!=left:
        raise ValueError('incorrect spending')
    return spent


@dataclass(frozen=True,slots=True)
class Head:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or len(self.weights)!=len(ACTIONS)
                or any(type(r) is not tuple or len(r)!=WIDTH or
                       any(type(v) is not float or not isfinite(8*WIDTH*v) for v in r)
                       for r in self.weights)):
            raise ValueError('invalid value estimates')

    def value(self,x,a):
        if a=='hold':
            return 0.
        w = self.weights[ACTIONS.index(a)]
        y = fsum(v*f/SCALE for v,f in zip(w,x,strict=True))
        return min(1.,max(-4.,y))

    def adjust(self,offers,reported):
        revised = []
        for o,x in zip(offers,features(offers,reported),strict=True):
            base = self.value(x,o.free)
            revised.append(Offer(o.case,o.free,tuple((a,self.value(x,a)-base) for a,_ in o.gains)))
        return tuple(revised)

    def pack(self):
        return encode(dict(schema='vw-choice-1',scale=SCALE,weights=self.weights))

    @classmethod
    def unpack(cls,raw,expected):
        if type(raw) is not bytes or pin(raw)!=expected:
            raise ValueError('wrong learned values')
        try:
            head = cls(tuple(map(tuple,parse_json(raw)['weights'])))
        except (KeyError,TypeError) as err:
            raise ValueError('invalid learned values') from err
        if head.pack()!=raw:
            raise ValueError('noncanonical learned values')
        return head


def _task(offers,topics,shares,first,left,remaining,fee):
    _offers(offers)
    if (type(remaining) not in (int,float) or not 0<=remaining<float("inf")
            or not _integer(fee) or type(topics) is not tuple
            or type(shares) is not tuple or len(topics)!=len(offers)
            or any(not _integer(i) or i>=len(shares) for i in topics)
            or any(type(v) not in (int,float) or not 0<=v<=1 for v in shares)
            or abs(fsum(shares)-1)>1e-8):
        raise ValueError('invalid demand or price')
    validate(offers,first,first,left)


def decide(offers,topics,shares,first,left,remaining,*,fee=1):
    """The host supplies expected uses per unit share, never a future count."""
    _task(offers,topics,shares,first,left,remaining,fee)
    available = [i for i,a in enumerate(first) if not PRICE[a]]
    prices = []
    for i in available:
        o = offers[i]
        n = shares[topics[i]]*remaining
        prices.append(Offer(o.case,o.free,tuple((a,n*g-fee*PRICE[a]) for a,g in o.gains)))
    selected = list(first)
    for i,a in zip(available,allocate(tuple(prices),left),strict=True):
        selected[i] = a
    plan = tuple(selected)
    validate(offers,first,plan,left)
    return plan


@dataclass(frozen=True,slots=True)
class Ticket:
    serial: int
    receipt: str
    items: tuple

    @classmethod
    def bind(cls,serial,receipt,offers,reported,actions,outputs):
        xs = features(offers,reported)
        if (not _integer(serial) or not _confirmed(receipt) or type(outputs) is not tuple
                or type(actions) is not tuple):
            raise ValueError('invalid binding')
        items = []
        for i,(o,x,a,y) in enumerate(zip(offers,xs,actions,outputs,strict=True)):
            if (type(a) is not str or a!=o.free and a not in dict(o.gains)
                    or y is not None and (type(y) is not str or not y)
                    or a=='hold' and y is not None or a=='keep' and y is None):
                raise ValueError('unavailable action or outcome')
            if a!='hold' and o.gains:
                items.append((i,o.case.key,a,y,x))
        return cls(serial,receipt,tuple(items))

    @property
    def key(self):
        return pin(encode([self.serial,self.receipt,self.items]))


@dataclass(frozen=True,slots=True)
class Audit:
    binding: str
    slot: int
    key: tuple
    action: str
    output: str | None
    correct: bool | None


class School:
    """Each paid route can be settled only once. Missing reports carry no label."""
    def __init__(self):
        self.closed = False
        self.serial = 0
        self.pending = {}
        self.samples = {a:[] for a in ACTIONS}

    def open(self,receipt,offers,reported,actions,outputs):
        if self.closed:
            raise ValueError('closed instruction')
        item = Ticket.bind(self.serial,receipt,offers,reported,actions,outputs)
        self.pending[item.key] = item
        self.serial += 1
        return item

    def settle(self,binding,reports):
        if not _confirmed(binding) or binding not in self.pending or type(reports) is not tuple:
            raise ValueError('unknown or settled purchase')
        item = self.pending[binding]
        if item.key!=binding or item.serial+1>=self.serial:
            raise ValueError('modified ticket or premature return')
        due = {i:(key,a,y,x) for i,key,a,y,x in item.items}
        selected = []
        for entry in reports:
            if (type(entry) is not Audit or entry.binding!=binding or
                    not _integer(entry.slot) or entry.slot not in due):
                raise ValueError('foreign or repeated return')
            key,a,y,x = due.pop(entry.slot)
            if ((entry.key,entry.action,entry.output)!=(key,a,y)
                    or (entry.correct is not None if y is None else type(entry.correct) is not bool)):
                raise ValueError('wrong observation')
            selected.append((entry.slot,a,x,0 if y is None else 1 if entry.correct else -4))
        for _,a,x,r in sorted(selected):
            self.samples[a].append((x,r))
        del self.pending[binding]

    def close(self):
        # End of instruction. One explicit advance lets the last ticket mature.
        if self.closed:
            raise ValueError('already closed')
        self.closed = True
        self.serial += 1

    def fit(self):
        if not self.closed or self.pending or not all(self.samples.values()):
            raise ValueError('missing settlement or unexplored action')
        result = [[],[]]
        stats = {}
        for a,batch in self.samples.items():
            features_,labels = zip(*batch)
            x = np.asarray(features_,dtype=np.int64)
            y = np.column_stack((labels,labels[1:]+labels[:1]))
            gram,rhs = x.T@x,x.T@y
            stats[a] = dict(n=len(batch),gram=gram.tolist(),rhs=rhs.tolist(),
                            labels=[labels.count(k) for k in (-4,0,1)])
            solution = np.linalg.solve(gram + (4*SCALE**2)*np.eye(WIDTH),SCALE*rhs)
            for dst,col in zip(result,solution.T,strict=True):
                dst.append(tuple(round(float(v),9) for v in col))
        return tuple(Head(tuple(rows)) for rows in result),stats


def _curve(task,limit):
    """Exact-spend frontier. No exception masking for infeasible prices."""
    offers,topics,shares,first,left,remaining = task
    _task(*task,0)
    possible = {0}
    for o,initial in zip(offers,first,strict=True):
        if not PRICE[initial]:
            possible = possible | {n+PRICE[a] for a,_ in o.gains for n in possible
                                   if n+PRICE[a]<=limit}
    for cost in sorted(possible):
        actions = finish(offers,topics,shares,first,cost)
        validate(offers,first,actions,cost,exact=True)
        benefit = remaining*fsum(dict(o.gains)[a]*shares[t]
                                 for o,t,b,a in zip(offers,topics,first,actions,strict=True)
                                 if b!=a)
        if not isfinite(benefit):
            raise ValueError('nonfinite expected benefit')
        yield cost,benefit,abs(cost-left),actions


def pool(tasks):
    """Redistribute available payments over independently bound workspaces.

    Equal expected return favours the least changed distribution. No labels,
    source calls or future demand can enter the joint optimization.
    """
    if (type(tasks) is not tuple or not tasks or any(type(t) is not tuple
            or len(t)!=6 or not _integer(t[4]) for t in tasks)):
        raise ValueError('invalid tasks')
    limit = sum(t[4] for t in tasks)
    states = {0:(0.,0,())}
    for task in tasks:
        after = {}
        for price,benefit,moved,actions in _curve(task,limit):
            for used,(value,offset,plans) in states.items():
                target = used+price
                if target>limit:
                    continue
                candidate = value+benefit,offset-moved,plans+(actions,)
                if not isfinite(candidate[0]):
                    raise ValueError('nonfinite pooled benefit')
                if target not in after or candidate[:2]>after[target][:2]:
                    after[target] = candidate
        states = after
    if limit not in states:
        raise ValueError('unreachable total price')
    return states[limit][2]
