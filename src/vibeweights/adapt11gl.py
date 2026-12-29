"""Independent learners that may update only on already closed GF batches."""
from fractions import Fraction

from .advice11gf import Model, allocation

ARMS = ('fading', 'frozen', 'cumulative', 'window', 'simple', 'free')
WEIGHTS = (32, 24, 18, 14, 10, 8, 6, 4, 3, 2, 1)


class Recent:
    """Independent plug-in Bayes rule. Fit symmetric accuracy from four batches."""
    def __init__(self, history):
        hits = [8, 8, 8, 8]
        seen = [10, 10, 10, 10]
        active = [4, 4]
        paid = [5, 5]
        cases, valid, uses = 2, 1, 12
        for rows in history:
            for c, a, r, ok, count in rows:
                cases += 1
                valid += ok
                uses += count
                if a:
                    paid[a-1] += 1
                    active[a-1] += bool(r)
                for j, v in enumerate((*c.votes, r if a == 1 else 0, r if a == 2 else 0)):
                    if v:
                        hits[j] += (v == 1) == ok
                        seen[j] += 1
        self.accuracy = tuple(zip(hits, seen))
        self.presence = tuple(zip(active, paid))
        self.prior = valid, cases-valid
        self.demand = Fraction(uses, cases)

    def odds(self, card):
        good, bad = self.prior
        for v, (hit, n) in zip(card.votes, self.accuracy[:2]):
            if v:
                good *= hit if v == 1 else n-hit
                bad *= n-hit if v == 1 else hit
        return good, bad

    def release(self, c, a, r):
        yes, no = self.odds(c)
        if r:
            hit, n = self.accuracy[a+1]
            yes *= hit if r == 1 else n-hit
            no *= n-hit if r == 1 else hit
        return yes >= 4*no

    def plan(self, cards):
        options = []
        for c in cards:
            yes, no = self.odds(c)
            row = []
            for a in ((1, 2) if c.own else (1,)):
                hit, n = self.accuracy[a+1]
                pos, neg = yes*hit-4*no*(n-hit), yes*(n-hit)-4*no*hit
                diff = max(0, pos)+max(0, neg)-n*max(0, yes-4*no)
                gain = Fraction(diff, n*(yes+no))*self.demand*Fraction(*self.presence[a-1])
                if a == 2 and c.delay:
                    gain /= 2
                row.append((a, round((gain-c.price(a))*10**6)))
            options.append(row)
        return allocation(cards, options)


class Learner:
    """Each arm receives its own factual observations. No switch flag or seed."""
    def __init__(self, strategy, prior):
        if strategy not in ARMS or type(prior) is not Model or prior.blind:
            raise ValueError('invalid adaptation')
        self.prior = prior.counts.copy()
        self.strategy = strategy
        self.history = []
        self.model = self._fresh() if strategy != 'simple' else Recent(())

    def _fresh(self):
        model = Model()
        model.counts.update(self.prior)
        return model

    def closed(self, rows):
        if type(rows) is not tuple or any(type(r) is not tuple for r in rows):
            raise ValueError('expected closed factual batch')
        if self.strategy == 'cumulative':
            self.model.observe(rows, 4)
            return
        if self.strategy in ('free', 'frozen'):
            return
        if self.strategy == 'simple':
            Model.fit(rows)
            self.history = (self.history+[rows])[-4:]
            self.model = Recent(self.history)
            return
        factors = WEIGHTS if self.strategy == 'fading' else (32,)*4
        recent = (self.history+[rows])[-len(factors):]
        updated = self._fresh()
        for block, factor in zip(reversed(recent), factors):
            updated.observe(block, factor)
        self.history, self.model = recent, updated

    def choose(self, cards):
        if self.strategy == 'free':
            return self.model.plan(cards, 'free')
        return self.model.plan(cards)

    def flags(self, rows):
        return [(self.model.release(c, 0, 0), self.model.release(c, a, r)) for c, a, r in rows]
