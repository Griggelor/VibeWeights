"""One continuing private state, two new judgements per incoming host.

Only bit constraints and a per-candidate evidence envelope cross the boundary.
Original logits and the functions that generated the judgements need not survive.
"""
import json
import numpy as np
from vibeweights import growth12 as g
import active


def begin(teach,extra):
    weights,_,_ = active.library(tuple(teach),tuple(extra))
    return dict(binding=g.digest([teach,extra,weights]), sources=[], labels={},
                envelope=[0]*len(weights), child=None)


def advance(state,receipt,teach,extra,source,deltas,judge,*,budget=2):
    if (g.digest(state)!=receipt or type(source) is not str or not source or
            source in state['sources'] or type(budget) is not int or budget<0):
        raise ValueError('repeated or inconsistent stage')
    teach,extra = tuple(teach),tuple(extra)
    keys = teach+extra
    weights,votes,prior = active.library(teach,extra)
    if state['binding']!=g.digest([teach,extra,weights]):
        raise ValueError('candidate basis changed')
    envelope = np.array(state['envelope'],dtype=float)
    if (envelope.shape!=prior.shape or not np.isfinite(envelope).all()
            or np.any(envelope<0) or np.any(envelope>1.000000001)):
        raise ValueError('invalid evidence')
    labels = state['labels'].copy()
    live = np.arange(len(weights))
    available = list(range(len(keys)))
    for x,y in sorted(labels.items()):
        if x not in keys or type(y) is not int or y not in (0,1):
            raise ValueError('invalid earlier judgement')
        j = keys.index(x)
        available.remove(j)
        live = live[votes[live,j]==2*y-1]
    if not len(live):
        raise ValueError('previous class exhausted')
    if deltas is not None:
        envelope = np.maximum(envelope,active.hints(teach,[deltas]))
    priority = np.log2(prior)+8*envelope**2
    for _ in range(budget):
        if len(live)<2 or not available:
            break
        mass = np.exp2(priority[live])
        imbalance = abs(mass@votes[np.ix_(live,available)])/mass.sum()
        if np.all(imbalance>=1-1e-12):
            break
        j = available.pop(int(np.round(imbalance,10).argmin()))
        y = judge(keys[j])
        if type(y) is not int or y not in (0,1):
            raise ValueError('expected one bit')
        labels[keys[j]] = y
        live = live[votes[live,j]==2*y-1]
        if not len(live):
            break
    child = None
    if len(live):
        w = weights[live[np.round(priority[live],9).argmax()]]
        n = 21 if any(w[6:-1]) else 6
        child = dict(kind='linear' if n==6 else 'hidden',bias=w[-1],weights=w[:n])
        if any(g.infer(child,x)!=y for x,y in labels.items()):
            raise ValueError('prior experience lost')
    return dict(binding=state['binding'],sources=state['sources']+[source],
                labels=labels,envelope=envelope.tolist(),child=child)


def replay(teach,extra,incoming,judge):
    state = begin(teach,extra)
    for source,deltas in incoming:
        raw = g.encode(state)
        state = advance(json.loads(raw),g.sha256(raw).hexdigest(),teach,extra,source,deltas,judge)
        yield state
        if state['child'] is None:
            break
