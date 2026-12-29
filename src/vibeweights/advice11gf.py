"""A learner sees two admitted verdicts and quotes, never future demand or unbought replies."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction


ARMS = ('learned', 'blind', 'greedy', 'local', 'free', 'best', 'conflict', 'cheap')


def _vote(x):
    return type(x) is int and x in (-1, 0, 1)


@dataclass(frozen=True, slots=True)
class Card:
    votes: tuple
    risk: bool
    frequent: bool
    third: int
    own: int
    delay: bool

    def __post_init__(self):
        if (type(self.votes) is not tuple or len(self.votes) != 2 or not all(map(_vote, self.votes))
                or any(type(x) is not bool for x in (self.risk, self.frequent, self.delay))
                or type(self.third) is not int or self.third not in (1, 2, 4)
                or type(self.own) is not int or self.own not in (0, 1, 2, 4)
                or self.delay and not self.own):
            raise ValueError('invalid visible quotes')

    def price(self, action):
        if type(action) is not int or action not in (0, 1, 2) or action == 2 and not self.own:
            raise ValueError('unavailable action')
        return (0, self.third, self.own)[action]


def check(c, a, reply, right, uses):
    if (type(c) is not Card or not _vote(reply) or (not a and reply)
            or type(right) is not bool or type(uses) is not int or uses < 0):
        raise ValueError('invalid observation')
    c.price(a)


def allocation(cards, scores, greedy=False, *, limit=None):
    """Integer optimum under one common limit. Do not spend on a zero marginal gain."""
    if len(scores) != len(cards):
        raise ValueError('incomplete quotes')
    if type(greedy) is not bool:
        raise ValueError('invalid allocation mode')
    for card, row in zip(cards, scores):
        if (type(card) is not Card or type(row) not in (tuple, list)
                or any(type(item) is not tuple or len(item) != 2 or type(item[1]) is not int
                       or not card.price(item[0]) for item in row)
                or len(dict(row)) != len(row)):
            raise ValueError('invalid paid options')
    limit = len(cards) if limit is None else limit
    if type(limit) is not int or not 0 <= limit <= len(cards):
        raise ValueError("invalid ceiling")
    if greedy:
        order = sorted((Fraction(-v, c.price(a)), i, a) for i, (c, row) in
                       enumerate(zip(cards, scores)) for a, v in row if v > 0)
        plan = [0]*len(cards)
        for _, i, action in order:
            price = cards[i].price(action)
            if not plan[i] and price <= limit:
                plan[i] = action
                limit -= price
        return tuple(plan)
    states = {0: (0, ())}
    for c, row in zip(cards, scores):
        after = {cost: (value, path+(0,)) for cost, (value, path) in states.items()}
        for action, score in row:
            price = c.price(action)
            if score <= 0:
                continue
            for paid, (value, path) in states.items():
                target = paid + price
                if target <= limit and (target not in after or value+score > after[target][0]):
                    after[target] = value+score, path+(action,)
        states = after
    best = min(states, key=lambda x: (-states[x][0], x))
    return states[best][1]


class Model:
    """Counts of actually observed outcomes. The host supplies only settled rows."""
    def __init__(self, *, blind=False):
        if type(blind) is not bool:
            raise ValueError('invalid calibration mode')
        self.blind = blind
        self.counts = Counter()

    def context(self, c):
        return c.risk and not self.blind

    @classmethod
    def fit(cls, rows, *, blind=False):
        model = cls(blind=blind)
        model.observe(rows)
        return model

    def observe(self, rows, weight=1):
        if type(weight) is not int or weight < 1:
            raise ValueError('invalid sample weight')
        extra = Counter()
        for c, a, reply, right, uses in rows:
            check(c, a, reply, right, uses)
            risk = self.context(c)
            extra[c.votes, risk, right] += weight
            extra['usage', c.frequent] += weight*uses
            extra['cases', c.frequent] += weight
            if a:
                extra['reply', risk, a, right, reply] += weight
                extra['paid', risk, a, right] += weight
            for j, v in enumerate(c.votes):
                if v:
                    extra['seen', j] += weight
                    extra['correct', j] += weight*int((v == 1) == right)
        self.counts.update(extra)

    def best(self):
        return max((0, 1), key=lambda j: Fraction(self.counts['correct', j],
                                                   self.counts['seen', j] or 1))

    def outcomes(self, c, action):
        """Unnormalised yes-minus-four-no returns, by result of a paid question."""
        c.price(action)
        n, risk = self.counts, self.context(c)
        good, bad = (n[c.votes, risk, b]+1 for b in (True, False))
        if not action:
            return (good-4*bad,), good+bad
        yes, no = (n['paid', risk, action, b]+3 for b in (True, False))
        values = tuple(good*(1+n['reply', risk, action, True, v])*no
                       -4*bad*(1+n['reply', risk, action, False, v])*yes for v in (-1, 0, 1))
        return values, (good+bad)*yes*no

    def release(self, c, action, reply):
        if not _vote(reply) or not action and reply:
            raise ValueError('unpaid or invalid answer')
        c.price(action)
        if not reply:
            return self.outcomes(c, 0)[0][0] >= 0
        return self.outcomes(c, action)[0][reply+1] >= 0

    def gain(self, c, action):
        if c.price(action) == 0:
            return 0
        values, denominator = self.outcomes(c, action)
        # Missing replies preserve the earlier decision. Account for the actual
        # whole fee even if the answer will only cover the second half.
        old = sum(values)
        uplift = max(0, values[0])+max(0, values[2]) + (values[1] if old >= 0 else 0) - max(0, old)
        demand = 6+self.counts['usage', c.frequent]
        samples = 1+self.counts['cases', c.frequent]
        delay = 2 if action == 2 and c.delay else 1
        return round(Fraction(10**6*uplift*demand, denominator*samples*delay))-10**6*c.price(action)

    def plan(self, cards, arm='learned', *, limit=None):
        if (type(cards) is not tuple or any(type(c) is not Card for c in cards)
                or arm not in ARMS or (arm == 'blind') != self.blind):
            raise ValueError('invalid decision inputs')
        limit = len(cards) if limit is None else limit
        if type(limit) is not int or not 0 <= limit <= len(cards):
            raise ValueError('invalid ceiling')
        if arm in ('free', 'best'):
            return (0,)*len(cards)
        if arm in ('conflict', 'cheap'):
            plan, remaining = [], limit
            for c in cards:
                a = 2 if arm == 'cheap' and c.own and c.own < c.third else 1
                if c.votes[0]*c.votes[1] != -1 or c.price(a) > remaining:
                    a = 0
                remaining -= c.price(a)
                plan.append(a)
            return tuple(plan)
        scores = []
        for c in cards:
            row = [] if arm == 'local' else [(1, self.gain(c, 1))]
            if c.own:
                row.append((2, self.gain(c, 2)))
            scores.append(row)
        return allocation(cards, scores, arm == 'greedy', limit=limit)
