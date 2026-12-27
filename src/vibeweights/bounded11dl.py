"""Nine signed exceptions with outward bounds for one changed teaching label."""
from math import fsum

import numpy as np

from .sparse11dl import _step, choose


ROW = np.dtype([('score', '<f8'), ('ids', 'u1', 9), ('values', 'u1', 9),
                ('scale', '<f2'), ('lo', '<f2'), ('hi', '<f2')])


def validate(rows):
    if (not isinstance(rows, np.ndarray) or rows.ndim != 1 or rows.dtype != ROW or not len(rows)
            or not np.isfinite(rows['score']).all() or not np.isfinite(rows['scale']).all()
            or np.any(np.diff(np.sort(rows['ids'] & 127, axis=1), axis=1) == 0)
            or not np.all((rows['lo'] <= 0) & (rows['lo'] >= -rows['scale']))
            or not np.all((rows['hi'] >= 0) & (rows['hi'] <= rows['scale']))
            or np.any((rows['scale'] == 0) & ((rows['score'] != 0) | rows['values'].any(axis=1)))):
        raise ValueError('invalid bounded sensitivity rows')


def _ceil16(x):
    with np.errstate(under='ignore'):
        y = x.astype('<f2')
    small = y < x
    y[small] = _step(y[small], np.inf)
    return y


def encode(parts):
    if (not isinstance(parts, np.ndarray) or parts.dtype != np.float64 or parts.ndim != 2
            or not len(parts) or parts.shape[1] != 128 or not np.isfinite(parts).all()
            or np.any(np.abs(parts) > 32752.)):
        raise ValueError('expected finite FP64 contributions fitting the FP16 change range')
    delta = -2 * parts
    ids = np.argsort(-np.abs(delta), axis=1, kind='stable')[:, :9]
    index = np.arange(len(parts))[:, None], ids
    selected = delta[index]
    out = np.empty(len(parts), dtype=ROW)
    out['score'] = parts.sum(axis=1)
    out['ids'] = ids + 128*(selected < 0)
    x = np.abs(selected)
    out['scale'] = _ceil16(x[:, 0])
    scale = out['scale'].astype(float)[:, None]
    # FastTwoSum for 256*x - x. Where 255*x rounds onto a bin boundary,
    # its residual distinguishes a true boundary from the preceding bin.
    product = 255*x
    residual = (256*x - product) - x
    with np.errstate(under='ignore'):
        codes = np.floor(product / np.where(scale == 0, 1., scale))
    edge = codes * scale
    codes -= (edge > product) | ((edge == product) & (residual < 0))
    out['values'] = codes
    delta[index] = 0.
    out['lo'] = -_ceil16(-delta.min(axis=1))
    out['hi'] = _ceil16(delta.max(axis=1))
    validate(out)
    return out


def decode(rows):
    """Accumulate signed bin endpoints with common denominator 255 before division."""
    validate(rows)
    index = np.arange(len(rows))[:, None], rows['ids'] & 127
    negative = rows['ids'] >= 128
    start = rows['values'].astype(float)
    stop = np.minimum(start+1, 255)
    bounds = []
    for field, codes, direction in (('lo', np.where(negative, -stop, start), -np.inf),
                                    ('hi', np.where(negative, -start, stop), np.inf)):
        values = np.broadcast_to(rows[field][:, None], (len(rows), 128)).astype(float)*255
        values[index] = codes*rows['scale'][:, None]
        # Each numerator is a multiple of 2**-24 below 2**24 in magnitude.
        # Thus a sum of <=32 terms is exact. Enclose longer rounded sums first.
        if len(rows) <= 32:
            total = values.sum(axis=0)
        else:
            total = np.array([fsum(col) for col in values.T])
            np.nextafter(total, direction, out=total, where=total != 0.)
        avg = total / (255*len(rows))
        bounds.append(np.nextafter(avg, direction, out=avg, where=avg != 0.))
    score = float(rows['score'].mean(dtype=np.float64))
    if not np.isfinite(score):
        raise ValueError('nonfinite mean score')
    return score, bounds[0], bounds[1]
