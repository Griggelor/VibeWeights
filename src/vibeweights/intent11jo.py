"""Align anonymous teacher rows by evidence in the student's own local directions."""
import numpy as np


def unit(rows):
    if type(rows) is not np.ndarray or rows.ndim!=2 or rows.dtype.kind!='i' or not rows.size:
        raise ValueError('expected integer directions')
    norms = np.linalg.norm(rows,axis=1,keepdims=True)
    return np.rint(32768*rows.astype(float)/np.where(norms==0,1,norms)).astype(np.int64)


def lookup(own,donor):
    """Match only reciprocal unique maxima before filling vacant declared positions."""
    if (type(own) is not np.ndarray or type(donor) is not np.ndarray or own.ndim!=2
            or own.shape!=donor.shape or not own.size or own.dtype.kind!='i' or donor.dtype.kind!='i'
            or min(own.min(),donor.min())< -32768 or max(own.max(),donor.max())>32768
            or own.shape[1]*32768**2>=2**53):
        raise ValueError('incompatible directions')
    scores = own.astype(float) @ donor.astype(float).T
    free = scores.argmax(axis=1)
    left = scores==scores.max(axis=1,keepdims=True)
    right = scores==scores.max(axis=0,keepdims=True)
    valid = left & right & (left.sum(axis=1)[:,None]==1) & (right.sum(axis=0)==1)
    n = len(own)
    i,j = np.nonzero(valid)
    match = np.full(n,-1,dtype=np.int64)
    match[i] = j
    strict = np.where(match==np.arange(n),match,-1)
    vacancies = np.flatnonzero((match<0)&~np.isin(np.arange(n),j))
    match[vacancies] = vacancies
    greedy = np.full(n,-1,dtype=np.int64)
    used = set()
    for pos in np.argsort(-scores.ravel(),kind='stable'):
        a,b = divmod(int(pos),n)
        if greedy[a]<0 and b not in used:
            greedy[a] = b
            used.add(b)
    return dict(mutual=match, strict=strict, best=free, greedy=greedy)


def fuse(own,donors,maps):
    """One contribution per source and target. Missing directions contribute zero."""
    if (type(own) is not np.ndarray or own.ndim!=2 or not own.size or own.dtype.kind!='i'
            or own.min()< -32768 or own.max()>32768 or len(donors)!=len(maps)):
        raise ValueError('invalid assignment')
    total = own.astype(np.int64)
    for bank,indices in zip(donors,maps,strict=True):
        if (type(bank) is not np.ndarray or bank.shape!=own.shape or bank.dtype.kind!='i'
                or bank.min()< -32768 or bank.max()>32768 or type(indices) is not np.ndarray
                or indices.shape!=(len(own),) or indices.dtype.kind!='i'
                or indices.min()< -1 or indices.max()>=len(own)):
            raise ValueError('bad source or index')
        take = indices>=0
        total[take] += bank[indices[take]]
    return unit(total) if donors else total


def ridge(samples):
    """One-hot local comparison, in sample or feature space depending on size."""
    if (type(samples) is not np.ndarray or samples.ndim!=3 or not samples.size
            or samples.dtype.kind!='i'):
        raise ValueError('expected class batches')
    c,n,d = samples.shape
    x = samples.reshape(c*n,d).astype(float)
    y = np.eye(c).repeat(n,axis=0)
    penalty = np.sum(x*x)/len(x)
    if not penalty>0:
        raise ValueError('empty training data')
    if len(x)<d:
        w = x.T@np.linalg.solve(x@x.T+penalty*np.eye(len(x)),y)
    else:
        w = np.linalg.solve(x.T@x+penalty*np.eye(d),x.T@y)
    return np.rint(w.T*10**9).astype(np.int64)
