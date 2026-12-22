"""Isolated supervised visual projection for small RGB images and clips.

The frame encoder is replaceable by any callable from (T,H,W,3) to (T,D).
Neither task identifiers nor labels enter the features at inference.
"""
import numpy as np


def pooled_rgb(frames, grid=8):
    """Mean-pool RGB frames to a fixed spatial grid, preserving channel order."""
    a = np.asarray(frames, dtype=np.float64)
    if a.ndim != 4 or a.shape[-1] != 3 or not len(a):
        raise ValueError('expected nonempty (T,H,W,3) RGB frames')
    if min(a.shape[1:3]) < grid or not np.isfinite(a).all() or a.min() < 0 or a.max() > 1:
        raise ValueError('frames must be finite RGB values in [0,1] and at least grid size')
    rows = np.array_split(np.arange(a.shape[1]), grid)
    cols = np.array_split(np.arange(a.shape[2]), grid)
    return np.stack([a[:, r][:, :, c].mean(axis=(1, 2))
                     for r in rows for c in cols], axis=1).reshape(len(a), -1)


def clip_features(frames, encoder=pooled_rgb, temporal=True, phases=False):
    """Frame mean and signed endpoint change, invariant to clip length."""
    z = np.asarray(encoder(frames), dtype=np.float64)
    if z.ndim != 2 or not len(z) or not np.isfinite(z).all():
        raise ValueError('encoder must return finite (T,D) features')
    if len(z) != len(frames) or not z.shape[1]:
        raise ValueError('encoder must return one nonempty vector per frame')
    parts = [z.mean(axis=0)]
    if temporal:
        parts.append(z[-1] - z[0])
    if phases:
        interior = z[1:-1]
        if len(interior) < 2:
            phase_change = np.zeros(z.shape[1])
        else:
            first, second = np.array_split(interior, 2)
            phase_change = first.mean(axis=0) - second.mean(axis=0)
        parts.append(phase_change)
    return np.concatenate(parts)


class Projector:
    """Ridge-trained projection to externally supplied continuous target vectors."""
    def __init__(self, encoder=pooled_rgb, temporal=True, ridge=1.0, phases=False):
        if ridge <= 0 or not np.isfinite(ridge):
            raise ValueError('ridge must be positive and finite')
        self.encoder, self.temporal, self.ridge, self.phases = encoder, temporal, ridge, phases
        self.weights = None

    def features(self, clips):
        features = [clip_features(c, self.encoder, self.temporal, self.phases) for c in clips]
        if not features:
            raise ValueError('empty batch')
        return np.stack(features)

    def fit(self, clips, targets):
        x = self.features(clips)
        y = np.asarray(targets, dtype=np.float64)
        if y.ndim != 2 or y.shape[0] != len(x) or not y.shape[1] or not np.isfinite(y).all():
            raise ValueError('targets must be finite (N,K) vectors')
        x = np.column_stack((x, np.ones(len(x))))
        # Dual ridge solution avoids solving a large feature-space matrix.
        self.weights = x.T @ np.linalg.solve(x @ x.T + self.ridge * np.eye(len(x)), y)
        return self

    def transform(self, clips):
        if self.weights is None:
            raise ValueError('fit the projector first')
        x = self.features(clips)
        if x.shape[1] + 1 != self.weights.shape[0]:
            raise ValueError('encoder dimension changed')
        return np.column_stack((x, np.ones(len(x)))) @ self.weights
