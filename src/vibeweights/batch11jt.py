"""Delayed five-question batches for Banking77. No access to pool labels."""
from dataclasses import dataclass

import numpy as np

from . import active11jp as jp

ARMS = ('mix30', 'mix15', 'mix60', 'weighted', 'coverage', 'margin', 'novel', 'random', 'adaptive')
CLASSES = 77
WIDTH = 5


def _label(y):
    if type(y) is not int or y not in range(CLASSES):
        raise ValueError('invalid banking intent')
    return y


def rule(arm, history):
    if (arm not in ARMS or type(history) is not tuple or len(history) % WIDTH
            or any(type(v) is not bool for v in history)):
        raise ValueError('invalid completed batches')
    if arm == 'adaptive':
        early = len(history) < 10 or sum(history[-10:]) >= 2
    elif arm.startswith('mix'):
        early = len(history) < int(arm[3:])
    else:
        return arm
    return 'weighted' if early else 'margin'


@dataclass(frozen=True, slots=True, eq=False)
class Batch:
    mode: str
    positions: tuple
    predictions: tuple


class Learner:
    def __init__(self, arm, initial, labels, pool):
        rule(arm, ())
        if (jp._images(initial).shape[1] != jp._images(pool).shape[1] or type(labels) is not tuple
                or len(labels) != len(initial) or len(set(map(_label, labels))) < 2
                or len(pool) < WIDTH):
            raise ValueError('incomplete initial lessons')
        self._arm = arm
        self._history = ()
        self._pending = None
        self._pool = pool.astype(float)
        self._open = np.ones(len(pool), dtype=bool)
        self._sums = np.zeros((CLASSES, pool.shape[1]), dtype=np.int64)
        self._weights = self._sums.copy()
        self._scores = np.full((len(pool), CLASSES), -1, dtype=np.int64)
        self._best = jp.similarity(pool, initial).max(axis=1)
        self._pairs = jp.similarity(pool, pool)
        self._known = set(labels)
        for row, y in zip(initial, labels, strict=True):
            self._sums[y] += row
        self._update(labels)

    def _update(self, labels):
        group = sorted(set(labels))
        for y in group:
            self._weights[y] = jp.direction(self._sums[y])
        self._scores[:, group] = self._pool @ self._weights[group].astype(float).T

    def snapshot(self):
        return self._weights.copy()

    def ask(self):
        if self._pending is not None or int(self._open.sum()) < WIDTH:
            raise ValueError('pending batch or insufficient requests')
        mode = rule(self._arm, self._history)
        scores = self._scores
        first = scores.argmax(axis=1)
        top = np.partition(scores, -2, axis=1)[:, -2:]
        gap = top[:, 1]-top[:, 0]
        positions = []
        available = self._open.copy()
        best = self._best.copy()
        for _ in range(WIDTH):
            if mode in ('weighted', 'coverage'):
                importance = jp.UNIT-np.minimum(jp.UNIT, gap) if mode == 'weighted' else np.ones_like(gap)
                gain = np.maximum(0, self._pairs-best) @ (importance*available)
            elif mode == 'novel':
                gain = -best
            elif mode == 'margin':
                gain = -gap
            else:
                gain = np.zeros_like(gap)
            i = int(np.where(available, gain, np.iinfo(np.int64).min).argmax())
            positions.append(i)
            available[i] = False
            best = np.maximum(best, self._pairs[i])
        predictions = tuple(int(first[i]) for i in positions)
        self._pending = Batch(mode, tuple(positions), predictions)
        return self._pending

    def settle(self, batch, labels):
        if (type(batch) is not Batch or batch is not self._pending or type(labels) is not tuple
                or len(labels) != WIDTH):
            raise ValueError('foreign or incomplete batch')
        checked = tuple(map(_label, labels))
        for i, y in zip(batch.positions, checked, strict=True):
            self._history += (y not in self._known,)
            self._known.add(y)
            self._open[i] = False
            self._best = np.maximum(self._best, self._pairs[i])
            self._sums[y] += self._pool[i].astype(np.int64)
        self._update(checked)
        self._pending = None
