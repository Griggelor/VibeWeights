"""Private question planning. Only real, versioned replies enter either learner."""
from dataclasses import dataclass
from itertools import combinations
import json
from random import Random

import numpy as np

from . import growth12 as g, sprout12 as z, paths12 as p


@dataclass(frozen=True)
class Result:
    local: dict
    challenger: dict
    losses: tuple
    frozen: tuple

    @property
    def head(self):
        return self.challenger if self.losses[1] < self.losses[0] else self.local


def gains(votes, mass):
    """Expected total reduction in Bernoulli variance for each binary split.

    For a 0/1 query Q, E[Y|Q] is affine in Q. Its variance is
    Cov(Y,Q)^2/Var(Q), exactly averaging over both possible replies.
    Constant queries convey no information.
    """
    prob = mass / mass.sum()
    centered = votes - prob @ votes
    cov = (centered.T * prob) @ centered
    var = np.diag(cov)
    return np.divide((cov**2).sum(axis=0), var, out=np.zeros_like(var), where=var>1e-14)


def _novelty(x, seen):
    """Count underrepresented three-bit configurations, including unseen ones."""
    return sum(1/(1+sum(all(x[i]==old[i] for i in triple) for old in seen))
               for triple in combinations(range(6),3))


class Inquiry:
    """One sequential lesson. The local learner owns the question journal.

    All decisions can be reconstructed from the journal and calibrated hints.
    The challenger never participates in choosing a question. Corrections
    preserve the actual billed questions, not a fictional alternative history.
    """
    def __init__(self,teach,extra,streams,coefficients,*,seed=63,budget=24,controls=4):
        coefficients = tuple(coefficients)
        self._local = z.Growth(teach,extra,[],coefficients)
        self._other = z.Growth(teach,extra,streams,coefficients)
        self._configure(seed,budget,controls)

    def _configure(self,seed,budget,controls):
        keys = self._local.keys
        p._natural(seed)
        if not (1<=p._natural(controls)<=p._natural(budget)-4
                and budget<=len(keys)):
            raise ValueError('invalid control budget')
        self._config = (seed,budget,controls)
        self._cut = budget-controls
        self._reserved = tuple(Random(seed).sample(sorted(keys),controls))

    @property
    def history(self):
        return self._local.history

    def preview(self):
        """Return input, expected gain and coverage without reserving or training."""
        model = self._local
        rows = self.history
        if rows and rows[-1][2] is None:
            raise ValueError('reply pending')
        if len(rows)>=self._config[1]:
            return None
        if len(rows)>=self._cut:
            return self._reserved[len(rows)-self._cut],None,None
        seen = [x for _,x,_,_ in rows]
        free = sorted(set(model.keys).difference(seen,self._reserved))
        _,live = model._compute()
        if len(live):
            prior = model._prior[live]
            mass = np.exp2(prior-prior.max())
            votes = (model._votes[np.ix_(live,[model.keys.index(x) for x in free])]>0).astype(float)
        else:
            heads = model.contest().heads
            votes = np.array([[g.infer(h,x) for x in free] for h in heads],dtype=float)
            mass = np.ones(len(heads))
        values = gains(votes,mass)
        options = [(x,round(float(v),10),round(_novelty(x,seen),10))
                   for x,v in zip(free,values,strict=True)]
        return max(options,key=lambda row:row[1:])

    def issue(self):
        info = self.preview()
        if info is None:
            return None
        x = info[0]
        j = self._local.keys.index(x)
        self._local._events.append((j,None,0))
        return self._local._ticket(j),x

    def reply(self,ticket,value,*,revision=1):
        self._local.reply(ticket,value,revision=revision)

    def result(self):
        rows = self._local._events
        if len(rows)!=self._config[1] or rows[-1][1] is None:
            raise ValueError('incomplete lesson')
        # A temporary prefix copy keeps the live local learner intact. Both
        # forecasts are fixed before any control verdict is used to train.
        frozen = []
        final = []
        losses = []
        for obj in (self._local,self._other):
            prefix = z.Growth.__new__(z.Growth)
            prefix._setup(obj.keys,obj._n,obj._signals,obj._params,obj._session)
            prefix._events = rows[:self._cut]
            head = prefix.contest().head
            frozen.append(head)
            losses.append(sum(g.infer(head,obj.keys[j])!=y for j,y,_ in rows[self._cut:]))
            prefix._events = list(rows)
            prefix._cache = None
            final.append(prefix.contest().head)
        return Result(*final,tuple(losses),tuple(frozen))

    def dump(self):
        body = dict(version=1,config=self._config,local=json.loads(self._local.dump()),
                    challenger=json.loads(self._other.dump()))
        return g.encode(dict(body=body,checksum=g.digest(body)))

    @classmethod
    def load(cls,raw,teach,extra,coefficients,*,seed=63,budget=24,controls=4):
        try:
            body = json.loads(raw)['body']
            obj = cls.__new__(cls)
            params = tuple(coefficients)
            obj._local,obj._other = [z.Growth.load(g.encode(body[k]),teach,extra,params)
                                     for k in ('local','challenger')]
            obj._configure(seed,budget,controls)
            rows = obj.history
            if (obj._local._signals or obj._other.history or len(rows)>budget
                    or any(y is None for _,_,y,_ in rows[:-1])
                    or any(x in obj._reserved for _,x,_,_ in rows[:obj._cut])
                    or any(x!=obj._reserved[i] for i,(_,x,_,_) in enumerate(rows[obj._cut:]))
                    or obj.dump()!=raw):
                raise ValueError('incompatible inquiry journal')
            return obj
        except (KeyError,IndexError,TypeError) as err:
            raise ValueError('malformed inquiry journal') from err
