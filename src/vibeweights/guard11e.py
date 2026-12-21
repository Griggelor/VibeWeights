"""PT11E checkpoints for a pair of local learners on one frozen PT11A base.

The host must keep the current receipt, context and complete transcript separately.
The digest binds recorded events, including transfers and withdrawals. It cannot
establish that a teacher was truthful or that the weights follow from the events.
"""
import json

from .binding11d import OWNERS, _base, _pair, _refused
from .school10 import digest, encode, require

VERSION = "pt11e-pair-v1"


def _history(history, revision):
    require(type(history) is list and history and type(revision) is int
            and revision == len(history), "wrong or missing lesson revision")

    def validate(value):
        if type(value) is dict:
            # JSON turns integer keys into strings, which would alias distinct logs.
            for key, child in value.items():
                require(type(key) is str, "non-string history key")
                validate(child)
        elif type(value) in (tuple, list):
            for child in value:
                validate(child)
        else:
            require(type(value) in (str, int, float, bool, type(None)), "non-JSON lesson")

    try:
        validate(history)
        return digest(history)  # school10.encode rejects NaN and infinities.
    except RecursionError as exc:
        raise ValueError("recursive or excessively nested history") from exc


def seal(base, context, revision, heads, history):
    require(type(context) is str and context.strip(), "missing classroom context")
    require(type(heads) is dict and set(heads) == set(OWNERS), "expected two local heads")
    origin = _base(base)
    transcript = _history(history, revision)
    rows = [[owner, *_pair(base, heads[owner])] for owner in OWNERS]
    body = encode([VERSION, origin, context, revision, transcript, rows])
    return body, digest(body)


def restore(base, context, revision, history, body, receipt):
    require(type(body) is str and type(receipt) is str and digest(body) == receipt,
            "wrong or missing checkpoint receipt")
    try:
        record = json.loads(body)
    except RecursionError as exc:
        raise ValueError("excessively nested checkpoint") from exc
    require(type(record) is list and len(record) == 6 and
            type(record[-1]) is list and len(record[-1]) == 2, "wrong checkpoint shape")
    heads = {}
    for owner, row in zip(OWNERS, record[-1], strict=True):
        require(type(row) is list and len(row) == 3 and row[0] == owner, "wrong role")
        heads[owner] = row[1:]
    # Rebuild from the expected inputs. Require exact bytes even for false/0 or 1.0/1.
    expected, _ = seal(base, context, revision, heads, history)
    require(expected == body, "wrong base, context, history or format")
    return heads


def probe(base, context, revision, history, body, receipt):
    """Test refusals on copies. An invalid starting record is a hard failure."""
    restore(base, context, revision, history, body, receipt)
    args = dict(base=base, context=context, revision=revision, history=history,
                body=body, receipt=receipt)
    shared = list(map(list, base["shared"]))
    shared[0][0] = 1. if shared[0][0] == 0 else 0.
    old = dict(base["heads"])
    old["omitted"] = list(old["omitted"])
    old["omitted"][0] = 1. if old["omitted"][0] == 0 else 0.
    cases = {
        "changed_core": dict(base=dict(base, shared=shared)),
        "changed_old_head": dict(base=dict(base, heads=old)),
        "wrong_context": dict(context=context+"-other"),
        "stale_revision": dict(revision=revision+1, history=history+[{"phase":"new"}]),
        "changed_transfer": dict(history=history[:-1]+[{"transfer":history[-1]}]),
        "withdrawal": dict(history=history[:-1]+[{"revoked":history[-1]}]),
        "wrong_receipt": dict(receipt=""),
    }
    # Even a matching storage checksum must not make malformed records admissible.
    record = json.loads(body)
    rows = record[-1]
    for name, replacement in (
        ("swapped_roles", rows[::-1]),
        ("duplicate_role", [rows[0], rows[0]]),
        ("damaged_parameters", [rows[0], ["b", rows[1][1], rows[1][2][:-1]]]),
    ):
        invalid = encode([*record[:-1], replacement])
        cases[name] = dict(body=invalid, receipt=digest(invalid))
    return {name:_refused(restore, **(args | update)) for name, update in cases.items()}
