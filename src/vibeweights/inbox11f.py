"""PT11F. Route questions from a trusted classroom pool, without answer fields.

The host binds the context to the base, run and both preceding lesson histories.
It retains the authoritative receipt and pool separately. The selection itself
can reveal the sender's preferences. Only the eight selected inputs reach the
recipient, and their correct answers must come from its own teacher.
"""
import json

from .questions11f import BUDGET, SIZE
from .school10 import digest, encode, require

VERSION = "pt11f-inbox-v1"
OTHER = {"a": "b", "b": "a"}


def _validate(context, round_no, owner, pool):
    require(type(context) is str and context.strip(), "missing classroom context")
    require(type(round_no) is int and 1 <= round_no <= 24, "invalid round")
    require(type(owner) is str and owner in OTHER, "invalid role")
    require(type(pool) is list and len(pool) == SIZE, "incomplete pool")
    require(all(type(x) is tuple and len(x) == 4 and
                all(type(v) in (float, int) and -1 <= v <= 1 for v in x)
                and x[3] == 1 for x in pool), "invalid question")
    require(len(set(pool)) == SIZE, "duplicate question")


def _body(indices):
    require(type(indices) is list and len(indices) == BUDGET and
            all(type(i) is int and 0 <= i < SIZE for i in indices) and
            indices == sorted(set(indices)), "invalid question indices")
    return encode(indices)


def _receipt(context, round_no, sender, pool, body):
    return digest([VERSION, context, round_no, sender, pool, body])


def send(context, round_no, sender, pool, indices):
    """Seal the ordered selection without encoding scores, labels or weights."""
    _validate(context, round_no, sender, pool)
    body = _body(indices)
    return body, _receipt(context, round_no, sender, pool, body)


def receive(context, round_no, recipient, pool, body, receipt):
    """Resolve indices against the current host pool only."""
    _validate(context, round_no, recipient, pool)
    # Eight indices of at most two digits, seven commas and two brackets.
    require(type(body) is str and len(body) <= 25, "invalid message")
    expected = _receipt(context, round_no, OTHER[recipient], pool, body)
    require(type(receipt) is str and receipt == expected, "stale or foreign question")
    indices = json.loads(body)
    require(body == _body(indices), "noncanonical message")
    return [pool[i] for i in indices]


def probe(context, round_no, recipient, pool, body, receipt):
    """Verify the original, then test refusal paths without changing it."""
    receive(context, round_no, recipient, pool, body, receipt)
    ids = json.loads(body)
    other = list(range(BUDGET))
    if other == ids:
        other = list(range(1, BUDGET + 1))
    args = dict(context=context, round_no=round_no, recipient=recipient, pool=pool,
                body=body, receipt=receipt)
    cases = {
        "wrong_context": dict(context=context+"-other"),
        "wrong_round": dict(round_no=1 if round_no == 24 else round_no+1),
        "wrong_role": dict(recipient=OTHER[recipient]),
        "different_pool": dict(pool=pool[::-1]),
        "duplicate_question": dict(pool=pool[:-1]+[pool[0]]),
        "missing_receipt": dict(receipt=""),
        "changed_selection": dict(body=encode(other)),
    }
    # Even freshly recorded malformed selections are inadmissible.
    malformed = {
        "reordered": encode(ids[::-1]),
        "repeated_index": encode(ids[:-1]+ids[-2:-1]),
        "extra_label": encode(ids+[1]),
        "boolean_index": encode([False]+ids[1:]),
        "noncanonical": " "+body,
    }
    for key, raw in malformed.items():
        cases[key] = dict(body=raw, receipt=_receipt(context, round_no, OTHER[recipient], pool, raw))
    results = {}
    for key, changes in cases.items():
        try:
            receive(**(args | changes))
        except ValueError:
            results[key] = True
        else:
            results[key] = False
    return results
