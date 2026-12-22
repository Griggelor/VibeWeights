"""Private visual heads. No imports from the writable world model."""
from dataclasses import dataclass
import numpy as np
from .vision11af import Projector


class LocalHead:
    """A centred, normalised embedding adapter for the PT11AF projector."""
    def _clips(self, x):
        x = np.asarray(x, dtype=float)
        if x.ndim != 2 or x.shape[1:] != self.center.shape:
            raise ValueError('incompatible embedding shape')
        d = x - self.center
        return (d / np.maximum(1e-10, np.linalg.norm(d, axis=1, keepdims=True)))[:, None, :]

    def fit(self, x, targets):
        self.center = np.asarray(x, dtype=float).mean(axis=0)
        self.head = Projector(encoder=np.asarray, temporal=False, ridge=.25)
        self.head.fit(self._clips(x), targets)
        return self

    def scores(self, x):
        return self.head.transform(self._clips(x))


@dataclass(frozen=True)
class Regions:
    boxes: tuple
    embeddings: np.ndarray

    @classmethod
    def read(cls, image, boxes, encode):
        boxes = tuple(tuple(b) for b in boxes)
        if not boxes or any(not (0 <= x < u <= image.width and 0 <= y < v <= image.height)
                            for x, y, u, v in boxes):
            raise ValueError('invalid crop')
        features = np.asarray(encode([image.crop(b) for b in boxes]), dtype=float)
        if (features.ndim != 2 or features.shape[0] != len(boxes)
                or not features.shape[1] or not np.isfinite(features).all()):
            raise ValueError('need one embedding per crop')
        return cls(boxes, features)

    def displacement(self, i, j):
        b = np.asarray(self.boxes, dtype=float)
        centers = (b[:, :2] + b[:, 2:]) / 2
        return centers[j] - centers[i]


def side(prompt):
    """Controlled German cue. Ambiguity stays visible to the question policy."""
    matches = set(prompt.lower().split()) & {'links', 'rechts'}
    return int('rechts' in matches) if len(matches) == 1 else None


class Ask:
    """Choose one action from empirical net reward, before revealing any reply."""
    def __init__(self, cost=.08):
        self.cost = cost
        self.values = {}

    @staticmethod
    def context(prompt, width):
        return (side(prompt) is None, width < 32)

    def fit(self, contexts, correct):
        scores = np.asarray(correct, dtype=float)
        if scores.shape != (len(contexts), 3) or not np.isfinite(scores).all():
            raise ValueError('expected paired action outcomes')
        self.values = {k: (scores[[v == k for v in contexts]].mean(0)
                           - [0, self.cost, self.cost]) for k in set(contexts)}
        return self

    def choose(self, prompt, width):
        rewards = self.values.get(self.context(prompt, width))
        return 0 if rewards is None else int(rewards.argmax())


def answer(prompt, preview_scores, action, clarify, better):
    """Only call the chosen provider. The default guess uses the left region."""
    if action not in (0, 1, 2):
        raise ValueError('unknown action')
    pos = side(clarify() if action == 1 else prompt)
    index = 0 if pos is None else pos
    scores = better(index) if action == 2 else preview_scores[index]
    return int(np.argmax(scores))

