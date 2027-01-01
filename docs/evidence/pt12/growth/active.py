"""Exploratory active learner. Its caller owns all labels."""
from functools import lru_cache

import numpy as np
from vibeweights import growth12 as g


@lru_cache(maxsize=64)
def library(teach,extra):
    g._points(teach+extra)
    weights,votes,_ = g._basis(teach+extra)
    # Give equal initial probability to each complexity band.
    complexity = np.count_nonzero(weights,axis=1)
    prior = 1/np.bincount(complexity)[complexity]
    return weights,votes,prior


def hints(teach,streams,directed=False):
    _,_,contrast = g._basis(teach)
    if not streams:
        return np.zeros(len(contrast))
    data = np.asarray(streams,dtype=float)
    if data.shape!=(len(streams),len(teach)) or not np.isfinite(data).all():
        raise ValueError('bad host data')
    centered = data-data.mean(axis=1,keepdims=True)
    # BLAS may select a different reduction order across CPUs. These floats
    # survive in JSON across lessons, so accumulate in fixed column order.
    normalized = centered/np.maximum(np.linalg.norm(centered,axis=1,keepdims=True),1e-12)
    evidence = np.zeros((len(contrast),len(data)))
    for j in range(len(teach)):
        evidence += contrast[:,j,None]*normalized[None,:,j]
    # Symmetric pair: the host may prefer the wrong token for both alternatives.
    if not directed:
        evidence = np.abs(evidence)
    return np.max(evidence,axis=1)


def learn(teach,extra,streams,oracle,*,fixed=False,directed=False,budget=8):
    teach,extra = tuple(teach),tuple(extra)
    keys = teach+extra
    if type(budget) is not int or budget<0 or budget>len(extra):
        raise ValueError('bad question budget')
    weights,votes,prior = library(teach,extra)
    support = hints(teach,streams,directed)
    # The likelihood factor at correlation 1 is 256. At 0 it is 1.
    priority = np.log2(prior)+8*support**2 if not directed else np.log2(prior)+8*support
    live = np.arange(len(weights))
    available = list(range(len(teach),len(keys))) if fixed else list(range(len(keys)))
    trace = []
    examined = 0

    def winner():
        if not len(live):
            return None
        w = weights[live[np.round(priority[live],9).argmax()]]
        n = 21 if any(w[6:-1]) else 6
        return dict(kind='linear' if n==6 else 'hidden',bias=w[-1],weights=w[:n])

    start = winner()
    while len(live)>1 and available and len(trace)<budget:
        if fixed:
            j = available[0]
        else:
            mass = np.exp2(priority[live])
            imbalance = abs(mass@votes[np.ix_(live,available)])/mass.sum()
            examined += len(live)*len(available)
            if np.all(imbalance>=1-1e-12):
                break
            j = available[int(np.round(imbalance,10).argmin())]
        available.remove(j)
        y = oracle(keys[j])
        if type(y) is not int or y not in (0,1):
            raise ValueError('need an independent bit')
        live = live[votes[live,j]==2*y-1]
        trace.append(dict(x=keys[j],answer=y,remaining=len(live),head=winner()))
    return dict(initial=start,trace=trace,examined=examined,head=winner())
