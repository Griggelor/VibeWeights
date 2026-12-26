"""Experimental AY readout alignment. Never changes the VWH1 import contract."""
import numpy as np

from .expert11bn import Specialist
from .sensor11bm import Sensor


def reorder(sensor, permutation, signs):
    """Apply a function-preserving symmetry of a tanh network."""
    a, b, w, d = sensor.weights
    p, s = np.asarray(permutation), np.asarray(signs)
    if (p.dtype.kind not in "iu" or not np.array_equal(np.sort(p), np.arange(len(b)))
            or s.shape != b.shape or not np.isin(s, [-1, 1]).all()):
        raise ValueError("invalid signed permutation")
    s = s.astype(np.float32)
    return Sensor((a[:, p] * s, b[p] * s, w[p] * s[:, None], d))


def correspondence(x, y):
    """One-to-one signed match from centered hidden activities, strongest first."""
    if (x.ndim != 2 or x.shape != y.shape or min(x.shape) < 2
            or not np.isfinite(x).all() or not np.isfinite(y).all()):
        raise ValueError("incompatible activities")
    x, y = x - x.mean(0), y - y.mean(0)
    scale = np.outer(np.linalg.norm(x, axis=0), np.linalg.norm(y, axis=0))
    if np.any(scale == 0):
        raise ValueError("unidentifiable constant unit")
    corr = (x.T @ y) / scale
    remaining = np.abs(corr)
    mapping = np.zeros_like(corr)
    for _ in range(len(mapping)):
        i, j = np.unravel_index(remaining.argmax(), remaining.shape)
        if remaining[i, j] <= 0:
            raise ValueError("unidentifiable correspondence")
        mapping[i, j] = np.sign(corr[i, j])
        remaining[i] = -1
        remaining[:, j] = -1
    return mapping


def align(base, source, anchors, method):
    """Compile the donor's readout change into one new receiver-native expert."""
    anchors = np.asarray(anchors)
    if (anchors.shape != (48, 480) or anchors.dtype.kind not in "iuf"
            or not np.isfinite(anchors).all() or len(np.unique(anchors, axis=0)) < 48):
        raise ValueError("expected 48 distinct finite AY anchors")

    def hidden(sensor):
        a, b = sensor.weights[:2]
        return np.tanh(anchors.astype(float) @ a + b)

    x, y = hidden(base), hidden(source.base)
    if method == "ridge":
        # Regularized least squares for the linear hidden-to-hidden map.
        gram = x.T @ x
        mapping = np.linalg.solve(gram + np.eye(len(gram)) * (np.trace(gram) / len(gram)),
                                  x.T @ y)
    elif method in ("matched", "swapped"):
        mapping = correspondence(x, y)
        if method == "swapped":
            mapping = np.roll(mapping, 1, axis=0)
    else:
        raise ValueError("unknown alignment")
    w, d = base.weights[2:]
    u, v = source.base.weights[2:]
    trained, bias = source.expert.weights[2:]
    expert = Sensor((*base.weights[:2], w + (mapping @ (trained - u)).astype(np.float32),
                     d + (bias - v)))
    return Specialist(base, expert, source.gate), mapping
