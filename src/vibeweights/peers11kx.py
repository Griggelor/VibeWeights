"""One residual vote per closed, independent peer school and exact JV revision.

The scheduler supplies provenance, including local teachers shared by peers.
The offered revision is the subject of a comparison, never a voting peer.
"""
from dataclasses import dataclass
from math import fsum
import numpy as np

from .strategy11kr import METHODS, _design
from .transfer11jv import identity

SHAPE = (len(METHODS), 2)


def estimates(policy, x):
    """The two KR forecasts before pricing. Verify parity at the decision boundary."""
    z = (_design([x], policy.classes)[0]-policy.mean)/policy.divisor
    return np.maximum(0, (policy.intercept + z @ policy.slopes).reshape(SHAPE))


def _values(matrix):
    if (type(matrix) is not np.ndarray or matrix.shape != SHAPE or matrix.dtype.kind not in 'if'
            or not np.isfinite(matrix).all() or matrix.min() < 0 or matrix[0].any()):
        raise ValueError('invalid intervention estimates')
    return matrix


def best(matrix, price):
    if type(price) is not int or not 1 <= price <= 2**53:
        raise ValueError('invalid price')
    matrix = _values(matrix).astype(float)
    with np.errstate(over='raise', invalid='raise'):
        return int(np.round(matrix[:, 0]-price*matrix[:, 1], 9).argmax())


def _positive(value):
    if type(value) is not int or value < 1:
        raise ValueError('expected positive integer')
    return value


def _origins(values):
    if (type(values) is not frozenset or not values or
            any(type(v) is not str or not v.strip() or v != v.strip() for v in values)):
        raise ValueError('missing or ambiguous provenance')
    return values


@dataclass(frozen=True)
class Advice:
    count: int
    residual: tuple
    mean: tuple

    def adjust(self, forecast):
        return np.maximum(0, _values(forecast) + np.reshape(self.residual, SHAPE))

    def direct(self, fallback):
        return np.reshape(self.mean, SHAPE) if self.count else _values(fallback).copy()


@dataclass(frozen=True)
class _Report:
    tick: int
    origins: frozenset
    outcomes: tuple
    errors: tuple


class Panel:
    """Closed reports only. Group by provenance, never by the apparent quality of a vote."""

    def __init__(self, *, lessons, questions):
        self._shape = (_positive(lessons), *SHAPE)
        self._questions = _positive(questions)
        self._reports = {}

    def close(self, bank, *, tick, origins, effects, age):
        key = identity(bank)
        origins, tick = _origins(origins), _positive(tick)
        if (type(effects) is not np.ndarray or effects.shape != self._shape
                or effects.dtype.kind != 'i' or effects.min() < 0 or effects[:, 0].any()
                or any(int(r)+int(h) > self._questions for r, h in effects.reshape(-1, 2))
                or any(int(row[:, 0].max())+int(row[:, 1].max()) > self._questions for row in effects)
                or type(age) is not np.ndarray or age.shape != self._shape):
            raise ValueError('incomplete or impossible school report')
        for matrix in age:
            _values(matrix)
        report = _Report(tick, origins, tuple(effects.mean(axis=0).flat),
                         tuple((effects-age.astype(float)).mean(axis=0).flat))
        entries = self._reports.setdefault(key, {})
        if origins in entries:
            if entries[origins] != report:
                raise ValueError('conflicting duplicate report')
            return False
        entries[origins] = report
        return True

    def advice(self, bank, *, before, origins):
        _positive(before)
        _origins(origins)
        available = [r for r in self._reports.get(identity(bank), {}).values() if r.tick < before]
        # Connected components, including bridges through a copy or the target.
        # Keep the first settled peer of each component, drop the target component.
        groups = [(set(origins), None)]
        for report in sorted(available, key=lambda r: (r.tick, sorted(r.origins))):
            hits = [i for i, (tags, _) in enumerate(groups) if tags & report.origins]
            if not hits:
                groups.append((set(report.origins), report))
                continue
            tags = groups[hits[0]][0]
            tags.update(report.origins)
            for i in reversed(hits[1:]):
                tags.update(groups.pop(i)[0])
        keep = [r for _, r in groups[1:]]
        count = len(keep)
        residual = tuple(fsum(r.errors[j] for r in keep)/(1+count) for j in range(2*len(METHODS)))
        mean = tuple(fsum(r.outcomes[j] for r in keep)/max(1,count) for j in range(2*len(METHODS)))
        return Advice(count, residual, mean)
