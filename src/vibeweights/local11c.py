"""One private change in the direction represented by the switch readout."""
import math
import json

from .school10 import digest, encode, require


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


def pack(base, payload, selections, seed):
    """Seal a local update for one origin. Keep the receipt with the trusted host."""
    head, offset = json.loads(payload)
    local(base, head, offset)
    body = encode(["pt11c5-switch", seed, digest(base), selections, head, offset])
    return body, digest(body)


def restore(base, body, receipt, seed, selections):
    """Load at the original parent. Applying it to a later core is a separate test."""
    require(digest(body) == receipt, "damaged local update")
    tag, origin, parent, queries, head, offset = json.loads(body)
    require((tag,origin,parent,queries) == ("pt11c5-switch",seed,digest(base),selections),
            "wrong local update")
    local(base,head,offset)
    return head, offset
