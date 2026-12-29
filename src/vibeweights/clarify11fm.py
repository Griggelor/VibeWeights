"""Optional clarification of short FH/FI reports on a fixed, pinned host revision."""
from dataclasses import astuple, dataclass
import json

from .assess11fa import encode, pin
from .binding11ew import REPORT_OPERATORS
from .context11fh import independent
from .world11eh import tokens

FORMS = ('relation', 'residual')


@dataclass(frozen=True, slots=True)
class Focus:
    edge: str
    revision: str
    scope: str
    cue: str
    anchor: str
    words: tuple

    def question(self, form):
        text = ' '.join((self.anchor, *self.words))
        if form == 'relation':
            return f'Ist der Vorgang in „{text}“ mit der bestehenden Rolle vereinbar?'
        if form == 'residual':
            return f'Ist „{self.words[0]}“ in „{text}“ ohne eigene Zuständigkeit?'
        raise ValueError('unknown question')


def inspect(model, revision, scope, text, cue):
    """FH reader + host pin or verified FI snapshot. Keep the original result.

    Only anchor-first/last and a single residual word or ordered pair are
    eligible. Do not equate swapped arguments, extra words or different worlds.
    """
    bag = tokens(text)
    if revision is None:
        if model.status != 'verified':
            raise ValueError('unverified FI revision')
        result = model.ask(scope, text, cue)
        path = result.reason
        branch = model.portfolio.branch
        revision = model.stamp
        eligible = path == 'open_scope' and len(bag & set(model.missing)) == 1
        size = 2
    else:
        result, path = model.decide(scope, text, cue)
        branch = model.gate.revoke().revoke()
        eligible = path == 'outside' and result.answer is not None
        size = 3
    words = text.split()
    focus = None
    if eligible and not bag & REPORT_OPERATORS:
        anchors = {w for w, _, n in branch.active.council.school.router.weights if n >= 2}
        if len(words) == len(bag) == size and len(anchors & bag) == 1:
            anchor, = anchors & bag
            if anchor in (words[0], words[-1]):
                words.remove(anchor)
                focus = Focus(path, revision, scope, cue, anchor, tuple(words))
    return result, path, focus


def valid(votes):
    if (type(votes) is not tuple or len(votes) != 2 or
            any(v is not None and type(v) is not bool for v in votes)):
        raise ValueError('expected two replies')


def choose(edge, lessons):
    """Paired exploration. Learn from settled questions, including a clear no."""
    counts = dict.fromkeys(FORMS, 0)
    for state, left, right in lessons:
        for form, votes in zip(FORMS, (left, right)):
            valid(votes)
            if state == edge and votes[0] is not None and votes[0] == votes[1]:
                counts[form] += 1
    return max(counts, key=counts.get) if len(set(counts.values())) > 1 else None


def record(focus, form, votes, origins):
    """The host binds beta, delta and their declared ancestry in this order."""
    valid(votes)
    independent(origins)
    return encode(['vw-fm-1', astuple(focus), form, focus.question(form), votes, origins])


def apply(model, revision, scope, text, cue, receipt, origins):
    """Return answer, path and number of expert calls. No writes or new roles.

    Caller supplies the currently authorized receipt and its separate trusted
    pin, or None after withdrawal. FI snapshots apply to a single batch only.
    """
    result, path, focus = inspect(model, revision, scope, text, cue)
    if focus is None:
        return result.answer, path, result.calls
    if receipt is None:
        return None, 'unasked', result.calls
    raw, digest = receipt
    if type(raw) is not bytes or len(raw) > 65536 or pin(raw) != digest:
        raise ValueError('invalid clarification pin')
    data = json.loads(raw)
    if type(data) is not list or len(data) != 6 or type(data[4]) is not list:
        raise ValueError('malformed clarification')
    votes = tuple(data[4])
    if record(focus, data[2], votes, origins) != raw:
        raise ValueError('different context, revision or ancestry')
    # A paid question may be irrelevant. Agreement about one word cannot
    # settle a pair, and approval of a report cannot release a lost anchor.
    applicable = (path, data[2]) in (('outside', 'relation'), ('open_scope', 'residual'))
    if not applicable or not independent(origins) or votes != (True, True):
        return None, 'unconfirmed', result.calls
    calls = result.calls
    if path == 'open_scope':
        # Only FI's missing-anchor reservation can be relaxed for this text.
        result = model.portfolio.branch.ask(scope, text, cue)
        calls += result.calls
    return result.answer, 'clarified', calls
