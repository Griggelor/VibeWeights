"""One-to-one row correspondence and additive integer classifiers."""
import numpy as np


def optimal(left,right):
    """Shortest augmenting paths for negative similarity, with dual certificate."""
    if (type(left) is not np.ndarray or type(right) is not np.ndarray or left.ndim!=2
            or left.shape!=right.shape or not left.size or left.dtype.kind!='i'
            or right.dtype.kind!='i'):
        raise ValueError('incompatible assignment')
    def limit(a):
        return max(abs(int(a.min())),abs(int(a.max())))
    if limit(left)*limit(right)*left.shape[1]>=2**53:
        raise ArithmeticError('inexact comparison')
    cost = (left.astype(float) @ (-right.astype(float)).T).astype(np.int64).tolist()
    n = len(cost)
    # Slot zero is the tree root. Unmatched slots point to row zero.
    u,v,owner,via = ([0]*(n+1) for _ in range(4))
    for row in range(1,n+1):
        owner[0] = row
        node = 0
        used = [False]*(n+1)
        distance = [None]*(n+1)
        while owner[node]:
            used[node] = True
            i = owner[node]
            best = None
            for j in range(1,n+1):
                if used[j]:
                    continue
                gap = cost[i-1][j-1]-u[i]-v[j]
                if distance[j] is None or gap<distance[j]:
                    distance[j],via[j] = gap,node
                if best is None or distance[j]<distance[best]:
                    best = j
            step = distance[best]
            for j in range(n+1):
                if used[j]:
                    u[owner[j]] += step
                    v[j] -= step
                else:
                    distance[j] -= step
            node = best
        while node:
            owner[node] = owner[via[node]]
            node = via[node]
    result = np.empty(n,dtype=np.int64)
    for j,i in enumerate(owner[1:],1):
        result[i-1] = j-1
    if (sorted(owner[1:])!=list(range(1,n+1))
            or any(u[i+1]+v[j+1]>c for i,r in enumerate(cost) for j,c in enumerate(r))
            or sum(r[k] for r,k in zip(cost,result,strict=True))!=sum(u[1:])+sum(v[1:])):
        raise ArithmeticError('invalid assignment certificate')
    return result


def apply(local,offers,assignments):
    """Merge actual received rows, omitting unavailable matches."""
    if (type(local) is not np.ndarray or local.ndim!=2 or local.dtype.kind!='i'
            or not local.size or len(offers)!=len(assignments)):
        raise ValueError('invalid classifier')
    def check(a):
        if (type(a) is not np.ndarray or a.shape!=local.shape or a.dtype.kind!='i'
                or int(a.min())< -32768 or int(a.max())>32768):
            raise ValueError('invalid normalized rows')
    check(local)
    out = local.astype(np.int64)
    for offer,ids in zip(offers,assignments,strict=True):
        check(offer)
        if (type(ids) is not np.ndarray or ids.shape!=(len(out),) or ids.dtype.kind!='i'
                or ids.min()< -1 or ids.max()>=len(out)):
            raise ValueError('invalid slots')
        keep = ids>=0
        if len(set(ids[keep].tolist()))!=int(keep.sum()):
            raise ValueError('duplicate remote slot')
        out[keep] += offer[ids[keep]]
    return out


def statistics(x):
    """The costly aggregate comparator retains cross-feature products as well."""
    if (type(x) is not np.ndarray or x.ndim!=3 or not x.size or x.dtype.kind!='i'
            or int(x.min())<0 or int(x.max())>1024 or x.shape[0]*x.shape[1]*1024**2>=2**53):
        raise ValueError('invalid local observations')
    matrix = x.reshape(-1,x.shape[2]).astype(float)
    return len(matrix), (matrix.T@matrix).astype(np.int64), x.sum(axis=1,dtype=np.int64)


def pooled(parts):
    if type(parts) not in (tuple,list) or not parts:
        raise ValueError('empty pool')
    shape = None
    n = 0
    for part in parts:
        if type(part) is not tuple or len(part)!=3:
            raise ValueError('invalid summary')
        size,gram,targets = part
        if (type(size) is not int or size<=0 or type(gram) is not np.ndarray
                or type(targets) is not np.ndarray or gram.dtype!=np.int64 or targets.dtype!=np.int64
                or targets.ndim!=2 or not targets.size or size%len(targets)
                or gram.shape!=(targets.shape[1],)*2 or (shape is not None and shape!=targets.shape)):
            raise ValueError('incompatible statistics')
        n += size
        shape = targets.shape
        if (n*1024**2>=2**53 or int(gram.min())<0 or int(gram.max())>size*1024**2
                or int(targets.min())<0 or int(targets.max())>size//len(targets)*1024
                or not np.array_equal(gram,gram.T)):
            raise ValueError('outside feature bounds')
        # Necessary moment checks, not a proof that a third party used genuine inputs.
        diagonal = np.diag(gram)
        totals = targets.sum(axis=0)
        if np.any((diagonal<totals)|(diagonal>1024*totals)):
            raise ValueError('inconsistent aggregate moments')
        for start in range(0,len(gram),128):
            section = gram[start:start+128].astype(float)
            upper = diagonal[start:start+128,None].astype(float)*diagonal
            if np.any(section*section>upper):
                raise ValueError('impossible cross-product')
    gram = sum(p[1] for p in parts).astype(float)
    targets = sum(p[2] for p in parts)
    penalty = gram.trace()/n
    if not penalty>0:
        raise ValueError('empty energy')
    gram.flat[::len(gram)+1] += penalty
    return np.rint(10**9*np.linalg.solve(gram,targets.T).T).astype(np.int64)
