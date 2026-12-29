"""Price an optional change against keeping an existing answer.

Offers are frozen before their outcomes. Only a randomized, executed order
and its later observed return contribute residuals to the value fit.
"""
from dataclasses import dataclass, replace
from math import isfinite

import numpy as np

from .assess11fa import PRICE
from .choice11gc import validate
from .horizon11gg import Job, schedule

GRID = 100
UNIT = 1_000_000
WIDTH = 12
PENALTY = 32


def _integer(x):
    return type(x) is int and x>=0


def _row(x,n):
    return type(x) is tuple and len(x)==n and all(type(v) is int for v in x)


def allocate(groups,budget):
    """One optional purchase per item. Integer payoffs already include fees.

    Return indices (-1 means abstain). Exact ties prefer the cheaper order.
    """
    if (not _integer(budget) or type(groups) is not tuple
            or any(type(g) is not tuple or any(not _row(q,2) or q[0]<1 for q in g) for g in groups)):
        raise ValueError('invalid offers or budget')
    states = {0:(0,())}
    for i,group in enumerate(groups):
        after = states.copy()
        for used,(score,choices) in states.items():
            for j,(price,gain) in enumerate(group):
                total = used+price
                if gain>0 and total<=budget and (total not in after or score+gain>after[total][0]):
                    after[total] = score+gain,choices+((i,j),)
        states = after
    best = max(states,key=lambda k:(states[k][0],-k))
    result = [-1]*len(groups)
    for i,j in states[best][1]:
        result[i] = j
    return tuple(result)


def _quant(v,scale=UNIT):
    if not isfinite(v):
        raise ValueError('nonfinite value')
    return round(scale*v)


@dataclass(frozen=True,slots=True)
class Quote:
    action: str
    x: tuple
    baseline: int
    forecast: int


@dataclass(frozen=True,slots=True)
class Item:
    task: int
    index: int
    behavior: tuple
    keep: int
    offers: tuple

    def residuals(self,arm,reward):
        # arm is drawn uniformly after the proposals are fixed. The same
        # action may be offered on multiple routes. Pool its probabilities.
        if not _integer(arm) or arm>=len(self.behavior) or type(reward) is not int:
            raise ValueError('invalid feedback')
        observed = self.behavior[arm]
        p = self.behavior.count(observed)
        for q in self.offers:
            residual = 0
            if observed==q.action or not PRICE[observed]:
                error = reward*UNIT-self.keep-(q.baseline if PRICE[observed] else 0)
                residual = round(error*len(self.behavior)/p)*(1 if PRICE[observed] else -1)
            yield q.x,residual


def _candidates(before,after,first,reserve,cap):
    if (type(before) is not tuple or not before or type(after) is not tuple
            or len(before)!=len(after) or type(first) is not tuple or type(reserve) is not tuple
            or not _integer(cap)):
        raise ValueError('bad planning request')
    blend = []
    cost = 0
    for old,new,a,b in zip(before,after,first,reserve,strict=True):
        if type(old) is not Job or type(new) is not Job or replace(old,shares=new.shares)!=new:
            raise ValueError('only the demand distribution may change')
        cost += validate(old.offers,a,b,cap)
        shares = tuple((x+y)/2 for x,y in zip(old.shares,new.shares,strict=True))
        blend.append(replace(old,shares=shares))
    if cost!=cap:
        raise ValueError('wrong second payment')
    _,fresh = schedule(after,0,cap,fixed=first)
    _,middle = schedule(tuple(blend),0,cap,fixed=first)
    return (reserve,fresh,middle,first),tuple(blend)


@dataclass(frozen=True,slots=True)
class Menu:
    plans: tuple
    items: tuple
    cap: int

    @classmethod
    def propose(cls,before,after,first,reserve,cap):
        plans,middle = _candidates(before,after,first,reserve,cap)
        items = []
        for j,(old,new,avg) in enumerate(zip(before,after,middle,strict=True)):
            for i,offer in enumerate(old.offers):
                if PRICE[first[j][i]]:
                    continue
                behavior = tuple(arm[j][i] for arm in plans)
                choices = sorted({a for a in behavior if PRICE[a]})
                if not choices:
                    continue
                topic = old.topics[i]
                base = old.free_values[i]
                n,m = (job.later*job.shares[topic] for job in (old,new))
                quotes = []
                for a in choices:
                    delta = dict(offer.gains)[a]
                    g,h = (job.gain(i,delta,1) for job in (old,new))
                    risk = old.risk[1]
                    x = (1.,a=='teach',offer.free=='hold',behavior[0]==a,behavior[1]==a,
                         n,m,base,delta,risk,g,h)
                    quotes.append(Quote(a,tuple(_quant(v,GRID) for v in x),
                                        _quant(avg.gain(i,delta,1)),_quant(h)))
                items.append(Item(j,i,behavior,_quant(base*(n+m)/2),tuple(quotes)))
        return cls(plans,tuple(items),cap)

    def choose(self,weights,*,forecast=False):
        if not _row(weights,WIDTH) or type(forecast) is not bool:
            raise ValueError('invalid correction')
        groups = []
        for item in self.items:
            offers = []
            for q in item.offers:
                change = sum(a*b for a,b in zip(weights,q.x,strict=True))
                prior = q.forecast if forecast else q.baseline
                price = PRICE[q.action]
                offers.append((price,GRID*(prior-price*UNIT)+change))
            groups.append(tuple(offers))
        answers = list(map(list,self.plans[-1]))
        for item,index in zip(self.items,allocate(tuple(groups),self.cap),strict=True):
            if index!=-1:
                answers[item.task][item.index] = item.offers[index].action
        return tuple(map(tuple,answers))

    def settle(self,arm,actual,rewards):
        if (not _integer(arm) or arm>=len(self.plans) or type(actual) is not tuple
                or actual!=self.plans[arm] or not _row(rewards,len(self.items))):
            raise ValueError('unbound or incomplete observations')
        return tuple(row for item,y in zip(self.items,rewards,strict=True)
                     for row in item.residuals(arm,y))


def fit(samples):
    if (type(samples) is not tuple or not samples or any(type(r) is not tuple or len(r)!=2
            or not _row(r[0],WIDTH) or type(r[1]) is not int for r in samples)):
        raise ValueError('missing or malformed observations')
    x,y = zip(*samples,strict=True)
    matrix = np.asarray(x,dtype=np.float64)/GRID
    targets = np.asarray(y,dtype=np.float64)
    beta = np.linalg.solve(matrix.T@matrix+PENALTY*np.eye(WIDTH),matrix.T@targets)
    return tuple(round(float(c)) for c in beta)
