"""Removable local review of ordered relations. No new role or head."""
from dataclasses import astuple, dataclass
from hashlib import sha256
import json

from .binding11ew import Binding, REPORT_OPERATORS, restore as replay
from .experts11el import Result
from .tensor11cn import parse_json
from .world11eh import tokens


@dataclass(frozen=True, slots=True)
class Review:
    text: str
    permit: bool
    source: str


def _context(binding, text):
    school = binding.revoke().active.council.school
    words = text.split()
    anchors = {w for w, _, n in school.router.weights if n >= 2 and w in words}
    if len(anchors) != 1 or len(words) != len(set(words)):
        return None
    anchor, = anchors
    if anchor not in (words[0], words[-1]):
        return None
    words.remove(anchor)
    return tuple(words)


def _inventory(binding):
    denied, allowed = set(), set()
    for subject, action, alternatives, others in binding._rules:
        denied.add((subject, action))
        allowed.update((subject, v) for v in alternatives)
        allowed.update((s, action) for s in others)
    return denied, allowed


@dataclass(frozen=True, slots=True)
class Gate:
    _binding: Binding
    relations: tuple

    def revoke(self):
        return self._binding

    def decide(self, scope, text, cue):
        prior, path = self._binding.decide(scope, text, cue)
        if prior.answer is None or path == 'separate':
            return prior, 'ew/' + path
        denied, allowed = _inventory(self._binding)
        bag = tokens(text)
        if not any(s in bag or a in bag for s, a in denied):
            return prior, 'outside'
        fragment = _context(self._binding, text)
        if fragment in allowed:
            return prior, 'known'
        verdict = dict(self.relations).get((fragment, prior.world))
        if verdict is True:
            return prior, 'confirmed'
        if verdict is False:
            return Result(None, None, None, 'withheld'), 'rejected'
        return Result(None, None, None, 'unresolved'), 'deferred'

    def ask(self, scope, text, cue):
        return self.decide(scope, text, cue)[0]


def learn(binding, lessons=(), checks=()):
    """Source IDs and the current EW snapshot are trusted host inputs."""
    if type(binding) is not Binding:
        raise ValueError('expected EW')
    school = binding.revoke().active.council.school
    denied, allowed = _inventory(binding)
    subjects = {s for s, _ in denied}

    def collect(rows):
        if type(rows) is not tuple or len(rows) > 256:
            raise ValueError('expected bounded reviews')
        result, sources = {}, set()
        for row in rows:
            if (type(row) is not Review or type(row.permit) is not bool
                    or type(row.source) is not str or row.source not in school.sources
                    or tokens(row.text) & REPORT_OPERATORS):
                raise ValueError('invalid review')
            pair = _context(binding, row.text)
            prior = binding.ask(school.scope, row.text, school.cues[0])
            if (not pair or len(pair) != 2 or pair[0] not in subjects or pair in result
                    or pair in denied or pair in allowed or prior.answer is None):
                raise ValueError('expected open relation')
            result[pair] = row.permit, prior.world
            sources.add(row.source)
        return result, sources

    first, teachers = collect(lessons)
    second, witnesses = collect(checks)
    if teachers & witnesses or not second.keys() <= first.keys():
        raise ValueError('dependent or unrequested review')
    verified = []
    for pair, (permit, world) in second.items():
        proposal, previous = first[pair]
        if world == previous:
            raise ValueError('same context')
        if permit == proposal:
            verified.extend((((pair, previous), permit), ((pair, world), permit)))
    return Gate(binding, tuple(sorted(verified)))


def _encode(ew_pin, lessons, checks):
    data = dict(schema='vw-ew2-1', ew=ew_pin, lessons=list(map(astuple, lessons)),
                checks=list(map(astuple, checks)))
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()


def pack(ew_raw, ew_pin, eq_raw, eq_pin, parent_pin, lessons, checks):
    learn(replay(ew_raw, ew_pin, eq_raw, eq_pin, parent_pin), lessons, checks)
    return _encode(ew_pin, lessons, checks)


def restore(raw, pin, ew_raw, ew_pin, eq_raw, eq_pin, parent_pin):
    if (type(raw) is not bytes or len(raw) > 4 << 20 or type(pin) is not str
            or sha256(raw).hexdigest() != pin):
        raise ValueError('unverified reviews')
    data = parse_json(raw)

    def decode(key):
        rows = data.get(key)
        if (type(rows) is not list or len(rows) > 256
                or any(type(r) is not list or len(r) != 3 for r in rows)):
            raise ValueError('invalid review rows')
        return tuple(Review(*r) for r in rows)

    lessons, checks = decode('lessons'), decode('checks')
    model = learn(replay(ew_raw, ew_pin, eq_raw, eq_pin, parent_pin), lessons, checks)
    if raw != _encode(ew_pin, lessons, checks):
        raise ValueError('foreign or changed reviews')
    return model
