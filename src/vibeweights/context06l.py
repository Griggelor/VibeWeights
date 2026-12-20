"""Infer a construction by contrasting two observations against local weights.

No reference sentence or relation label is passed to the learner. A question
demonstration supplies its known answer. An assertion supplies only its text.
"""
from dataclasses import dataclass
from itertools import permutations
import re

from .induction06l import align, tokens
from .lesson_de import Lesson
from .link_weights import KINDS, PATHS
from .phrasing06 import clean, name


@dataclass(frozen=True)
class Observation:
    text: str
    answer: str | None = None

    @classmethod
    def from_turn(cls, text):
        match = re.fullmatch(r"beobachtung(?: mit antwort ([a-zäöüß]+))?: (.+)", clean(text))
        if not match:
            raise ValueError("Bitte eine Beobachtung mit vollständigem Satz angeben.")
        answer = name(match[1]) if match[1] else None
        words = tokens(match[2])
        if (words[-1] == "?") != (answer is not None):
            raise ValueError("Fragen brauchen Fragezeichen und eine bekannte Antwort.")
        return cls(match[2], answer)


def candidates(model, first, second):
    """Return all joint interpretations. The order of the pairs has no weight."""
    a, b = tokens(first.text), tokens(second.text)
    question = first.answer is not None
    if len(a) != len(b) or question != (second.answer is not None):
        return ()
    changes = [i for i in range(len(a)) if a[i] != b[i]]
    if len(changes) != (2 if question else 3):
        return ()
    found = []
    for order in permutations(changes):
        try:
            values = [tuple(name(words[i]) for i in order) for words in (a, b)]
        except ValueError:
            continue
        if any(len(set(v)) != len(order) for v in values):
            continue
        for kind in KINDS:
            if not question and kind in PATHS:
                continue
            pair = []
            for obs, roles in zip((first, second), values, strict=True):
                if question:
                    q = Lesson("ask", roles[0], kind, roles[1])
                    if model.answer(q) != obs.answer:
                        break
                else:
                    q = Lesson("teach", roles[0], kind, roles[1], roles[2])
                    if model.current(q) != q.value:
                        break
                pair.append(q)
            if len(pair) == 2:
                try:
                    if align(first.text, pair[0]) == align(second.text, pair[1]):
                        found.append(tuple(pair))
                except ValueError:
                    continue
    return tuple(found)
