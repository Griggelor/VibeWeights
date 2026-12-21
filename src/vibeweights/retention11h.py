"""Detect increases in a learner's pre-practice error without a fixed window."""
from math import isfinite

from .school10 import require


def _loss(value):
    return type(value) in (float, int) and 0 <= value <= 1


def pick(losses):
    """Compare any nonempty set of candidates. Prefer one pass on rounded ties."""
    require(type(losses) in (list, tuple) and losses and all(map(_loss, losses)),
            "expected one Brier loss per candidate")
    return min(range(len(losses)), key=lambda i: (round(losses[i], 12), i != 1, i))


class Tracker:
    """Track one head's active suffix in the original zero-based round indices.

    Each valid push considers all splits with at least two observations per
    side. Prefix sums make each test constant time. A confirmed split discards
    the older statistics. The host retains its journal for withdrawal replay.
    """

    def __init__(self, penalty=.12):
        require(type(penalty) in (float, int) and penalty >= 0 and
                (type(penalty) is int or isfinite(penalty)), "invalid split penalty")
        self._penalty = penalty
        self._round = 0
        self._start = 0
        self._samples = []
        self._reset()

    def _reset(self):
        self._sums = [0.]
        self._carry = 0.
        self._mean = self._variation = 0.

    def _append(self, error):
        # Compensate summation as the archive grows.
        inc = error - self._carry
        total = self._sums[-1] + inc
        self._carry = (total - self._sums[-1]) - inc
        # The total squared deviation bounds every between-group score.
        delta = error - self._mean
        self._mean += delta / len(self._sums)
        self._variation += delta * (error - self._mean)
        self._sums.append(total)

    def push(self, error):
        """Return the active start. A missing observation consumes only time."""
        require(error is None or _loss(error), "expected a Brier loss or None")
        index = self._round
        self._round += 1
        if error is None:
            return self._start

        self._samples.append((index, error))
        self._append(error)
        n = len(self._samples)
        if n < 4 or round(self._variation, 12) <= self._penalty:
            return self._start

        cut, best = None, self._penalty
        total = self._sums[-1]
        for left in range(2, n - 1):
            right = n - left
            partial = self._sums[left]
            rise = (total - partial) / right - partial / left
            if rise > 0:
                score = round(rise ** 2 * left * right / n, 12)
                if score > best:  # Chronological scan retains the oldest tie.
                    cut, best = left, score
        if cut is not None:
            self._samples = self._samples[cut:]
            self._start = self._samples[0][0]
            self._reset()
            for _, value in self._samples:
                self._append(value)
        return self._start


def start(errors, penalty=.12):
    """Replay the pre-practice errors, keeping withdrawn rounds as None."""
    require(type(errors) in (list, tuple), "expected an ordered error history")
    tracker = Tracker(penalty)
    index = 0
    for error in errors:
        index = tracker.push(error)
    return index
