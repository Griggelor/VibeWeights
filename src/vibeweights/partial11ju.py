"""Partial transfer without knowing which labels the two schools share."""
import numpy as np

from .assignment11js import optimal,apply
from .intent11jo import unit,ridge


def products(left,right):
    if (type(left) is not np.ndarray or type(right) is not np.ndarray or left.ndim!=2
            or left.shape!=right.shape or left.dtype.kind!='i' or right.dtype.kind!='i'
            or len(left)<2 or not left.size or left.shape[1]*32768**2>=2**53
            or min(left.min(),right.min())< -32768 or max(left.max(),right.max())>32768):
        raise ValueError('incompatible normalized directions')
    return (left.astype(float) @ right.astype(float).T).astype(np.int64)


def threshold(left,right):
    """Balance correct pairings against the strongest impostor for each local lesson."""
    matrix = products(left,right)
    positives = np.tile(matrix.diagonal(),2)
    np.fill_diagonal(matrix,np.iinfo(np.int64).min)
    negatives = np.concatenate((matrix.max(axis=1),matrix.max(axis=0)))
    options = np.unique(np.concatenate((positives,negatives))).tolist()
    return max([options[0]-1,*options],
               key=lambda t:(int((positives>t).sum()+(negatives<=t).sum()),t))


def calibrate(samples):
    if type(samples) is not np.ndarray or samples.ndim!=3 or samples.shape[1]<2 or samples.shape[1]%2:
        raise ValueError('expected paired lessons')
    return threshold(*(unit(ridge(block)) for block in np.split(samples,2,axis=1)))


def links(own,received,cutoff):
    if type(cutoff) is not int or abs(cutoff)>2**48:
        raise ValueError('unbound cutoff')
    scores = products(own,received)
    usable = received.any(axis=1)
    n = len(scores)
    # Complete a maximum partial matching with arbitrary zero-benefit edges.
    # Dropping those edges leaves exactly its positive-weight part.
    def solve(t):
        values = scores if t is None else np.maximum(0,scores-t)
        if t is not None:
            values[:,~usable] = 0
        best = optimal(np.eye(n,dtype=np.int64),values.T)
        keep = usable[best]
        if t is not None:
            keep &= values[np.arange(n),best]>0
        return np.where(keep,best,-1)
    row = scores==scores.max(axis=1,keepdims=True)
    col = scores==scores.max(axis=0,keepdims=True)
    accepted = row & col & (row.sum(axis=1,keepdims=True)==1) & (col.sum(axis=0)==1) & usable
    mutual = np.where(accepted.any(axis=1),accepted.argmax(axis=1),-1)
    full = solve(None)
    late = np.where((full>=0)&(scores[np.arange(n),full]>cutoff),full,-1)
    return dict(learned=solve(cutoff),zero=solve(0),tenth=solve(107374182),
                fifth=solve(214748364),full=full,late=late,mutual=mutual)


def combine(own,received,mappings):
    total = apply(own,received,mappings)
    for rows,slots in zip(received,mappings,strict=True):
        if not rows[slots[slots>=0]].any(axis=1).all():
            raise ValueError('missing direction cannot be assigned')
    if mappings:
        active = np.any(np.stack(mappings)>=0,axis=0)
        if active.any():
            total[active] = unit(total[active])
    return total
