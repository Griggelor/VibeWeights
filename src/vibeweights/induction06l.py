"""Learn scoped utterance constructions from explicit semantic supervision.

The lexicon of constructions is per learner, not per factual world. All roles
must be explicit, single tokens. The fixed grammar is only used for grounding.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from difflib import SequenceMatcher
import re

from .lesson_de import Lesson
from .lesson_weights import canonical
from .link_weights import KINDS, PATHS
from .phrasing06 import clean, name

_WORD = r"[a-zäöüß]+"
_TOKEN = re.compile(_WORD + r"|[,:;.!?–\-]")
_UNSAFE = frozenset("""
    nicht nichts keinesfalls kein keine keiner keinen keinem keines keins nie
    niemals weder noch ohne niemand niemanden niemandem statt außer ausser
    oder und sondern aber alternativ vielleicht eventuell falls sofern
    wohl vermutlich irgendein angeblich weder unklar unbekannt falsch
    nein abbruch ende widerruf vergiss lösche entferne korrektur
""".split())


def tokens(text):
    """NFC lowercase words and separate punctuation, never drop unmatched text."""
    line = clean(text)
    found = tuple(_TOKEN.findall(line))
    if (not found or len(found) > 48 or "".join(found) != line.replace(" ", "")
            or any(t in _UNSAFE for t in found) or set(found[:-1]) & {".", "?", "!"}):
        raise ValueError("Keine eindeutige einzelne Formulierung.")
    return found


# None of these markers can be input words. An anonymous shape is used for
# conflict detection, so reversing world and key cannot silently override it.
ROLES = ("@world", "@key", "@value")
MAX_FORMS = 128
MAX_GROUP = 24
MAX_PATHS = 4096
MAX_BYTES = 400_000


@dataclass(frozen=True, order=True)
class Form:
    action: str
    kind: str
    pattern: tuple

    @property
    def shape(self):
        return tuple("*" if t in ROLES else t for t in self.pattern)

    @property
    def fingerprint(self):
        return sha256(canonical(self.shape)).hexdigest()

    def validate(self):
        valid = ("ask", "example" if self.kind in PATHS else "teach")
        if self.action not in valid or self.kind not in KINDS:
            raise ValueError("Keine zulässige Sprachhandlung.")
        p = self.pattern
        expected = ROLES[:2] if self.action == "ask" else ROLES
        if sorted(t for t in p if t in ROLES) != sorted(expected):
            raise ValueError("Unvollständige Rollen.")
        if len(p) > 48 or sum(t not in ROLES and t.isalpha() for t in p) < 2:
            raise ValueError("Bitte mindestens zwei feste Wörter verwenden.")
        if p[-1] == "?" and self.action != "ask":
            raise ValueError("Eine Frage darf keine Aussage speichern.")
        fixed = tuple(t for t in p if t not in ROLES)
        if fixed != tokens(" ".join(fixed)) or set(p[:-1]) & {".", "?", "!"}:
            raise ValueError("Unzulässige feste Wörter.")

    def match(self, words):
        if len(words) != len(self.pattern):
            return None
        values = {}
        for role, word in zip(self.pattern, words, strict=True):
            if role in ROLES:
                try:
                    values[role] = name(word)
                except ValueError:
                    return None
            elif role != word:
                return None
        if len(set(values.values())) != len(values):
            return None
        return Lesson(self.action, values["@world"], self.kind, values["@key"],
                      values.get("@value"))


def align(text, lesson):
    """Align grounded semantic slots to token occurrences, then discard fillers."""
    words = tokens(text)
    if not isinstance(lesson, Lesson):
        raise ValueError("Bedeutung erwartet.")
    raw = (lesson.world, lesson.key) + (() if lesson.value is None else (lesson.value,))
    if any(type(w) is not str or name(w) != w for w in raw):
        raise ValueError("Namen müssen eindeutig sein.")
    slots = {w.lower(): role for w, role in zip(raw, ROLES)}
    if len(slots) != len(raw) or any(words.count(w) != 1 for w in slots):
        raise ValueError("Jeder Rollenname muss verschieden sein und genau einmal vorkommen.")
    form = Form(lesson.action, lesson.kind, tuple(slots.get(w, w) for w in words))
    form.validate()
    if form.match(words) != lesson:
        raise ValueError("Die Bedeutung stimmt nicht mit den Rollen überein.")
    return form


def _changes(source, target):
    """Describe an observed alternation in coordinates of the shared pivot."""
    return tuple((i, j, target[a:b]) for op, i, j, a, b in
                 SequenceMatcher(None, source, target, autojunk=False).get_opcodes()
                 if op != "equal")


def _transport(pivot, moved, change):
    """Move a learned lexical alternative with a uniquely tracked constituent."""
    if len(change) != 1:
        return None
    start, end, new = change[0]
    old = pivot[start:end]
    if not old or not new or any(t in ROLES for t in old + new):
        return None

    def positions(words):
        return [i for i in range(len(words) - len(old) + 1) if words[i:i + len(old)] == old]

    indices = positions(moved)
    if len(indices) != 1 or len(positions(pivot)) != 1:
        return None
    i = indices[0]
    return moved[:i] + new + moved[i + len(old):]


def _combine(pivot, left, a, right, b):
    # A pure reordering is a permutation of the exact tokens and roles.
    order_a = sorted(pivot) == sorted(left)
    order_b = sorted(pivot) == sorted(right)
    if order_a and order_b:
        return None
    if order_a:
        return _transport(pivot, left, b)
    if order_b:
        return _transport(pivot, right, a)
    # A modifier at either edge of a substitution might refer to the
    # very phrase being replaced. Do not silently combine such edits.
    for i, j, _ in a:
        for x, y, _ in b:
            if (i == j and x <= i <= y) or (x == y and i <= x <= j):
                return None
    stop = 0
    out = []
    for start, end, new in sorted((*a, *b)):
        if start < stop:
            return None
        out.extend(pivot[stop:start])
        out.extend(new)
        stop = end
    return tuple(out) + pivot[stop:]


def _expand(forms, blocked, combine=_combine):
    """One induction step. Never treat a generated form as new supervision."""
    groups = {}
    seen = set(forms)
    for rule in forms:
        groups.setdefault((rule.action, rule.kind), []).append(rule)
    for group in groups.values():
        if len(group) > MAX_GROUP:
            raise ValueError("Zu viele Formen derselben Bedeutungsklasse.")
        if len(group) < 3:
            continue
        for base in group:
            alternatives = [(rule, _changes(base.pattern, rule.pattern))
                            for rule in group if rule != base]
            for (a, edit_a), (b, edit_b) in combinations(alternatives, 2):
                merged = combine(base.pattern, a.pattern, edit_a, b.pattern, edit_b)
                if merged is None:
                    continue
                new = Form(base.action, base.kind, merged)
                if new in seen or new.fingerprint in blocked:
                    continue
                try:
                    new.validate()
                except ValueError:
                    continue
                seen.add(new)
                if len(seen) > MAX_PATHS:
                    raise ValueError("Zu viele abgeleitete Kombinationen.")
                yield new, (base, a, b)


@dataclass(frozen=True)
class Reading:
    result: Lesson | None
    source: str
    evidence: tuple = ()


class Grammar:
    """Immutable updates and disposable, deterministic derivations."""

    format_id = "PT06L-1"
    combine = staticmethod(_combine)

    def __init__(self, forms=(), blocked=()):
        self.forms = tuple(sorted(forms))
        self.blocked = frozenset(blocked)
        if len(self.forms) > MAX_FORMS or len(self.blocked) > MAX_FORMS:
            raise ValueError("Grenze für Sprachbeispiele erreicht.")
        if any(not re.fullmatch("[0-9a-f]{64}", s) for s in self.blocked):
            raise ValueError("Ungültige Sperre.")
        seen = set()
        self._index = {}
        for f in self.forms:
            f.validate()
            if f.shape in seen or f.fingerprint in self.blocked:
                raise ValueError("Dieselbe Satzform hätte mehrere Bedeutungen.")
            seen.add(f.shape)
            self._index.setdefault(len(f.pattern), []).append((f, (f,)))
        for rule, proof in _expand(self.forms, self.blocked, self.combine):
            self._index.setdefault(len(rule.pattern), []).append((rule, proof))

    @classmethod
    def fit(cls, pairs):
        return cls(set(align(text, lesson) for text, lesson in pairs))

    def teach(self, text, lesson, *, replace=False):
        f = align(text, lesson)
        prior = [p for p in self.forms if p.shape == f.shape]
        if replace and not prior:
            raise ValueError("Keine direkt unterrichtete Form zum Ändern.")
        if prior and prior[0] != f and not replace:
            raise ValueError("Andere Bedeutung vorhanden. Bitte die Form explizit ändern.")
        forms = set(self.forms).difference(prior) | {f}
        return type(self)(forms, self.blocked - {f.fingerprint})

    def _matches(self, text, *, combine=True):
        words = tokens(text)
        for f, proof in self._index.get(len(words), ()):
            if not combine and len(proof) > 1:
                continue
            result = f.match(words)
            if result is not None:
                yield f, proof, result

    def forget(self, text):
        matches = {f for f, _, _ in self._matches(text)}
        if not matches or len({f.shape for f in matches}) != 1:
            raise ValueError("Keine eindeutige gelernte Form gefunden.")
        # A re-derived alternative must not resurrect the revoked construction.
        return type(self)(set(self.forms) - matches,
                          self.blocked | {f.fingerprint for f in matches})

    def read(self, text, *, combine=True):
        try:
            matches = list(self._matches(text, combine=combine))
        except ValueError:
            return Reading(None, "blocked")
        if not matches:
            return Reading(None, "unknown")
        if len({q for _, _, q in matches}) != 1:
            return Reading(None, "ambiguous")
        _, proof, q = matches[0]
        return Reading(q, "direct" if len(proof) == 1 else "composed", proof)

    def predict(self, text, *, combine=True):
        return self.read(text, combine=combine).result

    def dumps(self):
        body = dict(format=self.format_id, forms=[(f.action, f.kind, f.pattern) for f in self.forms],
                    blocked=sorted(self.blocked))
        return canonical(dict(grammar=body, sha256=sha256(canonical(body)).hexdigest())) + b"\n"

    @classmethod
    def loads(cls, raw):
        if type(raw) is not bytes or len(raw) > MAX_BYTES:
            raise ValueError("Ungültige Größe des Sprachprofils.")
        try:
            body = json.loads(raw)["grammar"]
            forms = [Form(a, k, tuple(p)) for a, k, p in body["forms"]]
            result = cls(forms, body["blocked"])
            if result.dumps() != raw:
                raise ValueError
            return result
        except (AttributeError, IndexError, KeyError, TypeError, RecursionError, ValueError) as exc:
            raise ValueError("Sprachprofil beschädigt oder falsche Version.") from exc
