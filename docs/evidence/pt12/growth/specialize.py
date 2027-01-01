"""Grow a second expert on inconsistent experiences. Fold the pair into one cell."""
from functools import lru_cache
from itertools import combinations, product
import numpy as np
from vibeweights import growth12 as g, head12 as h


def fold(gate,left,right):
    # Signed z in {-1,+1}. Twice the gated score is (1-z)*left + (1+z)*right.
    interactions = list(combinations(range(6),2))
    w = [0]*21
    for (feature,sign),side in ((left,-1),(right,1)):
        w[feature] += sign
        w[6+interactions.index(tuple(sorted((gate,feature))))] += side*sign
    return dict(kind='hidden',weights=w,bias=0)


@lru_cache(maxsize=4)
def forks(keys):
    cells = []
    origins = []
    for gate in range(6):
        others = [j for j in range(6) if j!=gate]
        for a,b in product(others,repeat=2):
            for u,v in product((-1,1),repeat=2):
                if a==b and u==v:
                    continue
                cells.append(fold(gate,(a,u),(b,v)))
                origins.append((gate,a,u,b,v))
    rows = np.array([h._features(x,'hidden') for x in keys])
    votes = np.where(np.array([c['weights'] for c in cells])@rows.T>0,1,-1)
    return cells,votes,origins


def continue_learning(keys,history,judge,mode,limit):
    """Expand only on a demonstrated contradiction. No host or exam labels here."""
    if mode not in ('parent','conflict','always') or type(limit) is not int or limit<len(history):
        raise ValueError('bad mode or budget')
    g._points(keys)
    weights,narrow,_ = g._basis(tuple(keys))
    base = len(weights)
    votes = narrow
    if mode=='always':
        votes = np.vstack((narrow,forks(tuple(keys))[1]))
    live = np.arange(len(votes))
    labels = {}
    forked_at = 0 if mode=='always' else None
    work = 0

    def accept(x,y):
        nonlocal live,votes,work,forked_at
        if x not in keys or x in labels or type(y) is not int or y not in (0,1):
            raise ValueError('bad local judgement')
        labels[x] = y
        work += len(live)
        live = live[votes[live,keys.index(x)]==2*y-1]
        if len(live)==0 and mode=='conflict' and forked_at is None:
            forked_at = len(labels)
            extra = forks(tuple(keys))[1]
            votes = np.vstack((votes,extra))
            live = base+np.arange(len(extra))
            for old,answer in labels.items():
                work += len(live)
                live = live[votes[live,keys.index(old)]==2*answer-1]

    for x,y in sorted(history.items()):
        accept(x,y)
    while len(live) and len(labels)<limit:
        available = [j for j,x in enumerate(keys) if x not in labels]
        if not available:
            break
        balance = np.abs(votes[np.ix_(live,available)].sum(axis=0))
        work += len(available)*len(live)
        # When the parent family agrees everywhere, still seek disconfirmation.
        x = keys[available[int(balance.argmin())]]
        accept(x,judge(x))
    origin = child = None
    if len(live):
        best = int(live[0])
        if best<base:
            w = weights[best]
            child = dict(kind='hidden',weights=w[:-1],bias=w[-1])
        else:
            cells,_,origins = forks(tuple(keys))
            child,origin = cells[best-base],origins[best-base]
        if any(g.infer(child,x)!=y for x,y in labels.items()):
            raise ValueError('dropped a prior judgement')
    return dict(child=child,origin=origin,forked_at=forked_at,labels=labels,work=work)
