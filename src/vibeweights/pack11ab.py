"""Reversible storage experiment for private input matrices, not the parent."""
from copy import deepcopy
import numpy as np
from .development11ab import size
from .school10 import require


def store(paths, bits):
    require(bits in (4, 8), 'unsupported precision')
    result = deepcopy(paths)
    bound = (1 << (bits-1))-1
    total = size(paths)
    for path in result:
        if 'model' not in path:
            continue
        model = path['model']
        w = np.asarray(model.pop('w'), float)
        require(w.ndim == 2 and np.isfinite(w).all(), 'malformed matrix')
        scale = np.maximum(abs(w).max(axis=0)/bound, 1.e-15)
        q = (np.rint(w/scale).astype(int).ravel()+bound).astype(np.uint8)
        if bits == 4:
            if len(q) % 2:
                q = np.append(q, np.uint8(0))
            q = q[::2] | (q[1::2] << 4)
        model['packed'] = [bits, w.shape[0], scale.tolist(), q.tobytes().hex()]
        total += scale.nbytes+q.nbytes+16-w.nbytes
    return result, total


def restore(paths):
    result = deepcopy(paths)
    for path in result:
        if 'model' not in path:
            continue
        model = path['model']
        bits, rows, scales, blob = model.pop('packed')
        scale = np.asarray(scales, float)
        q = np.frombuffer(bytes.fromhex(blob), np.uint8)
        n = len(scale)*rows
        require(bits in (4,8) and rows > 0 and n > 0 and len(q) == (n*bits+7)//8
                and np.isfinite(scale).all() and (scale > 0).all(), 'invalid packing')
        if bits == 4:
            q = np.column_stack((q & 15, q >> 4)).ravel()[:n]
        bound = (1 << (bits-1))-1
        require(q.max() <= 2*bound, 'invalid stored value')
        model['w'] = ((q.astype(float).reshape(rows,-1)-bound)*scale).tolist()
    return result


def propose(original, options, random_order, n=8):
    """Select high-risk probes before consulting any teacher."""
    risk = np.maximum.reduce([abs(p-original) for p in options])
    return dict(sensitive=np.argsort(-risk.round(12), kind='stable')[:n].tolist(),
                random=random_order[:n])


def release(original, options, labels, ids, confirm):
    """Accept the smallest proposal preserving all observed successes."""
    require(not set(ids).intersection(confirm) and len(ids) == len(set(ids)) and len(confirm),
            'overlapping confirmation')
    # Both predeclared panels are obtained once and reused by the alternatives.
    checks = {tuple(idx):labels(idx) for idx in (ids, confirm)}
    def retains(p, index):
        y = checks[tuple(index)]
        old = (original[index] >= .5) == y
        now = (p[index] >= .5) == y
        return not (old & ~now).any()
    first = [k for k, p in enumerate(options) if retains(p, ids)]
    selected = next((k for k in first if retains(options[k], confirm)), len(options))
    return (first[0] if first else len(options)), selected
