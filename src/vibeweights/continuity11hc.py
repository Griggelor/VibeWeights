"""Optional exploration, receipt-conditioned trust and short shared accounts."""
from dataclasses import dataclass

from .advice11gf import Model, allocation
from .groups11gv import Cohort
from .signals11gr import Tracker

COMPARISONS = {'hc': ('balanced', 'skip', 'prior', 'local', 'free'),
               'hg': ('hc', 'short', 'unseen', 'penalty', 'prior'),
               'hk': ('hg', 'flex', 'share')}
ADAPTIVE = ('hg', 'short', 'unseen', 'penalty', 'hk', 'flex', 'share')
ROLLING = ('hk', 'flex', 'share')
MODES = (*ADAPTIVE, 'hc', 'skip', 'balanced', 'prior', 'local', 'free')


class Trust(Tracker):
    """Update the paid source at its own rate, with symmetric errors across signs."""

    def __init__(self, owner, prior, arm):
        if type(arm) is not str or arm not in ADAPTIVE:
            raise ValueError('unknown trust rule')
        super().__init__(owner, prior, 'short' if arm == 'short' else 'separate')
        self.arm = arm
        self.assessed = ()

    def settle(self, key, reports):
        ticket = self.pending[0] if self.pending else None
        result = super().settle(key, reports)
        outcomes = []
        for (_, action, reply), report in zip(ticket.rows, reports, strict=True):
            if action != 1 or report is None:
                continue
            if not reply:
                outcomes.append(0)
            elif report[0] is not None:
                outcomes.append(1 if (reply == 1) == report[0] else -1)
            elif self.arm == 'penalty':
                outcomes.append(-1)
        if self.arm == 'short':
            self.assessed = (*self.assessed, tuple(outcomes))[-4:]
        else:
            self.assessed = (*self.assessed, *outcomes)[-8:]
        return result

    def view(self):
        model, selected = super().view()
        values = sum(self.assessed, ()) if self.arm == 'short' else self.assessed
        for risk in (False, True):
            for valid in (False, True):
                # Three favourable pseudo-observations in addition to GF smoothing.
                good = 1 if valid else -1
                for sign in (-1, 0, 1):
                    model.counts['reply', risk, 1, valid, sign] = (
                        values.count(sign*good) + 3*int(sign == good))
                model.counts['paid', risk, 1, valid] = len(values)+3
        return model, selected


def prospect(agent):
    """Short receipt history. An unanswered report is not a contrary judgement."""
    recent = agent.recent
    return (7+sum(c['visible'] for c in recent))*1000//(8+sum(c['all'] for c in recent))


def fourth_unit(cards, scores):
    """Estimate the displaced return around the normal rate of four coins per turn."""
    ranks = []
    for c, row in zip(cards, scores, strict=True):
        if row:
            rate, price = max((value//c.price(a), c.price(a)) for a, value in row)
            if rate > 0:
                ranks.extend([rate]*price)
    return sorted(ranks+[0]*4, reverse=True)[3]


@dataclass(frozen=True)
class Account:
    turn: int = 0
    left: int = 12
    rates: tuple = ()

    def __post_init__(self):
        if (type(self.turn) is not int or self.turn < 0
                or type(self.left) is not int or not 0 <= self.left <= 12
                or self.turn%3 == 0 and self.left != 12
                or type(self.rates) is not tuple or len(self.rates) > min(self.turn, 6)
                or any(type(v) is not int or v < 0 for v in self.rates)):
            raise ValueError('invalid account')

    def limit(self, arm):
        if type(arm) is not str or arm not in MODES:
            raise ValueError('unknown spending rule')
        if arm == 'share':
            return self.left//(3-self.turn%3)
        return self.left if arm in ROLLING else min(4, self.left)

    def reserve(self, arm):
        if type(arm) is not str or arm not in MODES:
            raise ValueError('unknown spending rule')
        if arm != 'hk' or not self.rates or self.turn%3 == 2:
            return 0
        # A larger remaining balance than normal reduces the incentive to save.
        return sum(self.rates)*4*(2-self.turn%3)//(len(self.rates)*max(1, self.left))

    def advance(self, arm, paid, rate):
        if (type(paid) is not int or not 0 <= paid <= self.limit(arm)
                or type(rate) is not int or rate < 0):
            raise ValueError('invalid debit or price')
        balance = self.left-paid
        return Account(self.turn+1, 12 if self.turn%3 == 2 else balance,
                       (*self.rates, rate)[-6:])


class School(Cohort):
    """The same GV ordering and settlement path for every voluntary variant."""

    def __init__(self, prior, arm):
        if type(arm) is not str or arm not in (*ADAPTIVE, 'hc', 'skip'):
            raise ValueError('unknown experiment')
        self.mode = arm
        super().__init__(prior, 'unprobed')
        self.baseline = Model()
        self.baseline.counts = prior.counts.copy()

    def fresh(self, owner):
        if self.mode in ADAPTIVE:
            return Trust(owner, self.prior, self.mode)
        return super().fresh(owner)

    def choose(self, labels, cards, account):
        if type(account) is not Account:
            raise ValueError('invalid spending account')
        limit = account.limit(self.mode)
        self._active(labels, cards, limit)
        beliefs = {k: a.view()[0] for k, a in self.agents.items()}
        scores, boosted = [], []
        for k, c in zip(labels, cards, strict=True):
            gain = beliefs[k].gain(c, 1)
            chance = 1000 if self.mode == 'unseen' else prospect(self.agents[k])
            potential = self.baseline.gain(c, 1)+10**6*c.third
            bonus = 2*potential*chance//(1000*(1+self.booked[k]))
            if self.mode == 'skip' and k == 2:
                bonus = 0
            boosted.append(gain <= 0 < gain+bonus)
            row = [(1, gain+bonus)]
            if c.own:
                row.append((2, beliefs[k].gain(c, 2)))
            scores.append(row)
        threshold = account.reserve(self.mode)
        adjusted = [[(a, v-threshold*c.price(a)) for a, v in row]
                    for c, row in zip(cards, scores, strict=True)]
        plan = allocation(cards, adjusted, limit=limit)
        probes = tuple(i for i, a in enumerate(plan) if a == 1 and boosted[i])
        return plan, probes, fourth_unit(cards, scores)
