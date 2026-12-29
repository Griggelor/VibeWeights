"""One allocation for reported and self-detected gaps, relative to free use."""
from dataclasses import dataclass, replace
from math import isfinite

from .assess11fa import Case, Head, PRICE
from .initiative11fe import Initiative, Opportunity


@dataclass(frozen=True, slots=True)
class Offer:
    case: Case
    free: str
    gains: tuple

    def __post_init__(self):
        if (type(self.case) is not Case or type(self.free) is not str
                or self.free not in ('hold','keep') or type(self.gains) is not tuple
                or any(type(entry) is not tuple or len(entry)!=2 or type(entry[0]) is not str
                       or entry[0] not in ('check','teach') or type(entry[1]) is not float
                       or not isfinite(entry[1]) for entry in self.gains)
                or len(dict(self.gains)) != len(self.gains)
                or self.case.same_origin and 'check' in dict(self.gains)
                or self.case.status=='withdrawn' and (self.gains or self.free!='keep')):
            raise ValueError('invalid review alternatives')


def notice(head, case):
    if case.status=='withdrawn':
        return Offer(case,'keep',())
    scores = head.estimate(case)
    free = 'keep' if scores['keep']>0 else 'hold'
    acts = ('teach',) if case.same_origin else ('check','teach')
    return Offer(case, free, tuple((a,(1+case.uses)*(scores[a]-scores[free])) for a in acts))


def allocate(offers, budget):
    """Offer one paid action at most per key. Zero incremental value stays free."""
    if (type(budget) is not int or budget<0 or type(offers) is not tuple
            or any(type(o) is not Offer for o in offers)
            or len({o.case.key for o in offers})!=len(offers)):
        raise ValueError('invalid budget or repeated opportunity')
    # Only keep paid choices in the path. Memory depends on spend, not pool size.
    states = {0:(0.,())}
    for o in sorted(offers,key=lambda x:x.case.key):
        new = states.copy()
        for cost,(value,path) in states.items():
            for a,gain in sorted(o.gains):
                nxt = cost+PRICE[a]
                if gain<=0 or nxt>budget:
                    continue
                total = value+gain
                if not isfinite(total):
                    raise ValueError('invalid total utility')
                if nxt not in new or total>new[nxt][0]:
                    new[nxt] = total,path+((o.case.key,a),)
        states = new
    best = min(states,key=lambda k:(-states[k][0],k))
    selected = dict(states[best][1])
    return tuple(selected.get(o.case.key,o.free) for o in offers)


def shared(head, initiative, cases, options, budget, *, masked=False):
    """Actions in order of cases, then options. No host, teacher or labels."""
    if (type(head) is not Head or type(initiative) is not Initiative or type(masked) is not bool
            or type(cases) is not tuple or any(type(c) is not Case for c in cases)
            or type(options) is not tuple or any(type(o) is not Opportunity for o in options)):
        raise ValueError('wrong assessment inputs')
    if masked:
        def hide(c):
            return replace(c,previous=0,original_value=0.,other_value=0.)
        cases = tuple(map(hide,cases))
        options = tuple(replace(o,case=hide(o.case),revision=0) for o in options)
    offers = tuple(notice(head,c) for c in cases)
    extra = tuple(Offer(o.case,'keep',(('check',initiative.benefit(o)),)) for o in options)
    return allocate(offers+extra,budget)
