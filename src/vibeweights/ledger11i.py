"""PT11I. One frozen parent, a private archive and the complete choice log.

The trusted host retains context, current revision and receipt separately.
A receipt binds the entire archive, including discarded states. It cannot
prove a choice was good or detect replacement of the host's records as well.
"""
import json

from .binding11d import _base, _pair
from .scene11g import feasible
from .school10 import digest, encode, require
from .sprout11h import _finite

VERSION = "pt11i-ledger-v1"


def _text(value):
    require(type(value) is str, "expected a JSON string")
    value.encode("utf-8")  # Surrogate pairs could alias another key on reload.


def _name(value):
    _text(value)
    require(value.strip(), "empty context, role or specialist")


def _json(value):
    if type(value) is dict:
        for key, child in value.items():
            _text(key)  # Integer keys would silently turn into strings.
            _json(child)
    elif type(value) in (tuple, list):
        for child in value:
            _json(child)
    elif type(value) is str:
        _text(value)
    else:
        # encode() rejects nonfinite numbers.
        require(type(value) in (int, float, bool, type(None)), "non-JSON event")


def _head(base, entry):
    require(type(entry) in (tuple, list) and len(entry) == 3, "invalid archive entry")
    specialist, pair, units = entry
    _name(specialist)
    head, offset = _pair(base, pair)
    require(type(units) in (tuple, list), "missing private units")
    seen, normalized = set(), []
    for unit in units:
        require(type(unit) in (tuple, list) and len(unit) == 3, "invalid unit")
        center, width, weight = unit
        require(type(center) in (tuple, list) and feasible(tuple(center)), "invalid center")
        point = tuple(map(float, center))
        require(point not in seen, "duplicate center")
        seen.add(point)
        require(_finite(width) and width > 0 and _finite(weight), "invalid radial parameters")
        normalized.append((point, float(width), float(weight)))
    return specialist, (list(map(float, head)), list(map(float, offset))), tuple(normalized)


def _record(base, context, events, states):
    _name(context)
    origin = _base(base)
    require(type(events) is list and type(states) is list and len(states) == len(events) + 1,
            "expected one initial state and one state per round")
    require(type(states[0]) is dict and states[0], "missing initial roles")
    roles = states[0].keys()
    for role in roles:
        _name(role)
    archive = []
    for state in states:
        require(type(state) is dict and all(type(key) is str for key in state)
                and state.keys() == roles, "inconsistent archive roles")
        archive.append({role: _head(base, state[role]) for role in roles})
    try:
        for event in events:
            require(type(event) is dict and event.keys() == roles and
                    all(type(item) is dict for item in event.values()), "invalid round")
            _json(event)
        return encode([VERSION, origin, context, len(events), events, archive]), archive
    except RecursionError as exc:
        raise ValueError("recursive or excessively nested events") from exc


def seal(base, context, events, states):
    """Seal the initial state plus any number of completed rounds."""
    body, _ = _record(base, context, events, states)
    return body, digest(body)


def restore(base, context, revision, body, receipt):
    """Rebuild fresh private parameters only against the original full parent."""
    require(type(revision) is int and revision >= 0, "invalid revision")
    require(type(body) is str and type(receipt) is str and digest(body) == receipt,
            "wrong or missing archive receipt")
    try:
        record = json.loads(body)
    except RecursionError as exc:
        raise ValueError("excessively nested archive") from exc
    require(type(record) is list and len(record) == 6, "invalid archive shape")
    events, states = record[-2:]
    expected, archive = _record(base, context, events, states)
    # Exact canonical comparison also rejects duplicate keys and JSON type aliases.
    require(revision == len(events) and body == expected, "stale or inconsistent archive")
    return events, archive
