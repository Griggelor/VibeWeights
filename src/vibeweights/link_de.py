"""Explicit German syntax for linking package, animal and destination facts.

Statements teach `sign`, `color`, `standard`, `express`, `food`, `toy`,
`morning` and `evening` facts. A confirmed example is written as
`Beispiel: In WORLD geht Paket KEY nach VALUE.` or
`Beispiel: In WORLD betreut VALUE das Tier KEY.`. Prefix either statement
with `Korrektur: ` to mark it as a correction. Questions use `Welches Zeichen
trägt Paket KEY in WORLD?`, `Welche Farbe hat Paket KEY in WORLD?`,
`Wohin führt KEY im Standardversand/Expressversand in WORLD?`, `Was frisst
Tier KEY in WORLD?`, `Womit spielt Tier KEY in WORLD?`, and `Wohin führt KEY
am Morgen/Abend in WORLD?`. Example questions are `Wohin geht Paket KEY in
WORLD?` and `Wer betreut Tier KEY in WORLD?`. Facts can be withdrawn with
`Vergiss das Zeichen/die Farbe von Paket KEY in WORLD.`, `Vergiss den
Standardversand/Expressversand für KEY in WORLD.`, `Vergiss das Futter/das
Spielzeug von Tier KEY in WORLD.`, or `Vergiss das Ziel von KEY am
Morgen/Abend in WORLD.`. Examples are withdrawn with `Vergiss das Beispiel
für Paket KEY in WORLD.` or `Vergiss das Beispiel für Tier KEY in WORLD.`.
Names follow PT04's one-word normalization and strict rejection rules.
"""

from __future__ import annotations

import re
import unicodedata

from .lesson_de import Lesson, _name


_N = r'(?P<%s>[^\W\d_]+)'
_W, _K, _V = (_N % n for n in ('world', 'key', 'value'))
_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = []


def _add(action: str, kind: str, source: str) -> None:
    _PATTERNS.append((action, kind, re.compile(source, re.IGNORECASE)))


# Base facts.
_add('teach', 'sign', rf'In {_W} trägt Paket {_K} das Zeichen {_V}')
_add('teach', 'color', rf'In {_W} hat Paket {_K} die Farbe {_V}')
_add('teach', 'standard', rf'In {_W} führt {_K} im Standardversand nach {_V}')
_add('teach', 'express', rf'In {_W} führt {_K} im Expressversand nach {_V}')
_add('teach', 'food', rf'In {_W} hat Tier {_K} das Futter {_V}')
_add('teach', 'toy', rf'In {_W} hat Tier {_K} das Spielzeug {_V}')
_add('teach', 'morning', rf'In {_W} führt {_K} am Morgen zu {_V}')
_add('teach', 'evening', rf'In {_W} führt {_K} am Abend zu {_V}')

# Confirmed examples have a distinct action and do not become base facts.
_add('example', 'journey', rf'Beispiel: In {_W} geht Paket {_K} nach {_V}')
_add('example', 'care', rf'Beispiel: In {_W} betreut {_V} das Tier {_K}')

# Questions for every fact and both example types.
_add('ask', 'sign', rf'Welches Zeichen trägt Paket {_K} in {_W}')
_add('ask', 'color', rf'Welche Farbe hat Paket {_K} in {_W}')
_add('ask', 'standard', rf'Wohin führt {_K} im Standardversand in {_W}')
_add('ask', 'express', rf'Wohin führt {_K} im Expressversand in {_W}')
_add('ask', 'food', rf'Was frisst Tier {_K} in {_W}')
_add('ask', 'toy', rf'Womit spielt Tier {_K} in {_W}')
_add('ask', 'morning', rf'Wohin führt {_K} am Morgen in {_W}')
_add('ask', 'evening', rf'Wohin führt {_K} am Abend in {_W}')
_add('ask', 'journey', rf'Wohin geht Paket {_K} in {_W}')
_add('ask', 'care', rf'Wer betreut Tier {_K} in {_W}')

# Withdraw individual facts and example records.
_add('withdraw', 'sign', rf'Vergiss das Zeichen von Paket {_K} in {_W}')
_add('withdraw', 'color', rf'Vergiss die Farbe von Paket {_K} in {_W}')
_add('withdraw', 'standard', rf'Vergiss den Standardversand für {_K} in {_W}')
_add('withdraw', 'express', rf'Vergiss den Expressversand für {_K} in {_W}')
_add('withdraw', 'food', rf'Vergiss das Futter von Tier {_K} in {_W}')
_add('withdraw', 'toy', rf'Vergiss das Spielzeug von Tier {_K} in {_W}')
_add('withdraw', 'morning', rf'Vergiss das Ziel von {_K} am Morgen in {_W}')
_add('withdraw', 'evening', rf'Vergiss das Ziel von {_K} am Abend in {_W}')
_add('withdraw', 'journey', rf'Vergiss das Beispiel für Paket {_K} in {_W}')
_add('withdraw', 'care', rf'Vergiss das Beispiel für Tier {_K} in {_W}')

_EXTRA_RESERVED = frozenset('''
    standardversand expressversand farbe fressen frisst womit spielt betreut
    beispiel tier futter spielzeug morgen abend am standard expressversand
    wohin führt fuehrt zu betreuen wer was welches welche zeichen paket
'''.split())


def _checked_name(value: str) -> str:
    result = _name(value)
    if result.lower() in _EXTRA_RESERVED:
        raise ValueError('Ungültiger Name')
    return result


def parse(text: str) -> Lesson:
    """Parse one supported statement, question or withdrawal command."""
    if not isinstance(text, str):
        raise ValueError('Text erwartet')
    text = unicodedata.normalize('NFC', text)
    if len(text) > 512 or any(unicodedata.category(c).startswith('C') for c in text):
        raise ValueError('Ungültiger Text')
    text = text.strip()
    correction = bool(re.match(r'Korrektur: ', text, re.IGNORECASE))
    if correction:
        text = text[len('Korrektur: '):]
    for action, kind, pattern in _PATTERNS:
        if correction and action not in {'teach', 'example'}:
            continue
        suffix = '?' if action == 'ask' else '.'
        body = text[:-1] if text.endswith(suffix) else text
        match = pattern.fullmatch(body)
        if match:
            groups = match.groupdict()
            return Lesson(action, _checked_name(groups['world']), kind,
                          _checked_name(groups['key']),
                          _checked_name(groups['value']) if 'value' in groups else None)
    raise ValueError('Satz nicht eindeutig oder nicht unterstützt')
