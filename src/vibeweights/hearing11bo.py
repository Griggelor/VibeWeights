"""Cross-fit a specialist threshold using only unlabelled reserve features."""
import numpy as np

from .expert11bn import Specialist, boundary


def reserve_threshold(new, reserve):
    """Reuse the five contiguous folds of an already shuffled BN reserve.

    Each old recording is scored once by a gate fitted without its fold.
    The admission gate corresponds to the last holdout. This statistic is
    empirical, not a generalization bound for the deployed gate.
    """
    new, reserve = np.asarray(new), np.asarray(reserve)
    if new.shape != (200, 480) or reserve.shape != (250, 480):
        raise ValueError("expected 200 new and 250 old recordings")
    high = 0.0
    folds = np.split(reserve, 5)
    with np.errstate(over="raise", invalid="raise"):
        for i, check in enumerate(folds):
            gate = boundary(new, np.vstack(folds[:i] + folds[i+1:]))
            scores = np.einsum("ij,j->i", check.astype(float), gate[:-1]) + gate[-1]
            if not np.isfinite(scores).all():
                raise ValueError("nonfinite reserve scores")
            high = max(high, float(scores.max()))
    return high


def shifted(head, threshold):
    """Compile the stricter decision into a normal VWE1 expert."""
    if not np.isfinite(threshold) or threshold < 0:
        raise ValueError("expected a finite nonnegative threshold")
    gate = head.gate.copy()
    with np.errstate(over="raise", invalid="raise"):
        gate[-1] -= threshold
    return Specialist(head.base, head.expert, gate)


def extract(population, key):
    """Detach one deployed head with its base as a standalone VWE1 record."""
    try:
        member = population._heads[key]
    except KeyError as exc:
        raise ValueError("unknown specialist") from exc
    return member.encode()
