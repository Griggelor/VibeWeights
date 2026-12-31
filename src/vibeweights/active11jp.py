"""One paid label at a time. Neither pool labels nor exam data enter this module."""
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

ARMS = ('weighted', 'random', 'margin', 'novel', 'coverage', 'weak', 'error')
UNIT = 1024**2
CLASSES = 15


def _images(x):
    if (type(x) is not np.ndarray or x.dtype != np.int64 or x.ndim != 2 or not x.size
            or x.shape[1] > 2048 or len(x) > 1024 or x.min() < 0 or x.max() > 1024
            or not x.any(axis=1).all()):
        raise ValueError('invalid JO requests')
    return x


def _label(y):
    if type(y) is not int or y not in range(CLASSES):
        raise ValueError('invalid intent')
    return y


def direction(row):
    return np.rint(row*(1024/np.linalg.norm(row))).astype(np.int64)


def similarity(a, b):
    # Nonnegative bounded integers. All partial sums are exact in binary64.
    return (a.astype(float) @ b.astype(float).T).astype(np.int64)


@dataclass(frozen=True, slots=True, eq=False)
class Request:
    position: int
    prediction: int


class Learner:
    def __init__(self, mode, initial, labels, pool):
        if mode not in ARMS:
            raise ValueError('unknown policy')
        self._pool = _images(pool).copy()
        if (_images(initial).shape[1] != pool.shape[1] or type(labels) is not tuple
                or len(labels) != len(initial) or len(set(map(_label, labels))) < 2):
            raise ValueError('incomplete initial lessons')
        self._mode = mode
        self._pending = None
        self._open = np.ones(len(pool), dtype=bool)
        self._sums = np.zeros((CLASSES, pool.shape[1]), dtype=np.int64)
        self._weights = self._sums.copy()
        self._scores = np.full((len(pool), CLASSES), -1, dtype=np.int64)
        self._coverage = similarity(pool, initial).max(axis=1)
        self._pairs = similarity(pool, pool) if mode in ('weighted', 'coverage') else None
        self._errors = [1]*CLASSES
        self._counts = [2]*CLASSES
        for row, y in zip(initial, labels, strict=True):
            self._sums[y] += row
        for y in sorted(set(labels)):
            self._update(y)

    def _update(self, y):
        self._weights[y] = direction(self._sums[y])
        self._scores[:, y] = similarity(self._pool, self._weights[y])

    def snapshot(self):
        return self._weights.copy()

    def ask(self):
        if self._pending is not None or not self._open.any():
            raise ValueError('outstanding question or exhausted pool')
        pos = np.flatnonzero(self._open)
        scores = self._scores[pos]
        choice = scores.argmax(axis=1)
        top = np.sort(scores, axis=1)[:, -2:]
        margin = top[:, 1]-top[:, 0]
        if self._mode in ('weighted', 'coverage'):
            gains = np.maximum(0, self._pairs[np.ix_(pos, pos)]-self._coverage[pos])
            if self._mode == 'weighted':
                gains *= UNIT-np.minimum(UNIT, margin)
            i = gains.sum(axis=1).argmax()
        elif self._mode == 'error':
            rates = [Fraction(e, n) for e, n in zip(self._errors, self._counts, strict=True)]
            i = max(range(len(pos)), key=lambda j: (rates[choice[j]], -margin[j]))
        elif self._mode == 'weak':
            i = top[:, 1].argmin()
        elif self._mode == 'margin':
            i = margin.argmin()
        elif self._mode == 'novel':
            i = self._coverage[pos].argmin()
        else:
            i = 0
        self._pending = Request(int(pos[i]), int(choice[i]))
        return self._pending

    def settle(self, request, label):
        if type(request) is not Request or request is not self._pending:
            raise ValueError('foreign or repeated question')
        y = _label(label)
        index, pred = request.position, request.prediction
        self._counts[pred] += 1
        self._errors[pred] += int(pred != y)
        self._open[index] = False
        self._sums[y] += self._pool[index]
        self._update(y)
        if self._mode in ('weighted', 'coverage', 'novel'):
            scores = self._pairs[index] if self._pairs is not None else similarity(self._pool, self._pool[index])
            self._coverage = np.maximum(self._coverage, scores)
        self._pending = None


def predict(head, images):
    if (type(head) is not np.ndarray or head.dtype != np.int64
            or head.shape != (CLASSES, _images(images).shape[1]) or head.min() < 0 or head.max() > 1024):
        raise ValueError('invalid JP classifier')
    known = np.flatnonzero(head.any(axis=1))
    if len(known) < 2:
        raise ValueError('incomplete JP classifier')
    return known[similarity(images, head[known]).argmax(axis=1)]
