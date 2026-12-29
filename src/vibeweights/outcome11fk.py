"""Estimate returns from delayed audits of just the plan that was run.

The host owns the timetable, random draw, true association of outcomes with
tickets and latest checkpoint digest. The exported head holds no audit data.
"""
from dataclasses import astuple, dataclass
from math import isfinite
import re

import numpy as np

from .assess11fa import ACTIONS, PRICE, encode, pin
from .strategy11ff2 import describe
from .tensor11cn import parse_json


SCALE = 1024
WIDTH = 16
SCHEMA = 'vw-fk-1'


def _digest(s):
    return type(s) is str and re.fullmatch('[a-f0-9]{64}',s) is not None


def _integer(i):
    return type(i) is int and i>=0


def _read(raw, expected):
    if type(raw) is not bytes or pin(raw)!=expected:
        raise ValueError('wrong host anchor')
    return parse_json(raw)


def _features(case,option):
    demand = case.uses if option is None else option.demand
    d = demand/(1+demand)
    own = float(option is not None)
    # Sufficient statistics can be added in any order, including after reload.
    return tuple(round(SCALE*x) for x in (*case.features(),own,own*case.previous,
                                           d*case.previous,own*d))


def contrasts(cases,options,split,matched):
    if type(cases) is not tuple:
        raise ValueError('invalid cases')
    describe(cases,options,matched,split)
    if sum(map(PRICE.get,matched))!=sum(map(PRICE.get,split)):
        raise ValueError('unmatched budget')
    pool = cases + tuple(o.case for o in options)
    return tuple((i,a,b,_features(c,None if i<len(cases) else options[i-len(cases)]))
                 for i,(a,b,c) in enumerate(zip(split,matched,pool,strict=True)) if a!=b)


@dataclass(frozen=True,slots=True)
class Head:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or len(self.weights)!=len(ACTIONS)
                or any(type(row) is not tuple or len(row)!=WIDTH
                       or any(type(v) is not float or not isfinite(v) for v in row)
                       or not isfinite(sum(abs(v)*4 for v in row)) for row in self.weights)):
            raise ValueError('invalid action estimates')

    def _value(self,action,x):
        if action=='hold':
            return 0.
        w = self.weights[ACTIONS.index(action)]
        return sum(a*(b/SCALE) for a,b in zip(w,x,strict=True))

    def _pick(self,rows):
        extra = sum(self._value(b,x)-self._value(a,x) for _,a,b,x in rows)
        if not isfinite(extra):
            raise ValueError('invalid difference')
        return 'matched' if extra>0 else 'split'

    def choose(self,cases,options,split,matched):
        return self._pick(contrasts(cases,options,split,matched))

    def pack(self):
        return encode(dict(schema=SCHEMA,weights=self.weights))

    @classmethod
    def unpack(cls,raw,expected):
        obj = _read(raw,expected)
        try:
            head = cls(tuple(map(tuple,obj['weights'])))
        except (KeyError,TypeError) as err:
            raise ValueError('invalid head format') from err
        if head.pack()!=raw:
            raise ValueError('noncanonical head')
        return head


@dataclass(frozen=True,slots=True)
class Ticket:
    serial: int
    start: int
    binding: str
    choice: str
    eighths: int
    items: tuple

    def __post_init__(self):
        if (not _integer(self.serial) or not _integer(self.start) or not _digest(self.binding)
                or self.choice not in ('split','matched') or type(self.eighths) is not int
                or self.eighths not in (1,7) or type(self.items) is not tuple):
            raise ValueError('invalid decision')
        previous = -1
        for slot,action,x in self.items:
            if (not _integer(slot) or slot<=previous or action not in PRICE
                    or type(x) is not tuple or len(x)!=WIDTH or x[0]!=SCALE
                    or any(type(v) is not int or abs(v)>4*SCALE for v in x)):
                raise ValueError('invalid item')
            previous = slot

    @property
    def key(self):
        return pin(encode(astuple(self)))


@dataclass(frozen=True, slots=True)
class Audit:
    slot: int
    action: str
    uses: int
    correct: bool | None
    ticket: str

    def __post_init__(self):
        if (not _digest(self.ticket) or not _integer(self.slot) or not _integer(self.uses) or self.uses>=2**31
                or type(self.action) is not str or self.action not in PRICE
                or self.correct is not None and (type(self.correct) is not bool
                    or not self.uses or self.action=='hold')
                or self.action=='keep' and self.uses and self.correct is None):
            raise ValueError('invalid audit')

    @property
    def utility(self):
        return 0 if self.correct is None else self.uses*(1 if self.correct else -4)


class Learner:
    """One trusted host serializes issue, settlement and checkpointing.

    An audit only carries positions in the chosen plan. A zero-use item is a
    measured zero. An uninspected item supplies no training example at all.
    """
    def __init__(self):
        self.serial = 0
        self.clock = 0
        self.pending = {}
        # For each action, columns are X' W X followed by X' W y.
        self.stats = [[[0]*(WIDTH+1) for _ in range(WIDTH)] for _ in ACTIONS]
        self._head = None

    def head(self):
        if self._head is None:
            rows = []
            for block in self.stats:
                matrix = np.asarray(block,dtype=float)/(SCALE*SCALE)
                w = np.linalg.solve(matrix[:,:WIDTH]+16*np.eye(WIDTH),matrix[:,-1])
                rows.append(tuple(round(float(v),9) for v in w))
            self._head = Head(tuple(rows))
        return self._head

    def issue(self,serial,parent,cases,options,split,matched,draw):
        if (not _integer(serial) or serial!=self.serial or not _digest(parent)
                or not _integer(draw) or draw>=8):
            raise ValueError('stale choice or invalid random draw')
        rows = contrasts(cases,options,split,matched)
        greedy = self.head()._pick(rows)
        choice = ('split','matched')[draw] if draw<2 else greedy
        items = tuple((i,a if choice=='split' else b,x) for i,a,b,x in rows)
        context = pin(encode([parent,[astuple(c) for c in cases],[astuple(o) for o in options],
                              split,matched,draw,pin(self.head().pack())]))
        ticket = Ticket(serial,self.clock,context,choice,7 if choice==greedy else 1,items)
        self.pending[ticket.key] = ticket
        self.serial += 1
        return ticket

    def advance(self,previous):
        if not _integer(previous) or previous!=self.clock:
            raise ValueError('stale clock')
        self.clock += 1

    def settle(self,key,reports):
        """Close once. None is an explicitly lost package. Validate before adding."""
        if not _digest(key) or key not in self.pending:
            raise ValueError('unknown or already settled ticket')
        entry = self.pending[key]
        if self.clock<=entry.start:
            raise ValueError('premature audit')
        items = {slot:(a,x) for slot,a,x in entry.items}
        if reports is not None:
            if (type(reports) is not tuple or any(type(r) is not Audit or r.ticket!=key or r.slot not in items
                    or items[r.slot][0]!=r.action for r in reports)
                    or len({r.slot for r in reports})!=len(reports)):
                raise ValueError('unexpected, unselected or duplicate action')
            # Inverse selection probability up to the common factor 7/8.
            # Package loss and independent slot sampling are uniform here.
            weight = 7//entry.eighths
            for r in reports:
                if r.action=='hold':
                    continue
                x = items[r.slot][1]
                target = x+(r.utility*SCALE,)
                block = self.stats[ACTIONS.index(r.action)]
                for v,row in zip(x,block,strict=True):
                    for j,t in enumerate(target):
                        row[j] += weight*v*t
                self._head = None
        del self.pending[key]

    def pack(self):
        return encode(dict(schema=SCHEMA,serial=self.serial,clock=self.clock,stats=self.stats,
                           pending=[astuple(v) for v in self.pending.values()]))

    @classmethod
    def unpack(cls,raw,expected):
        obj = _read(raw,expected)
        result = cls()
        try:
            result.clock,result.serial,result.stats = obj['clock'],obj['serial'],obj['stats']
            if (not _integer(result.clock) or not _integer(result.serial)
                    or type(result.stats) is not list or len(result.stats)!=len(ACTIONS)):
                raise ValueError('invalid state')
            for matrix in result.stats:
                if (type(matrix) is not list or len(matrix)!=WIDTH or any(
                        type(row) is not list or len(row)!=WIDTH+1
                        or any(type(v) is not int for v in row) for row in matrix)
                        or any(row[i]<0 or any(v!=matrix[j][i] for j,v in enumerate(row[:-1]))
                               for i,row in enumerate(matrix))):
                    raise ValueError('invalid statistics')
            last = -1
            for row in obj['pending']:
                items = tuple((i,a,tuple(x)) for i,a,x in row[-1])
                entry = Ticket(*row[:-1],items)
                if not last<entry.serial<result.serial or entry.start>result.clock:
                    raise ValueError('invalid pending decision')
                last = entry.serial
                result.pending[entry.key] = entry
            result.head()
        except (KeyError,TypeError,IndexError,OverflowError,np.linalg.LinAlgError) as err:
            raise ValueError('invalid checkpoint') from err
        if result.pack()!=raw:
            raise ValueError('noncanonical checkpoint')
        return result
