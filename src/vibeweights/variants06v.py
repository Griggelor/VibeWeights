"""PT06V. Learn two surface variants from a shared relation in local facts.

Similarity is a gate on pairs of *demonstrations*, never a fuzzy decoder.
There are no facts from another user or from a social journal in this path.
"""
from collections import Counter
from itertools import product

from .apprentice06l import Apprentice, HELP, describe, main, render, understand
from .context06l import Observation, candidates
from .induction06l import Grammar, ROLES, _combine, _transport, align, tokens
from .lesson_de import Lesson
from .link_weights import KINDS, PATHS

_SEPARATORS = {",", ":"}
_ARTICLES = set("der die das den dem des ein eine einer eines einem einen".split())
_ENDINGS = ("e", "en", "es", "em", "er", "n", "s", "t", "et", "st")


def _moves(base, other):
    def core(seq):
        return tuple(t for t in seq if t not in _SEPARATORS)
    a, b = core(base), core(other)
    return (a != b and sorted(a) == sorted(b)
            and max(len(base) - len(a), len(other) - len(b)) <= 1)


def combine_variants(base, left, a, right, b):
    # A moved construction keeps its own exact punctuation. A lexical
    # alternative cannot carry a role, a sentence boundary or a separator.
    x, y = _moves(base, left), _moves(base, right)
    if x != y:
        moved, edit = (left, b) if x else (right, a)
        if len(edit) == 1:
            i, j, new = edit[0]
            if all(word.isalpha() for word in base[i:j] + new):
                return _transport(base, moved, edit)
    return _combine(base, left, a, right, b)


class VariantGrammar(Grammar):
    format_id = "PT06V-1"
    combine = staticmethod(combine_variants)


def _stems(word):
    # Only use a small bounded suffix comparison in the paired lesson.
    return {word} | {word[:-len(e)] for e in _ENDINGS
                     if word.endswith(e) and len(word) - len(e) >= 3}


def _related(x, y):
    return x == y or (x.isalpha() and y.isalpha() and bool(_stems(x) & _stems(y)))


def _possessive(pattern, other):
    # Only abstract the case marker if the other demonstration attests
    # a matching genitive noun group, including any intervening adjectives.
    candidates = []
    for i, t in enumerate(pattern):
        if t in ("vom", "am", "im", "beim", "zum"):
            size, article = 1, "des"
        elif (t in ("von", "an", "auf", "in", "bei", "zu") and i+1 < len(pattern)
              and pattern[i+1] in ("dem", "der")):
            size, article = 2, "des" if pattern[i+1] == "dem" else "der"
        else:
            continue
        for j, u in enumerate(other):
            if u != article:
                continue
            for n in (1, 2, 3):
                x, y = pattern[i+size:i+size+n], other[j+1:j+1+n]
                if (len(x) == len(y) == n and all(w.isalpha() for w in x+y)
                        and all(_related(a, b) for a, b in zip(x, y, strict=True))
                        and (article == "der" or y[-1].endswith("s"))):
                    candidates.append((i, size))
    if len(set(candidates)) != 1:
        return pattern
    i, size = candidates[0]
    return pattern[:i] + pattern[i+size:]


def _same_inventory(x, y):
    # Remove identical occurrences first. Do not decide a tie between two
    # different lexical stems. Roles and punctuation have no suffix variants.
    left, right = Counter(x), Counter(y)
    remaining = list((right-left).elements())
    for word in (left-right).elements():
        options = {u for u in remaining if _related(word, u)}
        if len(options) != 1:
            return False
        remaining.remove(options.pop())
    return not remaining


def compatible(a, b):
    def core(pattern, other):
        p = _possessive(pattern, other)
        if p.count("–") == 2 and other.count(",") == 2:
            dashes = [i for i, t in enumerate(p) if t == "–"]
            commas = [i for i, t in enumerate(other) if t == ","]
            inside = p[dashes[0]+1:dashes[1]]
            if inside and inside == other[commas[0]+1:commas[1]]:
                p = tuple(t for t in p if t != "–")
        return [t for t in p if t not in _ARTICLES and t not in _SEPARATORS]
    x, y = core(a.pattern, b.pattern), core(b.pattern, a.pattern)
    if (a.kind, a.action) != (b.kind, b.action) or len(x) != len(y):
        return False
    if sum(t.isalpha() for t in x) < 2:
        return False
    # Identical surrounding words cannot explain a role swap. Moving a
    # constituent must move some lexical material or the slot positions.
    if all((t in ROLES and u in ROLES) or _related(t, u)
           for t, u in zip(x, y, strict=True)):
        return all(t == u for t, u in zip(x, y, strict=True) if t in ROLES)
    return _same_inventory(x, y) and _same_inventory(y, x)


def _ground(model, observation):
    words = tokens(observation.text)
    question = observation.answer is not None
    # Each bank has at most 64 addresses. Look up the output via the
    # weights. No enumeration of arbitrary name triples or of test labels.
    for kind, bank in zip(KINDS, model.banks, strict=True):
        if kind in PATHS:
            continue
        for world, _, key in bank.keys:
            if world.lower() not in words or key.lower() not in words:
                continue
            q = Lesson("ask", world, kind, key)
            value = model.answer(q)
            if value is None or (question and value != observation.answer):
                continue
            if not question:
                q = Lesson("teach", world, kind, key, value)
            try:
                form = align(observation.text, q)
            except ValueError:
                continue
            yield q, form


def paired(model, first, second):
    if (first.answer is None) != (second.answer is None):
        return
    # Never disambiguate by training order or by selecting the closest score.
    for (a, fa), (b, fb) in product(_ground(model, first), _ground(model, second)):
        if (a.world == b.world or a.key == b.key or
                (a.value is not None and a.value == b.value)):
            continue
        if compatible(fa, fb):
            yield a, b


class VariantApprentice(Apprentice):
    grammar_type = VariantGrammar
    session_id = "PT06V-session-1"
    title = "PT06V"
    help_text = ("Die zweite Beobachtung darf auch eine Variante derselben Beziehung "
                 "zeigen. Prüfe beide Lesarten vor dem Bestätigen.\n\n" + HELP)

    def _no_pair(self, first, second):
        return "Keine gemeinsame Bedeutung. Bitte zwei eindeutige Varianten zeigen."

    def _observe(self, first, cmd):
        if self.frozen:
            return "Dieses Modell beantwortet nur Fragen."
        second = Observation.from_turn(cmd)
        if first is None:
            self._observation = second
            return ("Bitte eine zweite Beobachtung derselben Beziehung mit anderen "
                    "Namen und anderer Welt zeigen. Nein bricht ab.")
        old = candidates(self.model, first, second)
        matches = set(old)
        for pair in paired(self.model, first, second):
            matches.add(pair)
            if len(matches) > 1:
                break
        if len(matches) > 1:
            return "Mehrere passende Bedeutungen. Keine Übernahme."
        if old:
            return super()._observe(first, cmd)
        if not matches:
            return self._no_pair(first, second)
        interpreted = tuple(zip((first, second), matches.pop(), strict=True))
        child = self.grammar
        preview = []
        for obs, item in interpreted:
            existing = understand(self.grammar, obs.text)
            if existing.source == "ambiguous" or existing.result not in (None, item):
                return "Widerspruch zu einer bekannten Form. Keine Übernahme."
            form = align(obs.text, item)
            preview.append(f"„{render(form)}“ ergibt {describe(item)}.")
            child = child.teach(obs.text, item)
        for obs, item in interpreted:
            if child.predict(obs.text) != item:
                return "Die Varianten wären nicht eindeutig."
        if child.forms == self.grammar.forms:
            return "Beide Varianten sind bereits bekannt."
        self._proposal = child, "Gelernt."
        return (" ".join(preview) + " Beide Formen für alle Welten im Profil bestätigen? "
                "Die Fakten bleiben gleich. Ja/Nein")


if __name__ == "__main__":
    main(VariantApprentice)
