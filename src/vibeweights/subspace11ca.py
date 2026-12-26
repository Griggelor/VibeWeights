"""Estimate and edit a low-rank component before a hidden nonlinearity."""
from dataclasses import dataclass

import numpy as np


def _check(x, columns=None):
    if (not isinstance(x, np.ndarray) or x.ndim != 2 or not min(x.shape)
            or x.dtype.kind != 'f' or not np.isfinite(x).all()
            or (columns is not None and x.shape[1] != columns)):
        raise ValueError('invalid observations')


@dataclass(frozen=True)
class Directions:
    center: np.ndarray
    read: np.ndarray
    write: np.ndarray


def identify(objects, nuisance, rank=3, *, protect=True, random_seed=None):
    """Object rows differ only in identity. Nuisance rows are within-object changes."""
    _check(objects)
    _check(nuisance, objects.shape[1])
    if type(rank) is not int or not 0 < rank < min(objects.shape) or type(protect) is not bool:
        raise ValueError('invalid rank or policy')
    center = objects.mean(0)
    _, s, axes = np.linalg.svd(objects-center, full_matrices=False)
    if s[rank-1] <= s[0]*1e-10:
        raise ValueError('too few independent object contrasts')
    write = axes[:rank].T
    if random_seed is not None:
        raw = np.random.default_rng(random_seed).normal(size=write.shape)
        write = np.linalg.qr(raw)[0]
    read = write
    if protect:
        # Project the detector away from changes of task or explicit input.
        # The correction still acts in the ORIGINAL object subspace.
        _, s, axes = np.linalg.svd(nuisance, full_matrices=False)
        basis = axes[s > s[0]*1e-10].T
        residual = write - basis @ (basis.T @ write)
        if np.linalg.svd(residual, compute_uv=False)[-1] < 1e-6:
            raise ValueError('object and protected directions coincide')
        read = np.linalg.solve(write.T @ residual, residual.T).T
    return Directions(center, read, write)


def mapping(frame, source, target):
    """Fit the mapping only from an explicitly paired calibration set."""
    _check(source, len(frame.center))
    _check(target, len(frame.center))
    if source.shape != target.shape:
        raise ValueError('unpaired activations')
    x = (source-frame.center) @ frame.read
    y = (target-frame.center) @ frame.read
    matrix, _, rank, _ = np.linalg.lstsq(x, y, rcond=1e-10)
    if rank != x.shape[1]:
        raise ValueError('insufficient calibration')
    return matrix


def edit(weights, frame, transform=None):
    """Return a self-contained model. No labels, traces or extra branch at runtime."""
    a, b, w, d = weights
    _check(a, len(frame.center))
    r = frame.read.shape[1]
    if transform is None:
        transform = np.zeros((r, r))
    _check(transform, r)
    if transform.shape[0] != r:
        raise ValueError('wrong transform')
    delta = (transform - np.eye(r)) @ frame.write.T
    new_a = a + (a @ frame.read) @ delta
    new_b = b + ((b-frame.center) @ frame.read) @ delta
    if not np.isfinite(new_a).all() or not np.isfinite(new_b).all():
        raise ValueError('nonfinite intervention')
    return new_a, new_b, w.copy(), d.copy()
