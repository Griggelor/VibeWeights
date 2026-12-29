"""Purchase one exploratory reply under the same ceiling as the remaining orders."""
from collections import Counter
from copy import copy
from random import Random

from .advice11gf import Card, Model, allocation, check
from .signals11gr import Tracker

ARMS = ('balanced', 'no_rare', 'random', 'cheap', 'unprobed', 'prior', 'pooled',
        'cumulative', 'local', 'free')


def neutral(prior):
    """Retain the two initial voices, local experience and both demand estimates."""
    if type(prior) is not Model or prior.blind:
        raise ValueError('invalid calibration')
    model = Model()
    for key, n in prior.counts.items():
        if type(key) is tuple and key[0] in ('paid', 'reply') and key[2] == 1:
            continue
        model.counts[key] = n
    return model


def cells(labels, k):
    return tuple(i for i, label in enumerate(labels) if label == k)


def probe(labels, cards, booked, arm, limit, lottery):
    if arm in ('unprobed', 'prior', 'local', 'free'):
        return None
    offers = {}
    for i, (k, c) in enumerate(zip(labels, cards, strict=True)):
        if c.third <= limit and booked[k] < 8 and (k != 2 or arm != 'no_rare'):
            if k not in offers or c.third < cards[offers[k]].third:
                offers[k] = i
    if not offers:
        return None
    if arm == 'random':
        return offers[Random(lottery).choice(sorted(offers))]
    if arm == 'cheap':
        return min(offers.values(), key=lambda i: (cards[i].third, i))
    return offers[min(offers, key=lambda k: (booked[k], k))]


class Cohort:
    """One tracker per eligible group. The pooled control only shares reliability."""
    def __init__(self, prior, arm='balanced', groups=(0, 1, 2)):
        if (type(arm) is not str or arm not in ARMS or type(groups) is not tuple
                or not groups or any(type(g) is not int or g < 0 for g in groups)
                or len(set(groups)) != len(groups)):
            raise ValueError('invalid groups')
        self.prior = prior if arm == 'prior' else neutral(prior)
        self.arm = arm
        self.booked = Counter()
        self.groups = groups
        self.agents = {k: self.fresh(str(k)) for k in groups}
        if arm == 'pooled':
            self.agents[-1] = self.fresh('shared')

    def fresh(self, owner):
        return Tracker(owner, self.prior, 'cumulative' if self.arm == 'cumulative' else 'separate')

    def replace(self, k, owner):
        if self.arm == 'pooled' or type(k) is not int or k not in self.groups:
            raise ValueError('unknown or shared group')
        if owner is None:
            self.agents.pop(k, None)
        else:
            self.agents[k] = self.fresh(owner)
        self.booked[k] = 0

    def _active(self, labels, cards, limit):
        active = self.groups if self.arm == 'pooled' else self.agents
        if (type(cards) is not tuple or type(labels) is not tuple or len(labels) != len(cards)
                or any(type(c) is not Card for c in cards) or any(type(k) is not int for k in labels)
                or set(labels) != set(active) or type(limit) is not int or not 0 <= limit <= len(cards)):
            raise ValueError('invalid active groups or ceiling')
        return labels

    def plan(self, labels, cards, *, limit=6, lottery=''):
        assigned = self._active(labels, cards, limit)
        if type(lottery) is not str or self.arm == 'random' and not lottery:
            raise ValueError('missing external lottery')
        models = {k: x.view()[0] for k, x in self.agents.items()}
        if self.arm == 'pooled':
            for k in self.groups:
                shared = copy(models[-1])
                shared.counts = shared.counts.copy()
                for name in ('usage', 'cases'):
                    for hot in (False, True):
                        shared.counts[name, hot] = models[k].counts[name, hot]
                models[k] = shared
        slot = probe(labels, cards, self.booked, self.arm, limit, lottery)
        options = []
        for i, (k, c) in enumerate(zip(assigned, cards)):
            row = []
            if i != slot and self.arm != 'free':
                if self.arm != 'local':
                    row.append((1, models[k].gain(c, 1)))
                if c.own:
                    row.append((2, models[k].gain(c, 2)))
            options.append(row)
        left = limit-(cards[slot].third if slot is not None else 0)
        path = list(allocation(cards, options, limit=left))
        if slot is not None:
            path[slot] = 1
        return tuple(path), slot

    def issue(self, labels, cards, plan, replies, *, limit=6, binding=''):
        """Record executed orders once. No label, demand or unpurchased reply is accepted."""
        assigned = self._active(labels, cards, limit)
        if (type(plan) is not tuple or type(replies) is not tuple or type(binding) is not str
                or sum(c.price(a) for c, a in zip(cards, plan, strict=True)) > limit):
            raise ValueError('invalid orders')
        rows = tuple(zip(cards, plan, replies, strict=True))
        for row in rows:
            check(*row, False, 0)
        flags, tickets, staged = [None]*len(cards), {}, {}
        for k, agent in self.agents.items():
            idx = range(len(cards)) if k == -1 else cells(assigned, k)
            staged[k] = copy(agent)
            ticket, decisions = staged[k].issue(tuple(rows[i] for i in idx), binding=binding)
            tickets[k] = ticket
            if k == -1 or self.arm != 'pooled':
                for i, decision in zip(idx, decisions, strict=True):
                    flags[i] = decision
        self.agents = staged
        self.booked.update(k for k, a in zip(labels, plan) if a == 1)
        return tickets, tuple(flags)

    def settle(self, reports):
        """Close a subset when the other scopes have expired. Reject an invalid batch in full."""
        if (type(reports) is not dict or any(type(k) is not int or k not in self.agents
                or type(v) is not tuple or len(v) != 2 for k, v in reports.items())):
            raise ValueError('invalid settlement')
        staged = {}
        for k, (key, rows) in reports.items():
            current = staged[k] = copy(self.agents[k])
            current.all = current.all.copy()
            current.settle(key, rows)
        self.agents.update(staged)
