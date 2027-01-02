"""Private growth after the first committee runs out of distinguishing probes."""
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from . import paths12 as p, choice12 as c, growth12 as g, head12 as h


@dataclass(frozen=True)
class Contest:
    heads: tuple
    mistakes: tuple
    errors: tuple
    winner: int
    count: int

    @property
    def head(self):
        return self.heads[self.winner]


ROUTES = ('fixed','mutation','linear','interaction')


@lru_cache(maxsize=12)
def _features(keys):
    return np.array([h._features(x,'hidden')+[1] for x in keys],dtype=np.int32)


# Grow or prune one connection and permit the corresponding threshold shift.
# A beam is a work budget for a round. A new counterexample starts a new round.
_EDITS = np.vstack([np.eye(22,dtype=np.int32),-np.eye(22,dtype=np.int32)])
_EDITS = np.unique(np.vstack([_EDITS,_EDITS+_EDITS[21],_EDITS-_EDITS[21]]),axis=0)


def _offspring(w,design,y):
    children = (w[:,None,:]+_EDITS).reshape(-1,22)
    wrong = ((children@design.T>0)!=y).sum(axis=1)
    cost = 2*np.count_nonzero(children,axis=1)+np.abs(children).sum(axis=1)
    order = np.lexsort((cost,wrong))
    # Do not let identical children occupy the whole beam.
    seen = set()
    keep = []
    for i in order:
        key = children[i].tobytes()
        if key not in seen:
            keep.append(i)
            seen.add(key)
            if len(keep)==len(w):
                break
    return children[keep],int(wrong[order[0]])


def _evolve(weights,design,y):
    best = weights[0]
    error = int(((design@best>0)!=y).sum())
    for _ in range(4):
        if not error:
            break
        weights,loss = _offspring(weights,design,y)
        if loss<error:
            best,error = weights[0],loss
    return c._head(best.tolist())


def _ridge(a,y,kind):
    """Same ridge 2, free intercept as head12.fit, integer normal equations.

    This small system is positive definite, so Bareiss elimination needs no
    pivot exchange. Python integers avoid platform-dependent BLAS rounding.
    Only the final ratios of determinants are converted to binary64.
    """
    x = a if kind=='hidden' else a[:,[0,1,2,3,4,5,-1]]
    gram = x.T@x
    gram[:-1,:-1] += 2*np.eye(len(gram)-1,dtype=gram.dtype)
    matrix = np.column_stack((gram,x.T@(2*y-1))).astype(object)
    divisor = 1
    for k in range(len(gram)-1):
        pivot = matrix[k,k]
        rest = matrix[k+1:,k+1:]
        rest[:] = (pivot*rest-matrix[k+1:,k:k+1]*matrix[k,k+1:])//divisor
        divisor = pivot
    det = matrix[-1,-2]
    nums = [0]*len(gram)
    for k in reversed(range(len(gram))):
        rhs = matrix[k,-1]*det-sum(matrix[k,j]*nums[j] for j in range(k+1,len(gram)))
        nums[k] = rhs//matrix[k,k]
    values = [round(n/det,12) or 0. for n in nums]
    return dict(kind=kind,weights=values[:-1],bias=values[-1])


class Growth(p.Paths):
    """Continue all alternatives even if no original candidate survived.

    A prefix is the full learning state. Cached contestants never contain a
    label from the future and a correction changes the affected cache keys.
    """
    def _setup(self,*args,**kwargs):
        super()._setup(*args,**kwargs)
        self._binding = g.digest(['growth-1',self._binding])
        self._rounds = {}

    def reply(self,ticket,value,*,revision=1):
        super().reply(ticket,value,revision=revision)
        if revision>1:
            self._rounds.clear()

    def _parent(self,rows):
        if len(rows)>4:
            return self._round(rows[:-1])[0][1]
        return None

    def _round(self,rows):
        if rows in self._rounds:
            return self._rounds[rows]
        j,y = zip(*rows,strict=True)
        a = _features(self.keys)[list(j)]
        y = np.array(y)
        losses = ((self._votes[:,j]>0)!=y).sum(axis=1)
        rank = np.lexsort((-np.round(self._scores.mean(axis=0),8),losses))
        parents = np.array([self._weights[i] for i in rank[:24]],dtype=np.int32)
        samples = [(self.keys[i],bit) for i,bit in rows]
        # A previous mutation remains eligible after the next observation.
        # An equally good newcomer cannot displace it on the training set.
        inherited = self._parent(rows)
        if inherited is not None:
            v = inherited['weights']
            parents[-1] = v+[0]*(21-len(v))+[inherited['bias']]
            if np.count_nonzero((a@parents[-1]>0)!=y)<=losses[rank[0]]:
                parents[[0,-1]] = parents[[-1,0]]
        mutant = _evolve(parents,a,y)
        heads = (c._head(self._weights[rank[0]]),mutant,
                 _ridge(a,y,'linear'),_ridge(a,y,'hidden'))
        errors = tuple(sum(g.infer(head,x)!=bit for x,bit in samples) for head in heads)
        self._rounds[rows] = heads,errors
        return heads,errors

    def contest(self):
        base = self.decision()
        rows = tuple((j,y) for j,y,_ in self._events[:base.count])
        if not rows:
            return Contest((None,)*4,(0,)*4,(0,)*4,0,0)
        mistakes = [0]*len(ROUTES)
        for t in range(4,len(rows)):
            j,y = rows[t]
            for k,head in enumerate(self._round(rows[:t])[0]):
                mistakes[k] += int(g.infer(head,self.keys[j])!=y)
        heads,errors = self._round(rows)
        if base.head is not None:
            # Consistent incumbent keeps the serving slot. Continue the
            # independent fixed ranking for an honest prequential control.
            winner = 0
            heads = (base.head,*heads[1:])
        else:
            winner = min(range(len(heads)),key=lambda k:(3*errors[k]+mistakes[k],errors[k],k))
        return Contest(deepcopy(heads),tuple(mistakes),errors,winner,len(rows))

    def issue(self):
        pair = super().issue()
        if pair:
            return pair
        contest = self.contest()
        used = {j for j,_,_ in self._events}
        free = [j for j in range(len(self.keys)) if j not in used]
        if not free or not contest.count:
            return None
        # A unanimous sparse population can still be wrong. Prefer direct
        # falsification by competitors, then low margins in the growing heads.
        def priority(j):
            x = self.keys[j]
            scores = [h.score(head,x) for head in contest.heads]
            votes = sum(s>1e-10 for s in scores)
            return min(votes,len(scores)-votes),-round(min(abs(s) for s in scores[2:]),8)
        j = max(free,key=priority)
        self._events.append((j,None,0))
        return self._ticket(j),self.keys[j]
