"""One private change in the direction represented by the switch readout."""
import math

from .school10 import require


def direction(head):
    require(len(head)==5 and all(math.isfinite(x) for x in head), "invalid switch head")
    norm = math.hypot(*head[:-1])
    require(math.isfinite(norm) and norm > 0, "missing switch direction")
    return [w/norm for w in head[:-1]]


def matrix(model):
    rows = model["shared"]
    require(len(rows)==4 and all(len(row)==4 and all(math.isfinite(x) for x in row)
                                 for row in rows), "invalid shared matrix")
    return rows


def project(start, trained):
    """For unit u, the least squares coefficients of D ≈ u vᵀ are v = Dᵀu."""
    u = direction(trained["heads"]["switch"])
    before, after = matrix(start), matrix(trained)
    return [math.fsum(u[i]*(after[i][j]-before[i][j]) for i in range(4)) for j in range(4)]


def local(current, head, offset):
    """Build a temporary view exclusively for the switch. No old head is exposed."""
    u = direction(head)
    require(len(offset)==4 and all(math.isfinite(x) for x in offset), "invalid offset")
    rows = [[x+a*d for x,d in zip(row,offset,strict=True)]
            for row,a in zip(matrix(current),u,strict=True)]
    return dict(shared=rows, heads={"switch":list(head)})
