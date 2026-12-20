"""Conservative, explicit German grammar for package lessons.

Names are single alphabetic NFC words, up to 32 characters. They are
canonicalized with upper() on the first character and lower() on the rest;
ß is deliberately not folded to ss. No implicit world or referent is used.
Only the complete sentence patterns below are accepted.
"""

from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True)
class Lesson:
    action: str
    world: str
    kind: str
    key: str
    value: str | None = None


# Grammar words, pronouns and common negations cannot masquerade as names.
_RESERVED = frozenset('''
    in das der die den dem des ein eine einer einem einen eines paket pakete
    zeichen ziel mit nach trägt tragen hat haben ist sind geht gehen wohin
    welches welcher welche vergiss lösche von für korrektur nicht kein keine
    keinen keinem keines weder noch nie niemals ohne nur auch und oder aber
    ich du er sie es wir ihr sie ihnen ihn ihm uns euch man mein dein sein
    unser euer ihr hier dort da dies dieser diese dieses jenes etwas nichts
    unbekannt unbekannte unbekannter unbekanntes abbruch ende hilfe niemand irgendwo sonst ja nein bitte nun jetzt immer alles alle jeder jede jedes mehr als dann
'''.split())

# A word boundary is enforced by the surrounding literal grammar; _name also
# checks isalpha(), which excludes digits, underscores and combining marks.
_N = r'(?P<%s>[^\W\d_]+)'
_W, _K, _V = (_N % n for n in ('world', 'key', 'value'))


def _pattern(source: str) -> re.Pattern[str]:
    return re.compile(source, re.IGNORECASE)


# Statements permit an explicit correction prefix. It only changes how a
# caller may present a lesson, not its meaning in this syntax layer.
_PATTERNS = [
    ('teach', 'sign', _pattern(rf'In {_W} trägt Paket {_K} das Zeichen {_V}')),
    ('teach', 'sign', _pattern(rf'Paket {_K} trägt in {_W} das Zeichen {_V}')),
    ('teach', 'sign', _pattern(rf'Paket {_K} trägt das Zeichen {_V} in {_W}')),
    ('teach', 'sign', _pattern(rf'Paket {_K} hat in {_W} das Zeichen {_V}')),
    ('teach', 'sign', _pattern(rf'In {_W} hat Paket {_K} das Zeichen {_V}')),
    ('teach', 'route', _pattern(rf'In {_W} gehen Pakete mit {_K} nach {_V}')),
    ('teach', 'route', _pattern(rf'Pakete mit {_K} gehen in {_W} nach {_V}')),
    ('teach', 'route', _pattern(rf'Pakete mit {_K} gehen nach {_V} in {_W}')),
    ('ask', 'sign', _pattern(rf'Welches Zeichen trägt Paket {_K} in {_W}')),
    ('ask', 'sign', _pattern(rf'Welches Zeichen hat Paket {_K} in {_W}')),
    ('ask', 'sign', _pattern(rf'In {_W}: Welches Zeichen trägt Paket {_K}')),
    ('ask', 'sign', _pattern(rf'In {_W}: Welches Zeichen hat Paket {_K}')),
    ('ask', 'route', _pattern(rf'Wohin gehen Pakete mit {_K} in {_W}')),
    ('ask', 'route', _pattern(rf'In {_W}: Wohin gehen Pakete mit {_K}')),
    ('ask', 'journey', _pattern(rf'Wohin geht Paket {_K} in {_W}')),
    ('ask', 'journey', _pattern(rf'In {_W}: Wohin geht Paket {_K}')),
    ('withdraw', 'sign', _pattern(rf'Vergiss das Zeichen von Paket {_K} in {_W}')),
    ('withdraw', 'route', _pattern(rf'Vergiss das Ziel für {_K} in {_W}')),
]


def _name(value: str) -> str:
    if not re.fullmatch(r'[A-Za-zÄÖÜäöüßẞ]+', value) or value.lower() in _RESERVED or len(value) > 32:
        raise ValueError('Ungültiger Name')
    result = unicodedata.normalize('NFC', ('ẞ' if value[0] == 'ß' else value[0].upper()) + value[1:].lower())
    if len(result) > 32 or not result.isalpha() or result.lower() in _RESERVED:
        raise ValueError('Ungültiger Name')
    return result


def parse(text: str) -> Lesson:
    """Parse one explicit lesson or raise ValueError for unsupported input."""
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
        if correction and action != 'teach':
            continue
        # Terminal punctuation is optional, but question marks belong to
        # questions and full stops to statements or withdrawal commands.
        suffix = '?' if action == 'ask' else '.'
        body = text[:-1] if text.endswith(suffix) else text
        match = pattern.fullmatch(body)
        if match:
            groups = match.groupdict()
            return Lesson(action, _name(groups['world']), kind, _name(groups['key']),
                          _name(groups['value']) if 'value' in groups else None)
    raise ValueError('Satz nicht eindeutig oder nicht unterstützt')
