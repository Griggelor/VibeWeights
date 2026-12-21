"""Learn transferable two-quantity operators from controlled German evidence.

The input language is deliberately explicit: domain and event names are JSON
strings, so arbitrary names remain unambiguous.  Use ``evidence`` and
``question`` to produce its two sentence forms.  An observation describes one
kind of event repeated a positive number of times; its observed total change
must be divisible by that number.  A question contains one or more events.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict

_JSON_STRING = r'"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"'
_INTEGER = r'-?(?:0|[1-9][0-9]*)'
_POSITIVE = r'(?:[1-9][0-9]*)'
_PREFIX = rf'Im Bereich (?P<domain>{_JSON_STRING}) hat A (?P<a>{_INTEGER}) und B (?P<b>{_INTEGER})\. '
_OBSERVATION = re.compile(
    _PREFIX + rf'Dann wird (?P<verb>{_JSON_STRING}) (?P<n>{_POSITIVE})-mal ausgeführt\. '
    + rf'Danach hat A (?P<after_a>{_INTEGER}) und B (?P<after_b>{_INTEGER})\.'
)
_QUESTION = re.compile(_PREFIX + r'Was haben A und B nach diesen Schritten: (?P<steps>.+)\?')
_STEP = re.compile(rf'(?P<verb>{_JSON_STRING}) (?P<n>{_POSITIVE})-mal')


def _name(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Namen müssen nichtleere Zeichenketten sein')
    return json.dumps(value, ensure_ascii=True)


def _integer(value: int) -> int:
    if type(value) is not int:
        raise ValueError('Mengen müssen ganze Zahlen sein')
    return value


def _count(value: int) -> int:
    if _integer(value) <= 0:
        raise ValueError('Die Anzahl muss positiv sein')
    return value


def evidence(domain: str, verb: str, a: int, b: int, n: int, da: int, db: int) -> str:
    """Form an observation; ``da`` and ``db`` are changes per occurrence."""
    domain, verb = _name(domain), _name(verb)
    a, b, n, da, db = map(_integer, (a, b, n, da, db))
    _count(n)
    return (f'Im Bereich {domain} hat A {a} und B {b}. '
            f'Dann wird {verb} {n}-mal ausgeführt. '
            f'Danach hat A {a + n * da} und B {b + n * db}.')


def question(domain: str, a: int, b: int, steps: list[tuple[str, int]]) -> str:
    """Form a question with one or more (event, repetition count) pairs."""
    domain = _name(domain)
    a, b = _integer(a), _integer(b)
    if not steps:
        raise ValueError('Mindestens ein Schritt ist erforderlich')
    rendered = ', '.join(f'{_name(verb)} {_count(n)}-mal' for verb, n in steps)
    return f'Im Bereich {domain} hat A {a} und B {b}. Was haben A und B nach diesen Schritten: {rendered}?'


def _decode_name(raw: str) -> str | None:
    try:
        value = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    if not isinstance(value, str) or not value.strip():
        return None
    return value


def parse_question(text: str) -> tuple[str, int, int, list[tuple[str, int]]] | None:
    """Parse a controlled question, or return None for malformed input."""
    if not isinstance(text, str):
        return None
    match = _QUESTION.fullmatch(text)
    if match is None:
        return None
    domain = _decode_name(match['domain'])
    if domain is None:
        return None
    try:
        a, b = int(match['a']), int(match['b'])
        body = match['steps']
        steps = []
        pos = 0
        while pos < len(body):
            step = _STEP.match(body, pos)
            if step is None:
                return None
            verb = _decode_name(step['verb'])
            if verb is None:
                return None
            steps.append((verb, int(step['n'])))
            pos = step.end()
            if pos == len(body):
                break
            if body[pos:pos + 2] != ', ':
                return None
            pos += 2
            if pos == len(body):
                return None
        if not steps:
            return None
        return domain, a, b, steps
    except ValueError:
        return None


class Lexicon:
    """An order-independent evidence store of numerical event signatures."""

    def __init__(self) -> None:
        self._evidence: dict[str, set[tuple[str, int, int, int, int, int]]] = defaultdict(set)

    def observe(self, text: str) -> bool:
        if not isinstance(text, str):
            return False
        match = _OBSERVATION.fullmatch(text)
        if match is None:
            return False
        try:
            domain = _decode_name(match['domain'])
            verb = _decode_name(match['verb'])
            a, b, n, after_a, after_b = (int(match[k]) for k in ('a', 'b', 'n', 'after_a', 'after_b'))
        except ValueError:
            return False
        if domain is None or verb is None:
            return False
        change_a, change_b = after_a - a, after_b - b
        if change_a % n or change_b % n:
            return False
        self._evidence[verb].add((domain, a, b, n, after_a, after_b))
        return True

    def signature(self, verb: str) -> tuple[int, int] | None:
        if not isinstance(verb, str):
            return None
        samples = self._evidence.get(verb, ())
        signatures = {((end_a - a) // n, (end_b - b) // n)
                      for _, a, b, n, end_a, end_b in samples}
        return next(iter(signatures)) if len(signatures) == 1 else None

    def predict(self, text: str) -> tuple[int, int] | None:
        parsed = parse_question(text)
        if parsed is None:
            return None
        _, a, b, steps = parsed
        for verb, n in steps:
            signature = self.signature(verb)
            if signature is None:
                return None
            a += n * signature[0]
            b += n * signature[1]
        return a, b

    def state(self) -> dict:
        """Return canonical JSON-compatible observations, including provenance."""
        events = []
        for verb in sorted(self._evidence):
            sig = self.signature(verb)
            events.append({
                'verb': verb,
                'signature': list(sig) if sig is not None else None,
                'observations': [
                    {'domain': domain, 'before': [a, b], 'count': n, 'after': [end_a, end_b]}
                    for domain, a, b, n, end_a, end_b in sorted(self._evidence[verb])
                ],
            })
        return {'version': 1, 'events': events}
