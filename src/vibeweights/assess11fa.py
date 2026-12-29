"""Estimate the value of investigating disputed knowledge on a working copy.

The host owns the active snapshot, observations, source graph and spending
ledger. Only the chosen paid response enters a decision. A negative verdict
never supplies a replacement term.
"""
from dataclasses import astuple, dataclass, replace
from hashlib import sha256
import json
from math import isfinite

import numpy as np

from .corroborate11dn import _name
from .experts11el import Council
from .tensor11cn import parse_json

ACTIONS = ('keep','check','teach')
PRICE = {'keep':0,'hold':0,'check':1,'teach':2}


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def pin(data):
    return sha256(data).hexdigest()


@dataclass(frozen=True, slots=True)
class Case:
    world: str
    cue: str
    owner: str
    other: str
    age: int
    uses: int
    status: str
    previous: int
    same_origin: bool
    original_value: float
    other_value: float

    def __post_init__(self):
        for x in (self.world,self.cue,self.owner,self.other):
            _name(x)
        if (self.owner==self.other or type(self.age) is not int or self.age<0
                or type(self.uses) is not int or not 1<=self.uses<2**31
                or type(self.status) is not str or self.status not in ('pending','confirmed','missing','withdrawn')
                or type(self.previous) is not int or self.previous not in (-1,0,1)
                or type(self.same_origin) is not bool
                or any(type(x) not in (int,float) or not -4<=x<=1
                       for x in (self.original_value,self.other_value))):
            raise ValueError('invalid dispute')

    @property
    def key(self):
        return self.world,self.cue

    def features(self):
        # Age is a continuous signal, never an expiry rule. Names and trial
        # numbers are not features. The response surface can transfer between
        # different worlds, roles and source identifiers.
        age = self.age/(1+self.age)
        old = self.previous
        return (1.,age,self.uses/(1+self.uses),float(self.same_origin),
                self.original_value,self.other_value,float(old==1),float(old==-1),
                float(self.status=='confirmed'),float(self.status=='missing'),
                age*old,float(self.same_origin)*old)


@dataclass(frozen=True, slots=True)
class Head:
    weights: tuple
    samples: tuple

    def __post_init__(self):
        if (type(self.samples) is not tuple or len(self.samples)!=len(ACTIONS)
                or any(type(n) is not int or n<1 for n in self.samples)
                or type(self.weights) is not tuple or len(self.weights)!=len(ACTIONS)
                or any(type(row) is not tuple or len(row)!=12 or
                       any(type(x) is not float or not isfinite(x) for x in row)
                       or not isfinite(sum(abs(x)*4 for x in row))
                       for row in self.weights)):
            raise ValueError('invalid assessment head')

    @classmethod
    def fit(cls, observed):
        """One realised return per explored case, no counterfactual labels."""
        groups = {a:[] for a in ACTIONS}
        for case,action,value in observed:
            if (type(case) is not Case or case.status=='withdrawn'
                    or type(action) is not str or action not in groups or type(value) is not int or value not in (1,0,-4)):
                raise ValueError('invalid calibration')
            groups[action].append((case.features(),value))
        weights = []
        for batch in groups.values():
            if not batch:
                raise ValueError('unobserved action')
            x,y = zip(*batch)
            x = np.asarray(x,dtype=np.float64)
            # Shrink sparse observations toward abstention. Quantise the
            # fitted weights for deterministic decisions on restarted hosts.
            w = np.linalg.solve(x.T@x + np.eye(x.shape[1]), x.T@np.asarray(y))
            weights.append(tuple(round(float(n),9) for n in w))
        return cls(tuple(weights),tuple(map(len,groups.values())))

    def estimate(self, case):
        x = case.features()
        return {a:max(-4.,min(1.,sum(v*z for v,z in zip(w,x,strict=True))))
                for a,w in zip(ACTIONS,self.weights,strict=True)} | {'hold':0.}

    def pack(self):
        return encode(dict(schema='vw-fa-1',weights=self.weights,samples=self.samples))

    @classmethod
    def unpack(cls, raw, expected):
        if type(raw) is not bytes or pin(raw)!=expected:
            raise ValueError('unverified head')
        doc = parse_json(raw)
        if (doc.get('schema')!='vw-fa-1' or type(doc.get('weights')) is not list
                or type(doc.get('samples')) is not list
                or any(type(r) is not list for r in doc['weights'])):
            raise ValueError('invalid head format')
        result = cls(tuple(map(tuple,doc['weights'])),tuple(doc['samples']))
        if result.pack()!=raw:
            raise ValueError('noncanonical head')
        return result


def _check(cases, budget):
    if (type(cases) is not tuple or any(type(c) is not Case for c in cases)
            or len({c.key for c in cases})!=len(cases)
            or type(budget) is not int or budget<0):
        raise ValueError('invalid cases or budget')


def plan(head, cases, budget):
    """Multiple-choice knapsack, one possible intervention per dispute."""
    _check(cases,budget)
    states = {0:(0.,())}
    for c in sorted(cases,key=lambda item:item.key):
        scores = head.estimate(c)
        choices = ('keep',) if c.status=='withdrawn' else ('hold','keep','check','teach')
        updated = {}
        for spent,(score,route) in states.items():
            for a in choices:
                cost = spent+PRICE[a]
                if cost>budget:
                    continue
                value = score + c.uses*scores[a]
                candidate = value,route+((c.key,a),)
                if cost not in updated or value>updated[cost][0]:
                    updated[cost] = candidate
        states = updated
    best = min(states,key=lambda k:(-states[k][0],k))
    by_key = dict(states[best][1])
    return tuple(by_key[c.key] for c in cases)


def validate(parent, expected, cases, actions, budget):
    _check(cases,budget)
    if (type(parent) is not Council or pin(parent.pack())!=expected or type(actions) is not tuple
            or len(actions)!=len(cases) or any(type(a) is not str or a not in PRICE for a in actions)
            or sum(PRICE[a] for a in actions)>budget):
        raise ValueError('stale or unaffordable intervention')
    school = parent.school
    source_rows = {}
    for w,s,q,_,term in school.history:
        source_rows.setdefault((w,q),[]).append((s,term))
    for c,a in zip(cases,actions,strict=True):
        rows = source_rows.get(c.key,())
        if (len(rows)!=1 or rows[0][0]!=c.owner or rows[0][1] is None
                or c.owner=='local' or c.other not in school.sources or c.other=='local'
                or c.world not in dict(parent.wiring)
                or c.status=='withdrawn' and a!='keep'):
            raise ValueError('unattributable or withdrawn dispute')


def apply(parent, expected, cases, actions, budget, request):
    """Build a derivative council only. External calls cannot be rolled back."""
    validate(parent,expected,cases,actions,budget)
    exclude, extra, receipts = set(), [], []
    for c,a in zip(cases,actions,strict=True):
        response = request(c,a) if PRICE[a] else None
        if a=='check' and response is not None and type(response) is not bool:
            raise ValueError('expected verdict')
        if a=='check' and c.same_origin and response is True:
            raise ValueError('dependent echo cannot validate')
        if a=='teach' and response is not None:
            if type(response) is not str or response not in parent.school.terms:
                raise ValueError('expected taught term')
            extra.append((c.world,c.other,c.cue,1,response))
        if a!='keep' and not (a=='check' and response is True):
            exclude.add(c.key)
        receipts.append(response)
    history = tuple(row for row in parent.school.history if (row[0],row[2]) not in exclude)
    projected = replace(parent,school=replace(parent.school,history=history+tuple(extra)))
    return projected,tuple(receipts)


def receipt(original, cases, actions, replies, budget, outcome):
    return pin(encode([original,[astuple(c) for c in cases],actions,replies,budget,outcome]))


def retract(parent, cases, actions, replies, budget, outcome, expected, keys):
    """Withdraw individual complaints from a host-pinned receipt, without new calls.

    Reconstruct the derivative from the original council and retained paid
    replies. Outstanding charges are never refunded. Further amendments use
    the cumulative withdrawal set against the same authoritative receipt.
    """
    base = pin(parent.pack())
    if (type(replies) is not tuple or len(replies)!=len(cases)
            or type(keys) is not frozenset or not keys<={c.key for c in cases}
            or receipt(base,cases,actions,replies,budget,outcome)!=expected):
        raise ValueError('wrong correction basis')
    validate(parent,base,cases,actions,budget)
    table = {c.key:r for c,r in zip(cases,replies,strict=True)}
    def lookup(c,a):
        return table[c.key]
    current,paid = apply(parent,base,cases,actions,budget,lookup)
    if paid!=replies or pin(current.pack())!=outcome:
        raise ValueError('inconsistent earlier decision')
    revised = tuple('keep' if c.key in keys else a for c,a in zip(cases,actions,strict=True))
    return apply(parent,base,cases,revised,budget,lookup)[0]
