"""Price each FT activity against its own next lesson before pooling funds."""
from dataclasses import dataclass

from . import classroom11hb as hb
from .value11gq import WIDTH, UNIT, fit

MEMORIES = ('adaptive', 'short')
# Draws 0 and 1 are distinct even though both issue an early skip.
DECLINE, LATER, OWN, SOURCE = range(4)


def pair(options, index, price):
    """Own and optional foreign plan for exactly one activity and price."""
    if type(index) is not int or index not in range(4) or type(price) is not int or price not in (1, 2):
        raise ValueError('invalid lesson')
    result = tuple(p for p in options if p.index == index and p.cost == price)
    kinds = ('one', 'import') if price == 1 else ('teach', 'check')
    if not result or tuple(p.kind for p in result) != kinds[:len(result)]:
        raise ValueError('incomplete or duplicate lesson')
    return result


def freeze(state, options, index, price, history):
    plans = pair(options, index, price)
    rates = [hb.forecast(history, m)[1] for m in MEMORIES]
    return tuple((p.value, tuple(hb.features(state, p, plans[0], r) for r in rates))
                 for p in plans)


@dataclass(frozen=True, slots=True)
class Trial:
    bids: tuple
    draw: int
    reward: int

    def __post_init__(self):
        if (type(self.bids) is not tuple or len(self.bids) not in (1, 2)
                or type(self.draw) is not int or not DECLINE <= self.draw < len(self.bids)+2
                or type(self.reward) is not int or not -16 <= self.reward <= 24):
            raise ValueError('invalid observed trial')

    def residuals(self, memory):
        # Uniformly assigned after freezing bids. Unrelated draws contribute zero
        # to each raw contrast. Visible rewards are centered per reported use.
        weighted = self.reward * UNIT * (2+len(self.bids))
        own = self.bids[0][0]
        for positive, negative, prior in ((LATER, DECLINE, 0), (OWN, DECLINE, own),
                                         (SOURCE, OWN, self.bids[-1][0]-own)):
            if positive == SOURCE and len(self.bids) == 1:
                break
            sign = int(self.draw == positive) - int(self.draw == negative)
            yield self.bids[int(positive == SOURCE)][1][memory], weighted*sign-prior


def learn(trials):
    models = {}
    for j, mode in enumerate(MEMORIES):
        rows = ([], [], [])
        for trial in trials:
            for i, observation in enumerate(trial.residuals(j)):
                rows[i].append(observation)
        models[mode] = tuple(fit(tuple(row)) for row in rows)
    return models


def corrected(state, options, rates, model, *, nowait=False):
    """Retain three quarters of GS under high-variance, single-draw corrections."""
    if (type(nowait) is not bool or type(model) is not tuple or len(model) != 3
            or any(type(row) is not tuple or len(row) != WIDTH or any(type(x) is not int for x in row)
                   for row in model)):
        raise ValueError('invalid lesson model')

    def adjust(p, own, beta):
        x = hb.features(state, p, own, rates)
        return hb.rounded(sum(a*b for a, b in zip(x, beta, strict=True)), 400)

    values = []
    for p in options:
        own = pair(options, p.index, p.cost)[0]
        wait = 0 if nowait else max(0, adjust(own, own, model[0]))
        early = p.value + adjust(own, own, model[1])
        if p != own:
            early += adjust(p, own, model[2])
        values.append(early - wait)
    return tuple(values)
