"""Plan two shared payments before committing any change to an isolated council."""
from dataclasses import dataclass
from math import fsum, isfinite

from .assess11fa import PRICE
from .choice11gc import validate
from .shared11ff import Offer


def _finite(x):
    return type(x) in (float, int) and isfinite(x)


@dataclass(frozen=True, slots=True)
class Job:
    offers: tuple
    topics: tuple
    shares: tuple
    free_values: tuple
    now: float
    later: float
    risk: tuple

    def __post_init__(self):
        if (type(self.offers) is not tuple or type(self.topics) is not tuple
                or type(self.shares) is not tuple or type(self.free_values) is not tuple
                or len(self.topics)!=len(self.offers) or len(self.free_values)!=len(self.offers)
                or any(type(t) is not int or not 0<=t<len(self.shares) for t in self.topics)
                or any(not _finite(p) or not 0<=p<=1 for p in self.shares)
                or abs(fsum(self.shares)-1)>1e-8
                or any(not _finite(v) for v in self.free_values)
                or not _finite(self.now) or not _finite(self.later) or not 0<=self.later<=self.now
                or type(self.risk) is not tuple or len(self.risk)!=2
                or any(not _finite(r) or not 0<=r<=1 for r in self.risk)):
            raise ValueError('invalid demand or outage probability')
        # Validate offer types and task-local key uniqueness before use.
        if any(type(o) is not Offer for o in self.offers):
            raise ValueError('invalid offer')
        validate(self.offers,self.free,self.free,0)
        if any(o.free=='hold' and v for o,v in zip(self.offers,self.free_values,strict=True)):
            raise ValueError('hold has no payoff')

    @property
    def free(self):
        return tuple(o.free for o in self.offers)

    def gain(self,index,delta,phase):
        # A failed paid query abstains, even if keeping the previous answer
        # would have been valuable (or costly). Fees are equal at exact spend.
        q = self.risk[phase]
        uses = self.shares[self.topics[index]]*(self.later if phase else self.now)
        value = uses*((1-q)*delta-q*self.free_values[index])
        if not isfinite(value):
            raise ValueError('nonfinite expected payoff')
        return value


def schedule(jobs,early,late,*,fixed=None,myopic=False):
    """Return a binding first order and a feasible complete order.

    Each additional payment is exact. Passing a locked order for replanning
    requires early=0. Only positions in each job identify the paid questions.
    """
    if (type(jobs) is not tuple or not jobs or any(type(j) is not Job for j in jobs)
            or any(type(n) is not int or n<0 for n in (early,late)) or type(myopic) is not bool
            or fixed is not None and (early or type(fixed) is not tuple or len(fixed)!=len(jobs))):
        raise ValueError('invalid plan inputs')
    locked = fixed if fixed is not None else tuple(job.free for job in jobs)
    states = {(0,0):(0.,())}
    for owner,(job,order) in enumerate(zip(jobs,locked,strict=True)):
        validate(job.offers,job.free,order,max(PRICE.values())*len(job.offers))
        for i in sorted(range(len(order)),key=lambda k:job.offers[k].case.key):
            if PRICE[order[i]]:
                continue
            choices = []
            for a,g in sorted(job.offers[i].gains):
                if early:
                    choices.append((PRICE[a],0,job.gain(i,g,0),a))
                if late:
                    choices.append((0,PRICE[a],0. if myopic else job.gain(i,g,1),a))
            if not choices:
                continue
            after = states.copy()
            for (p,q),(value,path) in states.items():
                for x,y,gain,a in choices:
                    if p+x>early or q+y>late:
                        continue
                    target = p+x,q+y
                    total = value+gain
                    if not isfinite(total):
                        raise ValueError('nonfinite cumulative payoff')
                    if target not in after or total>after[target][0]:
                        after[target] = total,path+((owner,i,a,bool(x)),)
            states = after
    if (early,late) not in states:
        raise ValueError('unreachable payments')
    first = list(map(list,locked))
    final = list(map(list,locked))
    for k,i,a,immediate in states[early,late][1]:
        if immediate:
            first[k][i] = a
        final[k][i] = a
    return tuple(map(tuple,first)),tuple(map(tuple,final))
