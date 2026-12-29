"""One group of private GS proposals, one replaceable allocation before payment."""
from dataclasses import dataclass
from fractions import Fraction
from threading import Lock

from .value11gq import allocate


@dataclass(frozen=True,slots=True)
class Rates:
    owner: str
    bids: tuple

    def __post_init__(self):
        if (type(self.owner) is not str or not self.owner.strip() or type(self.bids) is not tuple
                or any(type(q) is not tuple or len(q)!=2 or type(q[0]) is not int or q[0]<1
                       or type(q[1]) is not int for q in self.bids)):
            raise ValueError('invalid public quote')


def _check(rates,cap):
    if (type(cap) is not int or cap<0 or type(rates) is not tuple or not rates
            or any(type(r) is not Rates for r in rates) or len({r.owner for r in rates})!=len(rates)):
        raise ValueError('invalid cap or duplicate owner')


def order(rates,cap,*,rule='joint'):
    _check(rates,cap)
    if rule=='joint':
        return allocate(tuple(r.bids for r in rates),cap)
    if rule=='equal':
        share,extra = divmod(cap,len(rates))
        return tuple(allocate((r.bids,),share+int(i<extra))[0] for i,r in enumerate(rates))
    if rule!='ratio':
        raise ValueError('unknown allocation rule')
    priorities = [(Fraction(-value,price),price,i,j) for i,r in enumerate(rates)
                  for j,(price,value) in enumerate(r.bids) if value>0]
    slots = [-1]*len(rates)
    for _,price,i,j in sorted(priorities):
        if slots[i]==-1 and price<=cap:
            slots[i] = j
            cap -= price
    return tuple(slots)


@dataclass(frozen=True,slots=True,eq=False)
class Grant:
    edition: int
    owner: str
    slot: int
    price: int


class Budget:
    """A trusted in-process host reserves the entire batch before charging.

    Grants are single-use capabilities, valid only in this live session.
    A failed external call cannot silently free an already paid opportunity.
    """
    def __init__(self,rates,cap,slots):
        _check(rates,cap)
        self._owners = tuple(r.owner for r in rates)
        self._cap = cap
        self._lock = Lock()
        self._batch = ()
        self._paid = {}
        self.revise((),rates,slots)

    @property
    def grants(self):
        return self._batch

    @property
    def spent(self):
        with self._lock:
            return sum(self._paid.values())

    def revise(self,expected,rates,slots):
        _check(rates,self._cap)
        with self._lock:
            if (self._paid or type(expected) is not tuple or expected!=self._batch
                    or self._owners!=tuple(r.owner for r in rates)
                    or type(slots) is not tuple or len(slots)!=len(rates)
                    or any(type(k) is not int or not -1<=k<len(r.bids)
                           for k,r in zip(slots,rates,strict=True))):
                raise ValueError('stale or invalid allocation')
            edition = 1+expected[0].edition if expected else 0
            next_batch = tuple(Grant(edition,r.owner,k,0 if k==-1 else r.bids[k][0])
                               for k,r in zip(slots,rates,strict=True))
            if sum(t.price for t in next_batch)>self._cap:
                raise ValueError('insufficient budget')
            self._rates = {r.owner:r for r in rates}
            self._batch = next_batch
            return next_batch

    def redeem(self,owner,ticket,*,accepted=None):
        with self._lock:
            if (type(ticket) is not Grant or type(owner) is not str or owner!=ticket.owner
                    or ticket not in self._batch or owner in self._paid):
                raise ValueError('unissued, stale, foreign or already charged grant')
            if accepted is not None and (type(accepted) is not tuple
                    or not any(self._rates[owner] is r for r in accepted)):
                raise ValueError('unrecognized public catalog')
            self._paid[owner] = ticket.price
            return ticket.slot

    def close(self):
        with self._lock:
            if self._paid!={t.owner:t.price for t in self._batch}:
                raise ValueError('incomplete settlement')
            return sum(self._paid.values())
