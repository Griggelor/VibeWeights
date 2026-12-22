"""Scoped, independently retractable transformation hypotheses."""
import numpy as np

LAWS = ('translation', 'scale')
DIRECTION = np.array([1., 1., 1., 0., 0., 1., 1.])


def transform(x, law, magnitude=None):
    z = np.asarray(x, dtype=float).copy()
    if law == 'translation':
        z += (5 if magnitude is None else magnitude) * DIRECTION
    elif law == 'scale':
        z[:, [0, 1, 2, 4, 5, 6]] *= (2 if magnitude is None else magnitude)
    else:
        raise ValueError(law)
    return z


def features(x, accepted):
    """Canonical coordinates: scale first, then remove common location."""
    z = np.asarray(x, dtype=float).copy()
    if 'scale' in accepted:
        size = z[:, 4].copy()
        if np.any(size <= 0):
            raise ValueError('positive size required')
        z[:, [0, 1, 2, 4, 5, 6]] /= size[:, None]
    if 'translation' in accepted:
        z[:, [0, 1, 2, 5, 6]] -= z[:, [0]]
    return z


def retract(journal):
    """Evidence applies only to its named world and transformation."""
    scopes = {(world, law) for world, law, _, _ in journal}
    return {scope: all(a == b for w, l, a, b in journal if (w, l) == scope)
            for scope in scopes}
