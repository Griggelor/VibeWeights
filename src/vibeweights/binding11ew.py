"""Optional EQ3 refinement for two juxtaposed events in short reports.

The host pins the EQ3 receipt and this removable lesson separately. No
unrestricted parsing, inferred source independence or updates to the council.
"""
from dataclasses import astuple, dataclass
from hashlib import sha256
import json

from .discovery11eq import Branch
from .retention11eq3 import restore as restore_eq3
from .tensor11cn import parse_json
from .world11eh import INQUIRY_HAZARDS, tokens

# These short affirmative fragments cannot assign an action or a
# subject slot to a disjunction, negation or uncertainty marker.
REPORT_OPERATORS = INQUIRY_HAZARDS | frozenset(
    'oder beziehungsweise entweder und aber nicht keinesfalls keineswegs vielleicht '
    'eventuell moeglicherweise vermutlich wohl falls wenn ob'.split())
_LIMIT = 4 << 20


@dataclass(frozen=True, slots=True)
class Contrast:
    rejected: str
    accepted: str
    term: str
    origin: str


def _events(branch, text):
    """One routing anchor at the edge, then two subject/action fragments."""
    bag = tokens(text)
    if len(bag) != 5 or bag & REPORT_OPERATORS:
        return None
    words = text.split()
    if len(words) != 5 or sum(p <= bag for p in branch.denied) != 1:
        return None
    router = branch.active.council.school.router
    anchors = [w for w, _, n in router.weights if n >= 2 and w in bag]
    if len(anchors) != 1 or anchors[0] not in (words[0], words[-1]):
        return None
    words.remove(anchors[0])
    return (tuple(words[:2]), tuple(words[2:]))


@dataclass(frozen=True, slots=True)
class Binding:
    _eq: Branch
    _rules: tuple

    def revoke(self):
        return self._eq

    def decide(self, scope, text, cue):
        """Return the unmodified head result alongside the actual path."""
        council = self._eq.active.council
        if type(cue) is not str or cue not in council.school.cues:
            raise ValueError('wrong cue')
        prior = self._eq.ask(scope, text, cue)
        if prior.reason != 'withheld':
            return prior, 'eq3'
        events = _events(self._eq, text)
        if events:
            for subject, action, alternatives, others in self._rules:
                for (s, a), (o, b) in (events, events[::-1]):
                    if s == subject and b == action and a in alternatives and o in others:
                        return council.ask(scope, text, cue, *council.school.terms), 'separate'
        return prior, 'withheld'

    def ask(self, scope, text, cue):
        return self.decide(scope, text, cue)[0]


def _learn(branch, raw, training, checks):
    school = branch.active.council.school
    scope, cue = school.scope, school.cues[0]
    evidence = parse_json(raw)
    protected = frozenset(r[0] for group in ('training', 'checks')
                          for r in evidence[group] if r[2] is None)
    vetoes = {tuple(r[0].split()) for r in evidence['training'] if r[2] is None}
    seen = set()

    def observations(rows):
        features, sources = {}, set()
        for r in rows:
            if (type(r) is not Contrast or type(r.origin) is not str or r.origin not in school.sources
                    or type(r.term) is not str or r.term not in school.terms):
                raise ValueError('invalid contrast label or source')
            sources.add(r.origin)
            neg = _events(branch, r.rejected)
            pos = _events(branch, r.accepted)
            bag = tokens(r.rejected)
            if (not neg or not pos or bag != tokens(r.accepted) or bag in seen
                    or r.accepted in protected):
                raise ValueError('expected distinct effective contrasts')
            seen.add(bag)
            if neg[1] in vetoes:
                neg, pos = neg[::-1], pos[::-1]
            (subject, action), (other, alternative) = neg
            if (neg[0] not in vetoes or pos != ((subject, alternative), (other, action))
                    or branch.active.council.ask(scope, r.accepted, cue, *school.terms).answer != r.term):
                raise ValueError('expected action exchange and matching role')
            actions, objects = features.setdefault(neg[0], (set(), set()))
            actions.add(alternative)
            objects.add(other)
        return features, sources

    features, teachers = observations(training)
    verified, witnesses = observations(checks)
    if teachers & witnesses or features != verified:
        raise ValueError('dependent or incomplete confirmation')
    rules = tuple((s, a, frozenset(actions), frozenset(others))
                  for (s, a), (actions, others) in sorted(features.items()))
    candidate = Binding(branch, rules)
    if any(candidate.ask(scope, text, cue) != branch.ask(scope, text, cue) for text in protected):
        raise ValueError('would release a confirmed denial')
    for r in training + checks:
        if (candidate.ask(scope, r.rejected, cue).reason != 'withheld'
                or candidate.ask(scope, r.accepted, cue).answer != r.term):
            raise ValueError('contradictory contrast')
    return candidate


def _encode(eq_pin, training, checks):
    data = dict(schema='vw-ew-1', eq=eq_pin, training=[astuple(r) for r in training],
                checks=[astuple(r) for r in checks])
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()


def pack(eq_raw, eq_pin, parent_pin, training, checks):
    branch = restore_eq3(eq_raw, eq_pin, parent_pin)
    training, checks = tuple(training), tuple(checks)
    if not all(1 <= len(group) <= 256 for group in (training, checks)):
        raise ValueError('expected bounded contrasts')
    _learn(branch, eq_raw, training, checks)
    return _encode(eq_pin, training, checks)


def restore(raw, pin, eq_raw, eq_pin, parent_pin):
    if (type(raw) is not bytes or len(raw) > _LIMIT or type(pin) is not str
            or sha256(raw).hexdigest() != pin):
        raise ValueError('unverified contrast receipt')
    data = parse_json(raw)

    def rows(key):
        group = data.get(key)
        if (type(group) is not list or not 1 <= len(group) <= 256
                or any(type(r) is not list or len(r) != 4 for r in group)):
            raise ValueError('invalid contrast receipt')
        return tuple(Contrast(*r) for r in group)

    branch = restore_eq3(eq_raw, eq_pin, parent_pin)
    training, checks = rows('training'), rows('checks')
    model = _learn(branch, eq_raw, training, checks)
    if _encode(eq_pin, training, checks) != raw:
        raise ValueError('foreign or noncanonical contrast receipt')
    return model
