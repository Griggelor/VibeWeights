"""Held-out prediction diagnostics and development-set amplitude calibration.

Each prediction corresponds to the target in the same row. Retrieval compares
that target with all targets in its activity group; ties are scored as misses.
The supplied mean must be computed from training data by the caller.
"""
import numpy as np


def _arrays(y, pred, mean):
    try:
        y = np.asarray(y, dtype=float)
        pred = np.asarray(pred, dtype=float)
        mean = np.asarray(mean, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError('vectors must be numeric') from exc
    if y.ndim != 2 or y.shape[1:] != (32,) or len(y) == 0:
        raise ValueError('y must have shape (N, 32) with N > 0')
    if pred.shape != y.shape or mean.shape != (32,):
        raise ValueError('pred must match y and mean must have shape (32,)')
    if not all(np.isfinite(a).all() for a in (y, pred, mean)):
        raise ValueError('vectors must be finite')
    return y, pred, mean


def assess(y, pred, mean, groups):
    """Return JSON-ready MSE, baseline, skill, retrieval and group metrics.

    ``hits`` contains ``count`` and ``total``. A hit requires the paired
    target to be strictly closer than every other target in the same group.
    Singleton groups therefore count as hits. ``skill`` is None when the
    baseline MSE is zero. Group keys are decimal strings for JSON portability.
    """
    y, pred, mean = _arrays(y, pred, mean)
    groups = np.asarray(groups)
    if groups.shape != (len(y),) or groups.dtype.kind not in 'iu':
        raise ValueError('groups must be N integer activity IDs')
    with np.errstate(over='ignore', invalid='ignore'):
        errors = np.mean((y - pred) ** 2, axis=1)
        nulls = np.mean((y - mean) ** 2, axis=1)
    if not np.isfinite(errors).all() or not np.isfinite(nulls).all():
        raise ValueError('inputs produce non-finite squared errors')
    mse, null = float(errors.mean()), float(nulls.mean())
    if not np.isfinite(mse) or not np.isfinite(null):
        raise ValueError('inputs produce non-finite aggregate errors')
    per_group, hits = {}, 0
    for group in np.unique(groups):
        idx = np.flatnonzero(groups == group)
        per_group[str(int(group))] = {'mse': float(errors[idx].mean()),
                                     'null': float(nulls[idx].mean())}
        # Compute row by row to avoid allocating a group-size squared matrix.
        for i in idx:
            with np.errstate(over='ignore', invalid='ignore'):
                distance = np.sum((y[idx] - pred[i]) ** 2, axis=1)
            if not np.isfinite(distance).all():
                raise ValueError('inputs produce non-finite distances')
            own = np.flatnonzero(idx == i)[0]
            if np.all(distance[own] < np.delete(distance, own)):
                hits += 1
    with np.errstate(over='ignore', invalid='ignore'):
        skill = float(1.0 - np.float64(mse) / null) if null else None
    if skill is not None and not np.isfinite(skill):
        skill = None
    return {'mse': mse, 'null': null,
            'skill': skill,
            'hits': {'count': hits, 'total': len(y)}, 'groups': per_group}


def scale(ytrain, predtrain, mean):
    """Fit nonnegative amplitude for mean + amplitude * (predtrain - mean).

    Fit only on training or development examples, never the evaluated test
    examples. Returns zero when every prediction equals the training mean.
    """
    ytrain, predtrain, mean = _arrays(ytrain, predtrain, mean)
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        direction = predtrain - mean
        numerator = np.sum(direction * (ytrain - mean))
        denominator = np.sum(direction * direction)
        result = max(0.0, float(numerator / denominator)) if denominator else 0.0
    if not np.isfinite(numerator) or not np.isfinite(denominator) or not np.isfinite(result):
        raise ValueError('inputs produce non-finite calibration')
    return result
