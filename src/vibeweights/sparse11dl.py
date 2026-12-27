"""Conservative single-label changes with six per-token exceptions."""
from math import fsum, nextafter

import numpy as np


ROW = np.dtype([('score', '<f8'), ('ids', 'u1', 6), ('values', '<f2', 6),
                ('lo', '<f2'), ('hi', '<f2')])
_EPS = 1e-9
_MAX = np.finfo(np.float16).max


def validate(rows):
    if (not isinstance(rows, np.ndarray) or rows.dtype != ROW or rows.ndim != 1
            or not len(rows) or not np.isfinite(rows['score']).all()
            or np.any(rows['ids'] >= 128)
            or np.any(np.diff(np.sort(rows['ids'], axis=1), axis=1) == 0)
            or not np.all(np.abs(rows['values']) < _MAX)
            or not np.isfinite(rows['lo']).all() or not np.isfinite(rows['hi']).all()
            or np.any(rows['lo'] > 0) or np.any(rows['hi'] < 0)):
        raise ValueError('invalid sparse sensitivity rows')


def _step(values, direction):
    with np.errstate(under='ignore'):
        return np.nextafter(values, np.float16(direction))


def encode(parts):
    """Retain the six largest absolute deltas, breaking ties by lesson number."""
    if (not isinstance(parts, np.ndarray) or parts.dtype != np.float64 or parts.ndim != 2
            or not len(parts) or parts.shape[1] != 128 or not np.isfinite(parts).all()
            or np.any(np.abs(parts) > float(_MAX)/2)):
        raise ValueError('expected finite FP64 contributions fitting the FP16 change range')
    delta = -2 * parts
    ids = np.argsort(-np.abs(delta), axis=1, kind='stable')[:, :6]
    out = np.empty(len(parts), dtype=ROW)
    out['score'] = parts.sum(axis=1)
    out['ids'] = ids
    index = np.arange(len(parts))[:, None], ids
    with np.errstate(under='ignore'):
        out['values'] = delta[index]
        delta[index] = 0.  # include the unchanged world in the remaining bounds
        low, high = delta.min(axis=1), delta.max(axis=1)
        out['lo'], out['hi'] = low, high
    for field, exact, sign in (('lo', low, -1), ('hi', high, 1)):
        rounded = out[field]
        inward = rounded > exact if sign < 0 else rounded < exact
        rounded[inward] = _step(rounded[inward], sign*np.inf)
    validate(out)
    return out


def _mean(values, direction):
    # All finite binary16 numbers are integer multiples of 2**-24. Up to
    # 8192 such values sum exactly in binary64, even across the full range.
    if len(values) <= 8192:
        total = values.sum(axis=0, dtype=np.float64)
    else:
        total = np.array([fsum(col) for col in values.T])
    mean = total / len(values)
    return np.nextafter(mean, direction, out=mean, where=mean != 0.)


def decode(rows):
    """Average the bounds per lesson, counting every occurrence of each subtoken."""
    validate(rows)
    index = np.arange(len(rows))[:, None], rows['ids']
    bounds = []
    for field, direction in (('lo', -np.inf), ('hi', np.inf)):
        values = np.broadcast_to(rows[field][:, None], (len(rows), 128)).copy()
        values[index] = _step(rows['values'], direction)
        bounds.append(_mean(values, direction))
    score = float(rows['score'].mean(dtype=np.float64))
    if not np.isfinite(score):
        raise ValueError('nonfinite mean score')
    return score, bounds[0], bounds[1]


def choose(a, b):
    """Both words experience the same single label flip, or no flip at all."""
    for word in (a, b):
        if (type(word) is not tuple or len(word) != 3 or not isinstance(word[0], (float, np.floating))
                or not np.isfinite(word[0])
                or any(not isinstance(v, np.ndarray) or v.shape != (128,) or v.dtype != np.float64
                       or not np.isfinite(v).all() for v in word[1:])
                or np.any(word[1] > word[2])):
            raise ValueError('invalid word bounds')
    gap = float(a[0])-float(b[0])
    low = min(0., float(np.min(a[1]-b[2])))
    high = max(0., float(np.max(a[2]-b[1])))
    if not np.isfinite([gap, low, high]).all():
        raise ValueError('comparison overflow')
    # Sum the original scores with the outward-rounded worst change to avoid
    # magnifying an intermediate gap-rounding error in near cancellation.
    if gap > _EPS and fsum((a[0], -b[0], nextafter(low, -np.inf))) > _EPS:
        return 1
    if gap < -_EPS and fsum((a[0], -b[0], nextafter(high, np.inf))) < -_EPS:
        return -1
    return None
