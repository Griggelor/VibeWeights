"""Local participation controls and lesson allocation from observed decisions."""
from dataclasses import dataclass
from fractions import Fraction

from . import share11jd as jd
from .specialists11gh import rounded


@dataclass(frozen=True, slots=True)
class Comparison:
    rows: tuple
    share: int
    veto: bool


def compare(evidence, model, observed, sources, *, initial=None):
    """Keep direction estimation identical across all participation rules."""
    if type(evidence) is not jd.Evidence or type(observed) is not int or observed < 1:
        raise ValueError('invalid observations')
    if type(sources) is not int or sources < 0 or (not sources and any(evidence.external)):
        raise ValueError('inconsistent sources')
    own = evidence.own
    other = evidence.external
    count = 64*sources
    size = rounded(1000*observed, observed+count)
    accuracy = max(0, evidence.features[6])
    quality = rounded(10**7*observed, 10000*observed+count*accuracy**2)
    share = evidence.fraction(model)
    veto = any(other) and evidence.features[2] <= 0
    values = (size, quality, share if initial is None else initial, 1000 if veto else share)
    rows = evidence.candidates(model) + tuple(jd.mix(own, other, v) for v in values)
    return Comparison(rows, share, veto)


@dataclass(frozen=True, slots=True)
class History:
    """One class across all of its comparisons. Only pre-feedback forecasts count."""
    lessons: int
    decisions: int
    errors: int
    contrary: int
    conflicts: int

    def __post_init__(self):
        if (any(type(n) is not int or n<0 for n in
                (self.lessons,self.decisions,self.errors,self.contrary,self.conflicts))
                or not self.lessons or self.errors>self.decisions or self.contrary>self.decisions):
            raise ValueError('invalid lesson or error count')
        both = self.errors+self.contrary-self.conflicts
        if (both%2 or not 0<=both<=2*min(self.errors,self.contrary)
                or self.conflicts+both//2>self.decisions):
            raise ValueError('inconsistent binary forecasts')


def order(history, budget, strategy='need', start=0):
    """Request a block without inspecting any future lesson or example."""
    if (type(history) is not tuple or not history or any(type(h) is not History for h in history)
            or type(budget) is not int or budget<0 or type(start) is not int or not 0<=start<len(history)
            or strategy not in ('need','least','error','cycle')):
        raise ValueError('invalid lesson order')
    result = []
    booked = [0]*len(history)
    def benefit(k):
        data = history[k]
        n = data.lessons+booked[k]
        if strategy == 'error':
            return Fraction(data.errors, 1+booked[k])
        if strategy == 'least':
            return -n
        return Fraction(1+data.errors+data.conflicts,n*(n+1))
    for i in range(budget):
        k = (start+i)%len(history) if strategy=='cycle' else max(range(len(history)),key=benefit)
        booked[k] += 1
        result.append(k)
    return tuple(result)
