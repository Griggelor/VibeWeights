"""Private post-training change to a linear decoder. Rows are input vectors."""
import numpy as np
from .dream11as import twostep, reverse
from .experience11as import softmax


def moment(x, width):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != width or not np.isfinite(x).all():
        raise ValueError('invalid calibration matrix')
    gram = x.T@x
    energy = np.trace(gram)
    if not 0 < energy < np.inf:
        raise ValueError('no usable probe energy')
    return gram/energy


def filter_change(delta, new, old, mu=1.):
    """Eq. 2 of arXiv:2612.31817v2, transposed for x @ decoder."""
    delta = np.asarray(delta, dtype=np.float64)
    if delta.ndim != 2 or not delta.size or not np.isfinite(delta).all():
        raise ValueError('invalid update')
    if not np.isfinite(mu) or mu < 0:
        raise ValueError('invalid trade-off')
    d = len(delta)
    c = moment(new, d)+np.eye(d)*(.1/d)
    g = moment(old, d)
    if mu == 0:
        return delta.copy()
    m = c+mu*g
    lower = np.linalg.cholesky((m+m.T)*.5)
    return np.linalg.solve(lower.T, np.linalg.solve(lower, c@delta))


def practice(pool, source, start, steps, mode):
    """Fixed batch per step. Only new latents and the decoder receive gradients."""
    n = len(source)-start
    if mode not in ('raw', 'slow', 'cycle', 'anchor', 'pause', 'swap') or n < 6 or n % 6 or start < n:
        raise ValueError('invalid course')
    if not np.all(source.max(-1) >= .9):
        raise ValueError('requires complete confirmed tables')
    y = np.eye(4)[source.argmax(-1)]
    dreams = twostep(source[:start])
    z, w = pool.latent[start:], pool.decoder
    m = [np.zeros_like(z), np.zeros_like(w)]
    v = [np.zeros_like(z), np.zeros_like(w)]
    count = n//3 if mode in ('cycle', 'anchor', 'pause', 'swap') else 0
    for t in range(1, steps+1):
        fresh = start+(np.arange(n-count)+(t-1)*(n-count)) % n
        old = (np.arange(count)+(t-1)*count) % start
        ids = np.r_[fresh, old]
        x = pool.latent[ids]
        p = softmax((x@w).reshape(-1, 2, 4, 4))
        grad = p-y[ids]
        if mode in ('anchor', 'pause', 'swap'):
            # Across all revisits of a world alternate its two teacher types.
            k = count//2
            j = n-count
            if ((t-1)*count//start) % 2:
                j += k
            sl = slice(j, j+k)
            q, target = twostep(p[sl]), dreams[ids[sl]]
            if mode == 'swap':
                target = np.roll(target, 1, axis=0)
            ranks = np.argsort(np.argsort(-((q-target)**2).sum(-1).reshape(k, -1),
                                           kind='stable'), axis=1)
            mask = ranks.reshape(q.shape[:-1]) < 8
            g = reverse(p[sl], -target/np.maximum(q, 1.e-12)*mask[..., None])
            grad[sl] = p[sl]*(g-(g*p[sl]).sum(-1, keepdims=True))
            if mode == 'pause':
                grad[sl] = 0.
        error = grad.reshape(n, 32)
        dz = np.zeros_like(z)
        dz[fresh-start] = error[:len(fresh)]@w.T
        for i, (a, diff) in enumerate(((z, dz), (w, x.T@error))):
            m[i] = .9*m[i]+.1*diff
            v[i] = .999*v[i]+.001*diff**2
            rate = .0035 if i == 1 and mode == 'slow' else .035
            a -= rate*(m[i]/(1-.9**t))/(np.sqrt(v[i]/(1-.999**t))+1.e-8)
    return (n-(count//2 if mode == 'pause' else 0))*steps*8
