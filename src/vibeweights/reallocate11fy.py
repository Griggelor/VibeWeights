"""Price new review work from observed traffic. No right/wrong labels or teacher API."""
from dataclasses import dataclass
from math import fsum, isfinite
import numpy as np

from .assess11fa import PRICE, encode, pin
from .demand11fr import Demand
from .tensor11cn import parse_json


def frequency(row):
    total = sum(row)
    if total <= 0:
        raise ValueError('empty demand')
    return tuple(n/total for n in row)


class Window:
    def __init__(self, history):
        self.monitor = Demand(history)
        self.before = self.monitor.estimate()
        self.latest = self.before
        self.smooth = self.before
        self.since = 0

    def observe(self, epoch, row):
        if type(row) is not tuple or not any(row):
            raise ValueError('missing applications')
        alarm = self.monitor.observe(epoch,row)
        self.latest = frequency(row)
        self.smooth = tuple((a+b)/2 for a,b in zip(self.smooth,self.latest,strict=True))
        self.since = self.since+1 if alarm else 0

    def features(self):
        post = self.monitor.estimate()
        displacement = sum(abs(a-b) for a,b in zip(post,self.before))/2
        age = self.since/(1+self.monitor.clock)
        time = self.monitor.clock/(4+self.monitor.clock)
        for past,now,last,short,count in zip(self.before,post,self.latest,self.smooth,
                                             self.monitor.estimate(count=True),strict=True):
            yield (1.,past,now,last,short,count,past*past,now*now,short*short,
                   displacement*past,displacement*short,age*past,age*now,time*past,time*short)


@dataclass(frozen=True,slots=True)
class Predictor:
    weights: tuple

    def __post_init__(self):
        if (type(self.weights) is not tuple or len(self.weights)!=15
                or any(type(v) is not float or not isfinite(16*v) for v in self.weights)):
            raise ValueError('invalid demand weights')

    @classmethod
    def learn(cls, episodes):
        # Stream sufficient statistics. Rotate each target across topics for
        # the negative control. Inputs and total demand stay exactly the same.
        gram = np.eye(15)
        rhs = np.zeros((15,2))
        used = 0
        for history, periods in episodes:
            if len(periods)<2:
                raise ValueError('insufficient periods')
            window = Window(history)
            remaining = [sum(col) for col in zip(*periods,strict=True)]
            for t,row in enumerate(periods):
                window.observe(t,row)
                if t+1==len(periods):
                    break
                remaining = [n-m for n,m in zip(remaining,row,strict=True)]
                target = frequency(remaining)
                x = np.asarray(list(window.features()))
                gram += x.T @ x
                rhs += x.T @ np.column_stack((target,target[1:]+target[:1]))
                used += len(target)
        if not used:
            raise ValueError('no observations')
        return tuple(cls(tuple(round(float(v),9) for v in w))
                     for w in np.linalg.solve(gram,rhs).T)

    def estimate(self, window):
        values = tuple(max(0.,fsum(a*b for a,b in zip(x,self.weights,strict=True)))
                       for x in window.features())
        if not any(values):
            raise ValueError('no positive forecast')
        return frequency(values)

    def pack(self):
        return encode(dict(schema='vw-fy-1',weights=self.weights))

    @classmethod
    def unpack(cls,raw,expected):
        if type(raw) is not bytes or pin(raw)!=expected:
            raise ValueError('wrong learned head')
        try:
            head = cls(tuple(parse_json(raw)['weights']))
        except (KeyError,TypeError) as err:
            raise ValueError('invalid head') from err
        if head.pack()!=raw:
            raise ValueError('noncanonical head')
        return head


def tranche(offers,topics,shares,plan):
    """Split a real proposal without changing its free decisions or splitting a payment."""
    if len(offers)!=len({o.case.key for o in offers}):
        raise ValueError('duplicate offer')
    ranked = []
    first = []
    for i,(offer,t,a) in enumerate(zip(offers,topics,plan,strict=True)):
        if a==offer.free:
            first.append(a)
            continue
        if a not in dict(offer.gains):
            raise ValueError('plan uses a different option')
        ranked.append((-dict(offer.gains)[a]*shares[t]/PRICE[a],offer.case.key,i))
        first.append(offer.free)
    budget = left = sum(PRICE[a] for a in plan)
    for _,_,i in sorted(ranked):
        if left <= budget//2:
            break
        first[i] = plan[i]
        left -= PRICE[plan[i]]
    return tuple(first),left
