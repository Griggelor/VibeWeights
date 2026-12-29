"""Estimate the value of keeping review funds available until the next signal."""
from dataclasses import dataclass
from math import fsum

from .assess11fa import PRICE, encode, pin
from .demand11fr import Demand, finish, initial
from .tensor11cn import parse_json


def _rank(history):
    return sorted(range(len(history)),key=lambda i:(-history[i],i))


def _frequency(row):
    return tuple(n/sum(row) for n in row)


def _distance(prior, now):
    return sum(abs(x-y) for x,y in zip(prior,now,strict=True))/2


@dataclass(frozen=True,slots=True)
class Forecast:
    """Marginal counts and remaining demand by observed displacement, in rank order."""
    total: tuple
    tails: tuple

    def __post_init__(self):
        if (type(self.total) is not tuple or not self.total or type(self.tails) is not tuple
                or not self.tails or any(type(row) is not tuple or len(row)!=len(self.total)
                                        for row in self.tails)
                or any(type(n) is not int or n<0 for row in (self.total,*self.tails) for n in row)
                or not sum(self.total)
                or any(sum(col)>n for col,n in zip(zip(*self.tails),self.total,strict=True))):
            raise ValueError('invalid demand history')

    @classmethod
    def learn(cls, completed, deadline, bins):
        if (type(deadline) is not int or deadline<1 or type(bins) is not int or bins<1):
            raise ValueError('invalid timing')
        total = None
        for history, periods in completed:
            monitor = Demand(history)
            rank = _rank(history)
            if total is None:
                total = [0]*len(rank)
                tails = [[0]*len(rank) for _ in range(bins)]
            if len(rank)!=len(total):
                raise ValueError('different routing space')
            bucket = None
            before = monitor.estimate()
            for t, row in enumerate(periods):
                alarm = monitor.observe(t,row)
                for i,j in enumerate(rank):
                    total[i] += row[j]
                    if bucket is not None:
                        tails[bucket][i] += row[j]
                if bucket is None and (alarm or monitor.clock==deadline):
                    bucket = cls.bucket(before,monitor.estimate(),bins)
            if monitor.clock<=deadline:
                raise ValueError('incomplete training episode')
        if total is None:
            raise ValueError('no training')
        return cls(tuple(total),tuple(map(tuple,tails)))

    @staticmethod
    def bucket(before,now,bins):
        return min(bins-1,int(bins*_distance(before,now)))

    def pack(self):
        return encode(dict(schema='vw-fx-1',total=self.total,tails=self.tails))

    @classmethod
    def unpack(cls,raw,expected):
        if type(raw) is not bytes or pin(raw)!=expected:
            raise ValueError('wrong learned forecast')
        try:
            obj = parse_json(raw)
            result = cls(tuple(obj['total']),tuple(map(tuple,obj['tails'])))
        except (KeyError,TypeError) as err:
            raise ValueError('invalid forecast') from err
        if result.pack()!=raw:
            raise ValueError('noncanonical forecast')
        return result

    def bind(self,history):
        before = Demand(history).estimate()
        rank = _rank(history)
        def aligned(row):
            by_topic = dict(zip(rank,row,strict=True))
            return tuple(by_topic[i] for i in range(len(rank)))
        return Projection(before,aligned(self.total),tuple(map(aligned,self.tails)))


@dataclass(frozen=True,slots=True)
class Projection:
    before: tuple
    total: tuple
    tails: tuple

    def later(self,observed):
        if (type(observed) is not tuple or len(observed)!=len(self.total)
                or any(type(x) not in (int,float) or not 0<=x<=1 for x in observed)
                or abs(fsum(observed)-1)>1e-8):
            raise ValueError('invalid demand estimate')
        tail = self.tails[Forecast.bucket(self.before,observed,len(self.tails))]
        return _frequency(tail) if sum(tail) else observed

    def plans(self,offers,topics,budget):
        """One optimal early bundle per spend. Never inspect a future test period.

        Total and tail counts are summed over the same completed episodes.
        Weighting all tail scenarios by those counts charges every missed use
        before the alarm. Free choices stay fixed throughout the episode.
        """
        shares = _frequency(self.total)
        def gain(actions,counts,skip=()):
            return fsum(dict(offers[i].gains)[a]*counts[topics[i]]
                        for i,a in enumerate(actions) if PRICE[a] and (not skip or not PRICE[skip[i]]))
        best = None
        for spend in range(budget,-1,-1):
            try:
                first,_ = initial(offers,topics,shares,spend,reserve=False)
                value = gain(first,self.total)
                for tail in self.tails:
                    if sum(tail):
                        final = finish(offers,topics,_frequency(tail),first,budget-spend)
                        value += gain(final,tail,first)
            except ValueError as exc:
                if spend==budget or str(exc)!='unreachable price':
                    raise
                continue
            if best is None or value>best[0]:
                best = value,first,budget-spend
        return dict(learned=(best[1],best[2]), immediate=initial(offers,topics,shares,budget,reserve=False),
                    half=initial(offers,topics,shares,budget))
