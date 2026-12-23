"""Reversible compression and validation of alternate language memories."""
import numpy as np
from .ground11av import basis,good
from .transfer11ax import Lexicon,decode


def simplify(w,pool,budget=64):
    """Prefer a common small denominator only when the old path agrees on every example."""
    x=basis(pool)
    base=x@w.T
    result=w.copy()
    selected=np.zeros(len(w),int)
    for d in range(1,budget+1):
        ids=np.flatnonzero(selected==0)
        if not len(ids):
            break
        approx=np.rint(w[ids]*d)/d
        same=good(x@approx.T,base[:,ids]).all(0)
        result[ids[same]]=approx[same]
        selected[ids[same]]=d
    return result,selected


def validate(cues,notes,width,seed):
    """Decide whether old answers should vote on new wording using retained training cues."""
    keys=list(cues)
    counts=np.zeros(2,dtype=int)
    for ix in np.array_split(np.random.default_rng(seed).permutation(len(keys)),6):
        queries=[keys[j] for j in ix]
        target=np.array([cues[k] for k in queries])
        train={k:v for k,v in cues.items() if k not in queries}
        for j,extra in enumerate(({},notes)):
            p=Lexicon({**train,**extra},width).predict(queries)
            counts[j]+=np.count_nonzero(decode(p)==target)
    return bool(counts[1]>counts[0]),counts
