"""Experimental spectral allocation on private residuals with known coordinates."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Change:
    base: tuple
    axes: tuple
    value: np.ndarray


def _check(changes):
    if not changes:
        raise ValueError("no donors")
    first = changes[0]
    shape = first.value.shape
    if not first.base or len(shape) not in (1, 2) or min(shape) == 0:
        raise ValueError("missing provenance or dimensions")
    if len(first.axes) != len(shape) or any(
        len(labels) != d or len(set(labels)) != d
        for labels, d in zip(first.axes, shape, strict=True)
    ):
        raise ValueError("invalid axes")
    for item in changes:
        if item.base != first.base or item.axes != first.axes or item.value.shape != shape:
            raise ValueError("misaligned changes")
        if item.value.dtype != np.float64 or not np.isfinite(item.value).all():
            raise ValueError("expected finite float64")
    return [item.value for item in changes]


def _polar(matrix):
    left, values, right = np.linalg.svd(matrix, full_matrices=False)
    if values[-1] <= values[0] * max(matrix.shape) * np.finfo(float).eps:
        raise ValueError("dependent frame")
    return left @ right


def allocate(energy, method):
    """Fixed floor only for the largest donor or all tied maxima."""
    if not np.all(np.isfinite(energy) & (energy > 0)):
        raise ValueError("invalid energy")
    supply = energy / energy.sum()
    if method == "tsv":
        return supply
    if method == "uniform":
        return np.full_like(supply, 1 / len(energy))
    if method != "desa":
        raise ValueError("unknown allocation")
    biggest = energy == energy.max()
    plan = 1 / np.sqrt(energy)
    plan /= plan.sum()
    minimum = .88 * supply[biggest].sum()
    if plan[biggest].sum() < minimum:
        plan[biggest] = .88 * supply[biggest]
        plan[~biggest] *= (1 - minimum) / plan[~biggest].sum()
    return plan


@dataclass(frozen=True)
class Frame:
    left: np.ndarray
    right: np.ndarray
    singular: np.ndarray
    energy: np.ndarray
    scale: float

    def render(self, shares):
        shares = np.asarray(shares, dtype=float)
        if (shares.shape != self.energy.shape or not np.all(shares >= 0)
                or abs(shares.sum() - 1) > 1e-12):
            raise ValueError("invalid allocation")
        target = self.energy.sum() * shares
        diagonal = self.singular * np.sqrt(target / self.energy)[:, None]
        out = (self.left * diagonal.ravel()) @ self.right
        if not np.isclose(np.sum(out * out), self.energy.sum(), rtol=1e-10, atol=0):
            raise ValueError("energy not preserved")
        with np.errstate(over="raise", invalid="raise"):
            return out * self.scale


def frame(changes, compact=False):
    data = _check(changes)
    n = len(data)
    if data[0].ndim != 2 or min(data[0].shape) < n:
        raise ValueError("no spectral path")
    limit = min(data[0].shape) // n
    scale = max(float(np.max(np.abs(w))) for w in data)
    if not scale:
        raise ValueError("zero change")
    # Resolve each change in float64. Reject ill-scaled allocations explicitly.
    factors = [np.linalg.svd(w / scale, full_matrices=False) for w in data]
    ranks = [int(np.sum(s > s[0] * max(data[0].shape) * np.finfo(float).eps))
             for _, s, _ in factors]
    if min(ranks) == 0:
        raise ValueError("zero change")
    if compact and len(set(ranks)) != 1:
        raise ValueError("unequal ranks")
    k = min(limit, min(ranks)) if compact else limit
    singular = np.stack([s[:k] for _, s, _ in factors])
    energy = np.sum(singular**2, axis=1)
    if energy.min() < 1e-24 * energy.max():
        raise ValueError("unreliable energy ratio")
    # Permuting the paired columns and adjoining literal zeros leave the
    # mathematical thin polar product unchanged. No arbitrary null completion.
    u = _polar(np.hstack([left[:, :k] for left, _, _ in factors]))
    v = _polar(np.vstack([right[:k] for _, _, right in factors]))
    return Frame(u, v, singular, energy, scale)


def merge(changes, method, compact=False):
    data = _check(changes)
    if method not in ("mean", "tsv", "uniform", "desa"):
        raise ValueError("unknown allocation")
    if method == "mean" or data[0].ndim == 1 or min(data[0].shape) < len(data):
        reason = "mean" if method == "mean" else ("vector" if data[0].ndim == 1 else "dimension")
        with np.errstate(over="raise", invalid="raise"):
            return sum(w / len(data) for w in data), dict(path=reason, spectral=0)
    shared = frame(changes, compact)
    shares = allocate(shared.energy, method)
    result = shared.render(shares)
    return result, dict(path=method, spectral=len(data), k=shared.singular.shape[1],
                        shares=shares.round(8).tolist())
