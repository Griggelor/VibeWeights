"""Private GS menus, corrections from randomized two-period purchases and GU feedback."""
from dataclasses import dataclass
from fractions import Fraction

from . import grants11gy as gy, inquiry11gs as gs, value11gq as gq, visibility11gu as gu
from .specialists11gh import rounded

MEMORIES = ('adaptive', 'blind', 'short')
UNIT = gq.UNIT


@dataclass(frozen=True, slots=True)
class Feedback:
    report: gu.Report
    agrees: int | None

    def __post_init__(self):
        if (type(self.report) is not gu.Report or self.agrees is not None
                and (type(self.agrees) is not int or not 0 <= self.agrees < 256)):
            raise ValueError('invalid past contact')


def _estimate(rows):
    # GU with unequal group sizes. Abstention by the provider tells us
    # nothing about the validity of a recommendation.
    seen, valid, trials = 0, [0,0], [0,0]
    for row in rows:
        seen += sum(row.report.seen)
        if row.agrees is not None:
            for j, flag in enumerate(row.report.seen):
                k = (row.agrees >> j) & 1
                trials[k] += flag
                valid[k] += row.report.counts[j] > 0
    return (Fraction(1+seen, 2+8*len(rows)),
            *(Fraction(1+v, 2+n) for v,n in zip(valid,trials,strict=True)))


def _error(rates, row):
    error = 0
    for j, flag in enumerate(row.report.seen):
        error += (rates[0]-flag)**2
        if flag and row.agrees is not None:
            error += (rates[1+((row.agrees >> j) & 1)]-int(row.report.counts[j]>0))**2
    return error


def forecast(history, mode):
    if (mode not in MEMORIES or type(history) is not tuple
            or any(type(row) is not Feedback for row in history)):
        raise ValueError('invalid memory')
    if mode == 'blind':
        history = tuple(Feedback(r.report.blind(),r.agrees) for r in history)
    short = mode == 'short' or sum(
        _error(_estimate(history[t-2:t]),history[t]) - _error(_estimate(history[:t]),history[t])
        for t in range(max(2,len(history)-2),len(history))) < 0
    rates = _estimate(history[-2:] if short else history)
    return int(short), tuple(round(100*r) for r in rates)


def shortlist(state, policy):
    """Offer the strongest lesson and strongest source option at each price."""
    if type(state) is not gs.State:
        raise ValueError('unbound classroom')
    all_bids = gs.quotes(state,policy)
    options = []
    for price in (1,2):
        for kind in (('one','teach'),('import','check')):
            available = [p for p in all_bids if p.cost == price and p.kind in kind]
            if available:
                options.append(max(available,key=lambda p:p.value))
    return tuple(options)


def features(state, p, own, rates):
    i = p.index
    return (100, 100*(p.cost-1), 25*state.demand[i], round(p.value/10000),
            round(own.value/10000), 100*int(not state.counts[i]),
            round(abs(state.local[i])/10000), round(abs(state.proposal(i))/10000),
            100*int(p.kind=='check'), *(2*v-100 for v in rates))


def sample(state, options, price, history):
    """Freeze the candidates before randomizing between wait, lesson and import."""
    choices = tuple(p for p in options if p.cost==price)
    return [(p.value,tuple(features(state,p,choices[0],forecast(history,m)[1])
                           for m in MEMORIES)) for p in choices]


def learn(examples):
    """Early lesson minus waiting. Source minus that displaced lesson.

    One observation per learner and window. The common centering term
    cancels in expectation under uniform assignment within that window.
    """
    models = {}
    for j, mode in enumerate(MEMORIES):
        coefficients = []
        for k in (0,1):
            pairs = []
            for offers,draw,visible in examples:
                if (type(draw) is not int or not 0 <= draw <= len(offers)
                        or len(offers) not in (1,2) or type(visible) is not int or not 0 <= visible <= 80):
                    raise ValueError('invalid randomized purchase')
                if k >= len(offers):
                    continue
                sign = int(draw==k+1)-int(draw==k)
                delta = (visible-20)*UNIT*(len(offers)+1)*sign
                prior = offers[k][0]-(offers[0][0] if k else 0)
                pairs.append((offers[k][1][j],delta-prior))
            coefficients.append(gq.fit(tuple(pairs)))
        models[mode] = tuple(coefficients)
    return models


def corrected(state, options, rates, model, *, nowait=False):
    if (type(model) is not tuple or len(model)!=2 or any(type(coefs) is not tuple
            or len(coefs)!=gq.WIDTH or any(type(v) is not int for v in coefs) for coefs in model)):
        raise ValueError('invalid correction')
    values = []
    for p in options:
        own = next(o for o in options if o.cost==p.cost)
        def delta(q, beta):
            return rounded(sum(x*y for x,y in zip(features(state,q,own,rates),beta,strict=True)),100)
        lesson = 0 if nowait else delta(own,model[0])
        displaced = 0 if p==own else delta(p,model[1])
        values.append(p.value+lesson+displaced)
    return tuple(values)


@dataclass(frozen=True, slots=True)
class Menu:
    """Bind the exact issued catalog to a specific private classroom."""
    state: gs.State
    options: tuple
    quote: gy.Rates
    revision: str

    def __post_init__(self):
        if (type(self.state) is not gs.State or type(self.quote) is not gy.Rates
                or type(self.revision) is not str or not self.revision
                or type(self.options) is not tuple or any(type(p) is not gs.Plan for p in self.options)
                or tuple(p.cost for p in self.options)!=tuple(c for c,_ in self.quote.bids)):
            raise ValueError('unbound quote')

    def purchase(self, ledger, ticket, policy, revision, *, all_options=False):
        if type(all_options) is not bool:
            raise ValueError('invalid catalog mode')
        options = gs.quotes(self.state,policy)[1:] if all_options else shortlist(self.state,policy)
        if self.revision!=revision or self.options!=options:
            raise ValueError('changed workshop or lesson')
        slot = ledger.redeem(self.quote.owner,ticket,accepted=(self.quote,))
        return self.options[slot] if slot!=-1 else gs.Plan('skip',-1,None,0,0)
