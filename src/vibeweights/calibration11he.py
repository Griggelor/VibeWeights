"""Estimate the local-versus-imported contribution conditional on measured coverage."""
from .frames11ha import Coordinates
from .fusion11gp2 import GRID, WIDTH, alignment
from .probe11gp import Workshop
from .specialists11gh import UNIT, dot, normalized, rounded


def basis(state, measurements, split):
    """Two offers in this follow-up. A learned zero is still a measured value."""
    if type(state) is not Workshop or state.mode != 'uniform' or type(split) is not bool:
        raise ValueError('invalid calibration request')
    if len(measurements) != 2 or any(type(m) is not Coordinates for m in measurements.values()):
        raise ValueError('expected two sensor maps')
    received = {(s, w): v for s, w, _, _, v in state.deliveries}
    if set(received) != {(s, w) for s in measurements for w, _ in state.local.weights}:
        raise ValueError('missing or unexpected purchase')
    active = {s: set(map(abs, m.axes)) for s, m in measurements.items()}
    result = {}
    for w, local in state.local.weights:
        if any(len(m.axes) != len(local) for m in measurements.values()):
            raise ValueError('wrong sensor width')
        rows = [received[s, w] for s in measurements]
        agreement = alignment(*rows)
        columns = [[0]*WIDTH for _ in local]
        for j, x in enumerate(normalized(local), 1):
            coverage = sum(j in axes for axes in active.values()) if split else 1
            columns[j-1][coverage] = x*UNIT
        for s, v in zip(measurements, rows, strict=True):
            trust = alignment(v, local)
            for i, x in enumerate(normalized(v), 1):
                if i not in active[s]:
                    if v[i-1]:
                        raise ValueError('nonzero in unmeasured channel')
                    continue
                extra = int(split and all(i in axes for axes in active.values()))
                for index, value in ((3+extra, UNIT), (5+extra, trust), (7+extra, abs(trust)), (9, agreement)):
                    columns[i-1][index] += x*value
        result[w] = tuple(tuple(rounded(z*GRID, UNIT**2) for z in col) for col in columns)
    return result


def coefficients(design, weights):
    return {w: tuple(dot(v, weights) for v in rows) for w, rows in design.items()}
