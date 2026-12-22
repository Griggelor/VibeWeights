"""Anonymous one-feature proposals with a held-out choice before full refitting."""
import numpy as np
from .neural11q import Network
from .school10 import require


def designs(signs, new, cross):
    signs = np.asarray(signs, float)
    new = np.asarray(new, float)
    require(signs.ndim == 2 and np.isin(signs, [-1., 1.]).all() and
            new.shape == (len(signs), 2) and np.isfinite(new).all(), 'bad proposal input')
    f = signs.T[:, :, None]
    z = np.broadcast_to(new, (len(f), len(new), 2))
    parts = [f, z, np.ones_like(f)]
    if cross:
        parts.append(f*z)
    return np.concatenate(parts, axis=2)


def solve(x, y, steps=8, start=None):
    """Vectorized Newton updates, one independent logistic fit per candidate."""
    require(y.shape == (x.shape[1],) and np.isin(y, [0, 1]).all(), 'bad confirmations')
    w = np.zeros((len(x), x.shape[2], 1)) if start is None else np.asarray(start, float).copy()
    require(w.shape == (len(x), x.shape[2], 1) and np.isfinite(w).all(), 'bad state')
    t = x.transpose(0, 2, 1)
    for _ in range(steps):
        p = Network._sigmoid(x @ w)
        h = t @ (x*(p*(1-p))) + .5*np.eye(x.shape[-1])
        w += np.linalg.solve(h, t @ (y[None, :, None]-p)-.5*w)
    return w


def choose(x, y, split):
    require(0 < split < len(y) == x.shape[1], 'bad validation window')
    w = solve(x[:, :split], y[:split])
    p = Network._sigmoid(x[:, split:] @ w)[:, :, 0]
    losses = ((p-y[None, split:])**2).mean(axis=1)
    return int(np.argmin(losses.round(12)))
