"""A small trainable specialist for composing two four-symbol operators.

Each row of each operator is a categorical distribution learned from confirmed
one-step examples.  Composition propagates distributions, not stored answers.
"""

import numpy as np


class Learner:
    """Learn two independently parameterized stochastic transition matrices."""

    def __init__(self, seed=0):
        self._weights = np.random.default_rng(seed).normal(0.0, 0.01, (2, 4, 4))

    @staticmethod
    def _index(value, size, name):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or not 0 <= value < size:
            raise ValueError(f"{name} must be an integer in [0, {size})")
        return int(value)

    @staticmethod
    def _softmax(weights):
        shifted = weights - np.max(weights, axis=-1, keepdims=True)
        exp = np.exp(shifted)
        return exp / exp.sum(axis=-1, keepdims=True)

    def teach(self, op, x, y):
        """Optimize the selected row on one confirmed example."""
        op = self._index(op, 2, "op")
        x = self._index(x, 4, "x")
        y = self._index(y, 4, "y")
        target = np.zeros(4)
        target[y] = 1.0
        for _ in range(600):
            row = self._weights[op, x]
            self._weights[op, x] -= 0.2 * (self._softmax(row) - target)

    def distribution(self, ops, x):
        """Apply operators in sequence, propagating uncertainty at each step."""
        x = self._index(x, 4, "x")
        state = np.eye(4)[x]
        matrices = self._softmax(self._weights)
        for op in ops:
            state = state @ matrices[self._index(op, 2, "op")]
        return state

    def predict(self, ops, x):
        """Return a symbol only when its propagated probability is at least 0.9."""
        probabilities = self.distribution(ops, x)
        winner = int(np.argmax(probabilities))
        return winner if probabilities[winner] >= 0.9 else None

    def ask(self, excluded=()):
        """Select the primitive input with highest predictive entropy."""
        p = self._softmax(self._weights)
        entropy = -np.sum(p * np.log(np.maximum(p, np.finfo(float).tiny)), axis=-1)
        for row in excluded:
            entropy[row] = -np.inf
        if not np.isfinite(entropy).any():
            raise ValueError("no open question")
        op, x = np.unravel_index(np.argmax(entropy), entropy.shape)
        return int(op), int(x)

    def save(self):
        """Return JSON-compatible model weights, with no training examples."""
        return {"weights": self._weights.tolist()}

    def load(self, data):
        """Replace model weights from a validated save payload."""
        if not isinstance(data, dict) or set(data) != {"weights"}:
            raise ValueError("expected a weights-only payload")
        try:
            weights = np.asarray(data["weights"], dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError("invalid weights") from exc
        if weights.shape != (2, 4, 4) or not np.isfinite(weights).all():
            raise ValueError("weights must be a finite 2 x 4 x 4 array")
        self._weights = weights.copy()
        return self
