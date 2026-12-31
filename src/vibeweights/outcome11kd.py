"""Portable assessor of the expected benefit and damage of individual row transfers."""
from dataclasses import dataclass

import numpy as np

from . import utility11jy as jy

SCALE = 100_000_000
WIDTH = 11
FIELDS = {'schema', 'published', 'rows', 'outcomes', 'center', 'scale', 'linear', 'quadratic'}


def describe(local, bank):
    """Use only the current local head, own lessons and the proposed source."""
    ids, split, mutual = jy.proposal(local, bank)
    chosen = np.flatnonzero(ids >= 0)
    slots = ids[chosen]
    n, size, _ = local.lessons.shape
    scores = jy.ju.products(local.own, bank)
    within = jy.ju.products(local.own, local.own)
    np.fill_diagonal(within, np.iinfo(np.int64).min)
    value = scores[chosen, slots]
    # One-to-one proposals. Removing the selected edges simultaneously leaves
    # every competing value for the same row and for the same column intact.
    scores[chosen, slots] = np.iinfo(np.int64).min
    response = np.einsum('ij,ij->i', local.lessons[chosen].sum(axis=1, dtype=np.int64),
                         bank[slots].astype(np.int64))
    norm = 32768**2
    table = np.column_stack((value/norm, (value-local.cutoff)/norm,
                             (value-scores.max(axis=0)[slots])/norm,
                             (value-scores.max(axis=1)[chosen])/norm,
                             split[chosen], mutual[chosen], np.full(len(chosen), len(chosen)/n),
                             np.full(len(chosen), int(split.sum())/n),
                             np.full(len(chosen), size/20), within.max(axis=1)[chosen]/norm,
                             response/(1024*32768*size)))
    return ids, split, table


def design(z, quadratic):
    if quadratic:
        i, j = np.triu_indices(WIDTH)
        z = np.column_stack((z, z[:, i]*z[:, j]))
    return np.column_stack((np.ones(len(z)), z))


def quantize(values):
    if not np.isfinite(values).all() or np.max(np.abs(values)) >= 2**53/SCALE:
        raise ArithmeticError('coefficient outside export range')
    return np.rint(values*SCALE).astype(np.int64).tolist()


def train(x, y):
    if (type(x) is not np.ndarray or x.dtype != np.float64 or x.ndim != 2 or not len(x)
            or x.shape[1] != WIDTH or not np.isfinite(x).all()
            or type(y) is not np.ndarray or y.shape != (len(x), 8) or y.dtype.kind != 'i'
            or int(y.min()) < 0 or int(y.max()) > 160
            or np.any(y.astype(np.int64).reshape(-1, 4, 2).sum(axis=2) > 160)):
        raise ValueError('invalid intervention data')
    center, sd = x.mean(axis=0), x.std(axis=0)
    constant = np.all(x == x[0], axis=0)
    center[constant] = x[0, constant]
    sd[constant] = 1
    if min(quantize(sd)) <= 0:
        raise ArithmeticError('training scale too small to export')
    z = (x-center)/sd
    def solve(quadratic):
        a = design(z, quadratic)
        matrix = a.T @ a
        matrix.flat[::len(matrix)+1] += len(a)/100
        matrix[0, 0] = len(a)
        return quantize(np.linalg.solve(matrix, a.T @ y))
    return dict(schema='vw-estimator-1', published=0, rows=len(x), outcomes=y.sum(axis=0).tolist(),
                center=quantize(center), scale=quantize(sd), linear=solve(False), quadratic=solve(True))


def _ints(seq, count):
    if (type(seq) is not list or len(seq) != count or
            any(type(n) is not int or abs(n) >= 2**53 for n in seq)):
        raise ValueError('invalid estimator coefficients')
    return np.asarray(seq, dtype=np.float64)


@dataclass(frozen=True)
class Assessor:
    mean: np.ndarray
    sd: np.ndarray
    linear: np.ndarray
    quadratic: np.ndarray
    average: np.ndarray

    @classmethod
    def restore(cls, entry):
        if (type(entry) is not dict or set(entry) != FIELDS or entry['schema'] != 'vw-estimator-1'
                or type(entry['published']) is not int or entry['published'] != 0
                or type(entry['rows']) is not int or not 1 <= entry['rows'] < 2**45):
            raise ValueError('unknown assessor')
        def matrix(name, height):
            data = entry[name]
            if type(data) is not list or len(data) != height:
                raise ValueError('invalid weight shape')
            return np.stack([_ints(row, 8) for row in data])/SCALE
        sd = _ints(entry['scale'], WIDTH)
        totals = _ints(entry['outcomes'], 8)
        if (sd <= 0).any() or (totals < 0).any() or (totals.reshape(4, 2).sum(axis=1)
                                                   > 160*entry['rows']).any():
            raise ValueError('invalid training scale or totals')
        return cls(_ints(entry['center'], WIDTH)/SCALE, sd/SCALE,
                   matrix('linear', 12), matrix('quadratic', 78), totals/entry['rows'])

    def potential(self, features, method='quadratic'):
        if (type(features) is not np.ndarray or features.dtype != np.float64 or features.ndim != 2
                or features.shape[1] != WIDTH or not np.isfinite(features).all()):
            raise ValueError('invalid current observations')
        if method == 'constant':
            values = np.broadcast_to(self.average, (len(features), 8))
        elif method in ('linear', 'quadratic'):
            nonlin = method == 'quadratic'
            a = design((features-self.mean)/self.sd, nonlin)
            values = a @ (self.quadratic if nonlin else self.linear)
        else:
            raise ValueError('unknown assessment')
        if not np.isfinite(values).all() or np.any(np.abs(values) >= 2**52/10**6):
            raise ArithmeticError('estimated effects cannot be rounded')
        return np.rint(np.maximum(0, values)*10**6).astype(np.int64).reshape(-1, 4, 2)

    def choose(self, ids, features, price=1, method='quadratic'):
        if type(price) is not int or price < 1:
            raise ValueError('expected positive damage price')
        jy._signed(ids, 1, -1, len(ids)-1)
        selected = np.flatnonzero(ids >= 0)
        values = self.potential(features, method)
        if len(values) != len(selected) or len(np.unique(ids[selected])) != len(selected):
            raise ValueError('invalid assignment')
        result = np.zeros(len(ids), dtype=np.int64)
        for i, row in zip(selected, values.tolist(), strict=True):
            scores = [0, *(gain-price*cost for gain, cost in row)]
            result[i] = jy.LEVELS[scores.index(max(scores))]
        return result
