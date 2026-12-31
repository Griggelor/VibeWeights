"""Price a one-unit group holdback from two paid, matched FT trajectories."""
from . import grants11gy as gy
from .specialists11gh import rounded
from .value11gq import UNIT, WIDTH, fit


def _validate(rates, opening):
    if (type(opening) is not int or not 0 <= opening <= 8
            or type(rates) is not tuple or len(rates) != 4
            or any(type(r) is not gy.Rates or {p for p, _ in r.bids} != {1, 2} for r in rates)
            or len({r.owner for r in rates}) != 4):
        raise ValueError('invalid FT auction')


def features(rates, opening):
    """Only public prices and bids, before either arm executes."""
    _validate(rates, opening)
    if not opening:
        raise ValueError('no unit to reserve')
    full = gy.order(rates, opening)
    reserve = gy.order(rates, opening-1)
    prices = [q.bids[i][0] if i >= 0 else 0 for q, i in zip(rates, full, strict=True)]

    def total(slots):
        return sum(q.bids[i][1] for q, i in zip(rates, slots, strict=True) if i >= 0)

    def peak(cost):
        return [max(0, max(v for c, v in q.bids if c == cost)) for q in rates]

    one, two = peak(1), peak(2)
    return (100, 25*(opening-4), 25*prices.count(2), 25*prices.count(1),
            25*sum(i != j for i, j in zip(full, reserve, strict=True)), 100*int(sum(prices) < opening),
            rounded(total(full), 40000), rounded(total(full)-total(reserve), 10000),
            rounded(max(one), 10000), rounded(max(two), 10000),
            rounded(sum(one), 40000), rounded(sum(two), 40000))


def _vector(row):
    return type(row) is tuple and len(row) == WIDTH and all(type(x) is int for x in row)


def learn(samples):
    """One window covers four pupils, two periods, eight uses and five parts."""
    if (type(samples) is not tuple or not samples
            or any(type(s) is not tuple or len(s) != 3 or not _vector(s[0])
                   or any(type(y) is not int or not 0 <= y <= 320 for y in s[1:]) for s in samples)):
        raise ValueError('missing or invalid paired outcomes')
    return fit(tuple((x, (reserved-full)*UNIT) for x, full, reserved in samples))


def predict(x, model):
    if not _vector(x) or not _vector(model):
        raise ValueError('invalid group predictor')
    return rounded(sum(i*j for i, j in zip(x, model, strict=True)), 100)


def choose(rates, opening, t, model):
    """A tie keeps flexible GS. Unused early money is always available late."""
    _validate(rates, opening)
    if type(t) is not int or t not in range(6) or not _vector(model):
        raise ValueError('invalid decision')
    hold = t % 2 == 0 and predict(features(rates, opening), model) > 0
    return gy.order(rates, opening-int(hold))


def protect(menus, opening, t, model):
    """Each workshop can veto displacement of its specific rare GS purchase."""
    rates = tuple(m.quote for m in menus)
    chosen = choose(rates, opening, t, model)
    full = gy.order(rates, opening)
    veto = any(i >= 0 and i != j and m.state.demand[m.options[i].index] == 1
               for m, i, j in zip(menus, full, chosen, strict=True))
    return (full if veto else chosen), veto
