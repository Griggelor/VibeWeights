"""PT11I. Route one observation between distinct, host-identified heads.

The host supplies the current context, roles, requested axis and ordered
sender pool. It keeps the receipt separately. A digest detects mismatches
within that trust boundary. The request can reveal a coverage gap, and
the selection can reveal a feature extreme. Labels stay with the teacher.
"""
from math import fsum

from .scene11g import feasible
from .school10 import digest, encode, require

VERSION = "pt11i-aid-v1"


def _validate(pool):
    require(type(pool) is list and pool, "empty or invalid pool")
    require(all(map(feasible, pool)), "invalid observation")
    require(len(set(pool)) == len(pool), "duplicate observation")


def request(pool):
    """Ask for the least exposed coordinate, if still below the threshold."""
    _validate(pool)
    exposure = [round(fsum(x[i]*x[i] for x in pool)/len(pool), 12)
                for i in range(3)]
    axis = min(range(3), key=exposure.__getitem__)
    return axis if exposure[axis] < .12 else None


def offer(pool, axis):
    """Select the first strongest example along the requested coordinate."""
    require(type(axis) is int and axis in range(3), "invalid request")
    _validate(pool)
    return max(range(len(pool)), key=lambda j: round(abs(pool[j][axis]), 12))


def _message(context, round_no, sender, recipient, pool, axis):
    require(type(context) is str and context.strip(), "missing classroom context")
    require(type(round_no) is int and round_no > 0, "invalid round")
    require(all(type(role) is str and role.strip() for role in (sender, recipient))
            and sender != recipient, "invalid roles")
    index = offer(pool, axis)
    body = encode(index)
    receipt = digest([VERSION, context, round_no, sender, recipient, pool, axis, body])
    return index, body, receipt


def send(context, round_no, sender, recipient, pool, axis):
    """Return a single JSON index and the host's separate receipt."""
    _, body, receipt = _message(context, round_no, sender, recipient, pool, axis)
    return body, receipt


def receive(context, round_no, sender, recipient, pool, axis, body, receipt):
    """Recompute the unique valid message before exposing a bare input."""
    index, expected, stamp = _message(context, round_no, sender, recipient, pool, axis)
    require(type(body) is str and body == expected, "invalid selection")
    require(type(receipt) is str and receipt == stamp, "stale or foreign question")
    return pool[index]
