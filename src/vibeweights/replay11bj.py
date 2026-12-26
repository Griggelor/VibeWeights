"""Small fixed-cost replay schedules on the projected BF1 readout."""
from dataclasses import dataclass

import numpy as np

from .retention11bf import probabilities


@dataclass(frozen=True)
class Setting:
    rank: int = 12
    rate: float = .25
    storage: str = "float64"
    arithmetic: str = "float64"

    def __post_init__(self):
        if type(self.rank) is not int or not 1 <= self.rank <= 50:
            raise ValueError("invalid rank")
        if not np.isfinite(self.rate) or self.rate <= 0:
            raise ValueError("invalid learning rate")
        if not {self.storage, self.arithmetic} <= {"float32", "float64"}:
            raise ValueError("invalid precision")


def update(factors, x, label, setting):
    """One BF1 step, with separately controlled storage and arithmetic."""
    k = setting.rank
    a, b = (w.astype(setting.arithmetic, copy=False) for w in factors)
    x = x.astype(setting.arithmetic, copy=False)
    if x.shape != (50,) or not np.isfinite(x).all() or not 0 <= label < 50:
        raise ValueError("invalid observation")
    residual = -probabilities(6*x + a @ (b @ x))
    residual[label] += 1
    left = np.column_stack((a, setting.rate * residual))
    right = np.column_stack((b.T, x))
    if left.shape[1] > k:
        q, r = np.linalg.qr(left)
        p, t = np.linalg.qr(right)
        u, s, v = np.linalg.svd(r @ t.T, full_matrices=False)
        left = (q @ u[:, :k]) * s[:k]
        right = p @ v[:k].T
    if left.dtype != setting.arithmetic or right.dtype != setting.arithmetic:
        raise ValueError("arithmetic precision drift")
    result = left.astype(setting.storage), right.T.astype(setting.storage)
    if not all(np.isfinite(w).all() for w in result):
        raise ValueError("invalid state")
    return result


def margins(factors, samples):
    """Score only available observations. Use stored values at full evaluation precision."""
    a, b = (w.astype(float) for w in factors)
    x, y = zip(*samples, strict=True)
    x = np.stack(x)
    scores = 6 * x + (x @ b.T) @ a.T
    indices = np.arange(len(y)), y
    truth = scores[indices].copy()
    scores[indices] = -np.inf
    return truth - scores.max(axis=1)


def schedule(stage, history, gaps, strategy):
    """Return observation IDs. Replays always displace new practice."""
    if (stage not in range(3) or strategy not in ("none", "fixed", "error")
            or len(gaps) != 32*(stage+1) or not np.isfinite(gaps).all()):
        raise ValueError("invalid schedule")
    if any(type(i) is not int or not 0 <= i < 32*stage for i in history):
        raise ValueError("history outside prior lessons")
    order = list(range(32*stage, 32*(stage+1)))
    if stage == 0:
        return order
    choices = []
    for group in range(stage):
        candidates = sorted(i for i in set(history) if i // 32 == group)
        ranked = sorted(candidates, key=lambda i: gaps[i])
        take = 2 if stage == 1 else 1
        if len(ranked) < take:
            raise ValueError("insufficient prior practice")
        choices.extend((ranked if strategy == "error" else candidates)[:take])
    if strategy != "none":
        order[15], order[31] = choices
    return order
