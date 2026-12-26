"""Experimental readout stabilization after a bounded supervised update."""
import numpy as np

from .sensor11bm import Sensor


def retain(ear, candidate, reserve):
    """Penalize changes of logits on old sounds, weighted by prior uncertainty."""
    if reserve.shape != (250, 480):
        raise ValueError("expected 250 held-out sounds")
    a, b, head, bias = ear.weights
    c, d, new_head, new_bias = candidate.weights
    if (not np.array_equal(a, c) or not np.array_equal(b, d)
            or head.shape != new_head.shape or bias.shape != new_bias.shape
            or not np.isfinite(new_head).all() or not np.isfinite(new_bias).all()):
        raise ValueError("incompatible readout")
    p = ear.scores(reserve).astype(float)
    if candidate is ear:
        return ear
    p /= p.sum(axis=1, keepdims=True)
    weight = np.maximum(0., 1 - (p*p).sum(axis=1))
    hidden = np.tanh(reserve.astype(np.float32) @ a + b)
    x = np.column_stack((hidden, np.ones(len(hidden))))
    gram = x.T @ (weight[:, None] * x)
    scale = np.trace(gram)/len(gram)
    if scale == 0:
        return candidate
    start = np.vstack((head, bias)).astype(float)
    delta = np.vstack((new_head, new_bias)) - start
    update = np.linalg.solve(np.eye(len(gram)) + gram/scale, delta)
    with np.errstate(over="raise", invalid="raise"):
        result = (start + update).astype(np.float32)
    result.flags.writeable = False
    return Sensor((a, b, result[:-1], result[-1]))
