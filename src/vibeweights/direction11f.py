"""PT11F7. Ask for variation normal to a thin, arbitrarily oriented input cloud."""
from math import fsum, hypot

from .questions11f import SIZE
from .school10 import require


def _point(x):
    require(type(x) is tuple and len(x) == 4 and
            all(type(v) in (float, int) and -1 <= v <= 1 for v in x) and
            x[3] == 1, "expected bare switch coordinates")


def _dot(x, axis):
    return fsum(x[i]*axis[i] for i in range(3))


def _cross(a, b):
    return (a[1]*b[2] - a[2]*b[1],
            a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0])


def missing(pool):
    """Estimate a poorly sampled direction from uncentered second moments."""
    require(type(pool) is list and len(pool) == SIZE, "wrong menu size")
    for x in pool:
        _point(x)
    rows = [[fsum(x[i]*x[j] for x in pool)/SIZE for j in range(3)] for i in range(3)]
    crosses = [_cross(rows[i], rows[j]) for i,j in ((0,1), (0,2), (1,2))]
    # max keeps the first pair on ties. Use the actual norm for the threshold.
    normal = max(crosses, key=lambda v: round(hypot(*v), 12))
    length = hypot(*normal)
    if length < .005:
        return None
    pivot = max(normal, key=abs)
    divisor = length if pivot > 0 else -length
    axis = tuple(v/divisor for v in normal)
    if fsum(_dot(x, axis)**2 for x in pool)/SIZE >= .025:
        return None
    return tuple(round(v, 10) for v in axis)


def project(x, axis):
    """Return the signed coordinate along a unit direction, ignoring the bias."""
    _point(x)
    require(type(axis) is tuple and len(axis) == 3 and
            all(type(v) in (float, int) and abs(v) <= 1 + 1.e-8 for v in axis) and
            abs(hypot(*axis)-1) <= 1.e-8, "expected a unit direction")
    return _dot(x, axis)


def construct(x, axis, t):
    """Replace the signed coordinate and uniformly rescale to fit the cube."""
    require(type(t) in (float, int) and -1.8 <= t <= 1.8, "invalid target")
    change = t - project(x, axis)
    xyz = tuple(x[i] + change*axis[i] for i in range(3))
    scale = max(1., *map(abs, xyz))
    return tuple(v/scale for v in xyz) + (1.,)
