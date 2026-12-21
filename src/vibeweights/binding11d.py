"""Two PT11D local readouts bound to one exact, complete PT11A model.

The host keeps the receipt, current revision, trusted lesson digests and any
rebase authorization externally. These checks detect stale or mixed inputs.
Anyone able to replace the host's records can mint new matching digests.
"""
from copy import deepcopy
from dataclasses import dataclass
import json
import re
import sys

from .local11c import local, matrix
from .school10 import digest, encode, require

VERSION = "pt11d-binding-v1"
OWNERS = ("a", "b")
_BASE_HEADS = {"old_a", "old_b", "omitted", "new", "switch"}
_UNSET = object()


def _vector(values, size):
    return (type(values) in (tuple, list) and len(values) == size and
            all(type(x) in (float, int) and abs(x) <= sys.float_info.max for x in values))


def _base(base):
    require(type(base) is dict and set(base) == {"shared", "heads"} and
            type(base["shared"]) in (list, tuple) and len(base["shared"]) == 4 and
            all(_vector(row, 4) for row in base["shared"]) and
            type(base["heads"]) is dict and set(base["heads"]) == _BASE_HEADS and
            all(_vector(head, 5) for head in base["heads"].values()), "invalid PT11A base")
    return digest(base)


def _context(base, world, revision, parents):
    require(type(world) is str and world in ("near", "far"), "invalid world")
    require(type(revision) is int and revision >= 0, "invalid revision")
    require(type(parents) is dict and set(parents) == set(OWNERS) and
            all(type(p) is str and re.fullmatch(r"[a-fA-F0-9]{64}", p)
                for p in parents.values()), "invalid lesson history")
    return [VERSION, _base(base), world, revision]


def _pair(base, values):
    require(type(values) in (tuple, list) and len(values) == 2 and
            _vector(values[0], 5) and _vector(values[1], 4), "invalid local parameters")
    head, offset = map(tuple, values)
    matrix(local(base, head, offset))  # Also reject zero directions and projection overflow.
    return head, offset


@dataclass(frozen=True, slots=True)
class _Verified:
    shared: tuple
    pairs: tuple

    def view(self, owner, *, expected_owner=_UNSET):
        """Use a trusted expected_owner to detect misrouting between valid roles."""
        require(type(owner) is str and owner in OWNERS, "unknown owner")
        require(expected_owner is _UNSET or
                (type(expected_owner) is str and owner == expected_owner), "wrong owner")
        return local({"shared": self.shared}, *self.pairs[OWNERS.index(owner)])


def seal(base, world, revision, heads, parents):
    context = _context(base, world, revision, parents)
    require(type(heads) is dict and set(heads) == set(OWNERS), "two local heads required")
    rows = [[owner, parents[owner], *_pair(base, heads[owner])] for owner in OWNERS]
    body = encode([*context, rows])
    return body, digest(body)


def restore(base, world, revision, parents, body, receipt):
    context = _context(base, world, revision, parents)
    require(type(body) is str and type(receipt) is str and digest(body) == receipt,
            "damaged or stale local record")
    try:
        record = json.loads(body)
    except RecursionError as exc:
        raise ValueError("invalid local record") from exc
    # Canonical re-encoding distinguishes JSON false/0 and 1.0/1 and rejects extra fields.
    require(type(record) is list and len(record) == 5 and encode(record[:4]) == encode(context)
            and type(record[4]) is list and len(record[4]) == 2, "wrong local context")
    pairs = []
    for owner, row in zip(OWNERS, record[4], strict=True):
        require(type(row) is list and len(row) == 4 and row[:2] == [owner, parents[owner]],
                "wrong role or lesson history")
        pairs.append(_pair(base, row[2:]))
    require(encode(record) == body, "noncanonical record")
    return _Verified(tuple(map(tuple, base["shared"])), tuple(pairs))


def rebase(base, next_base, world, revision, parents, body, receipt, authorized):
    """The host binds approval to this source receipt, target and next revision."""
    verified = restore(base, world, revision, parents, body, receipt)
    require(type(authorized) is str and
            authorized == digest([receipt, _base(next_base), revision+1]),
            "missing or stale rebase approval")
    heads = dict(zip(OWNERS, verified.pairs, strict=True))
    return seal(next_base, world, revision+1, heads, parents)


def probe(base, world, revision, parents, body, receipt):
    """Exercise actual refusal paths on disposable copies of a valid checkpoint."""
    verified = restore(base, world, revision, parents, body, receipt)
    changed = deepcopy(base)
    changed["shared"] = list(map(list, changed["shared"]))
    changed["shared"][0][0] = 1. if changed["shared"][0][0] == 0 else 0.
    foreign = dict(parents, a=("1" if parents["a"][0] == "0" else "0")+parents["a"][1:])
    swapped = json.loads(body)
    swapped[4].reverse()
    swapped = encode(swapped)
    other = "near" if world == "far" else "far"
    context = dict(base=base, world=world, revision=revision, parents=parents,
                   body=body, receipt=receipt)
    checks = {}
    for key, update in (
        ("changed_base", dict(base=changed)),
        ("wrong_world", dict(world=other)),
        ("stale_revision", dict(revision=revision+1)),
        ("wrong_parent", dict(parents=foreign)),
        ("swapped_roles", dict(body=swapped, receipt=digest(swapped))),
        ("damaged_body", dict(body=body+" ")),
        ("wrong_receipt", dict(receipt="")),
    ):
        checks[key] = _refused(restore, **(context | update))
    checks["unknown_owner"] = _refused(verified.view, "old_a")
    checks["wrong_owner"] = _refused(verified.view, "b", expected_owner="a")
    stale = digest([receipt, digest(base), revision+1])
    checks["unauthorized_rebase"] = _refused(rebase, next_base=changed, authorized=stale, **context)
    return checks


def _refused(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return True
    return False
