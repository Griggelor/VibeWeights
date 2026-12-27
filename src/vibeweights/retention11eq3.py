"""Reconstruct a single EQ experiment using a host-pinned receipt.

Only the original EL parent and evidence are authoritative. The caller
must retain both trusted pins separately and prevent stale publication.
"""
from dataclasses import astuple
from hashlib import sha256
import json

from .demand11eo import Workshop
from .discovery11eq import Experience, confirm, propose
from .experts11el import Council
from .tensor11cn import parse_json
from .world11eh import tokens

_LIMIT = 48 << 20


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _replay(base, train, checks, links):
    if (type(base) is not Workshop or len(base.council.school.cues) != 1
            or not 1 <= len(train) <= 256 or not 1 <= len(checks) <= 256):
        raise ValueError('expected bounded single-cue branch')
    scope = base.council.school.scope
    branch = confirm(propose(base, scope, train), scope, checks)
    if branch.status != 'accepted':
        raise ValueError('unconfirmed EQ branch')
    # Each link is a teacher statement within this snapshot, not a new
    # lexical equivalence. Link targets must themselves be explicit denials.
    denied = {i: tokens(r.text) for i, r in enumerate(train) if r.term is None}
    if branch.denied != tuple(denied.values()):
        raise ValueError('replayed denial changed')
    linked = set()
    for pair in links:
        if (type(pair) is not tuple or len(pair) != 2 or any(type(i) is not int for i in pair)
                or not pair[0] < pair[1] or not set(pair) <= denied.keys()
                or pair[1] in linked):
            raise ValueError('invalid reformulation link')
        linked.add(pair[1])
    if not denied or len(denied.keys() - linked) != 1:
        raise ValueError('expected one rejection family')
    # A probe must be attributable to exactly one pattern. An already
    # unresolved question cannot establish the effect of the intervention.
    confirmed = set()
    for r in checks:
        if r.term is None:
            bag = tokens(r.text)
            matches = [i for i, pattern in denied.items() if pattern < bag]
            answer = branch.active.council.ask(scope, r.text, r.cue, *base.council.school.terms)
            if (len(matches) == 1 and answer.answer is not None and
                    branch.ask(scope, r.text, r.cue).reason == 'withheld'):
                confirmed.update(matches)
    if confirmed != denied.keys():
        raise ValueError('missing effective rejection check')
    return branch


def _receipt(branch, train, checks, links):
    raw = _encode(dict(schema='vw-eq3-1', parent=parse_json(branch.base.council.pack()),
                       training=[astuple(r) for r in train], checks=[astuple(r) for r in checks],
                       links=links, active=branch.active.pin))
    if len(raw) > _LIMIT:
        raise ValueError('oversize receipt')
    return raw


def pack(base, training, checks, links=()):
    """Canonical evidence, with (earlier rejection, alternative) row indices."""
    train, checks, links = tuple(training), tuple(checks), tuple(links)
    return _receipt(_replay(base, train, checks, links), train, checks, links)


def restore(raw, pin, parent_pin):
    """Verify both externally supplied pins and replay all intervening choices."""
    if (type(raw) is not bytes or len(raw) > _LIMIT or type(pin) is not str
            or sha256(raw).hexdigest() != pin or type(parent_pin) is not str):
        raise ValueError('unverified receipt')
    data = parse_json(raw)
    if (type(data) is not dict or data.get('schema') != 'vw-eq3-1'
            or type(data.get('parent')) is not dict):
        raise ValueError('invalid receipt')
    def rows(name, width):
        group = data.get(name)
        if (type(group) is not list or len(group) > 256 or
                any(type(row) is not list or len(row) != width for row in group)):
            raise ValueError('invalid evidence row')
        return tuple(tuple(r) for r in group)
    base = Workshop(Council.unpack(_encode(data['parent']), parent_pin))
    train = tuple(Experience(*r) for r in rows('training', 5))
    checks = tuple(Experience(*r) for r in rows('checks', 5))
    links = rows('links', 2)
    branch = _replay(base, train, checks, links)
    if _receipt(branch, train, checks, links) != raw:
        raise ValueError('noncanonical or divergent receipt')
    return branch
