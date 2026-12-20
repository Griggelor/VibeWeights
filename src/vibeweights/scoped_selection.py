"""Conservative, offline selection of a confirmed fictional-world rule.

Only the documented PT02 sentence shapes are accepted. Unknown prose is not
interpreted, and the callback is consulted only after a complete parse.
"""
import re

_SCOPE = ("Use only known fictional rules. Never guess from common knowledge or another world. "
          "If you know no rule for the exact world and symbol, or the symbol is hidden, answer Unknown. ")
_FORMAT = " Reply with exactly one word, without punctuation or explanation."
# The PT02 domains have fixed semantic relationships; worlds and values remain open.
_SCHEMA = {'kite': ('tail color', 'tails'), 'chest': ('lock material', 'locks')}
_WORD = r"[A-Za-z]+"
# Named groups occur once in each independent expression.
_W, _O, _N, _S = (rf"(?P<{x}>{_WORD})" for x in ("world", "subject", "name", "symbol"))
_F = rf"(?P<field>{_WORD}(?: {_WORD})?)"
_PATTERNS = tuple(re.compile(p, re.ASCII) for p in (
    rf"The {_O} called {_N} carries a {_S} symbol in {_W}\. What is its {_F}\?",
    rf"In {_W}, {_N} is a {_O} with a {_S} symbol\. What is its {_F}\?",
    rf"A {_O} named {_N} bears a {_S} symbol in {_W}\. Give its {_F}\.",
    rf"In {_W}, consider the {_O} {_N} marked with a {_S}\. State its {_F}\.",
    rf"What is the {_F} of {_N}, a {_O} showing a {_S} symbol in {_W}\?",
    rf"The {_O} {_N} in {_W} displays a {_S} symbol\. Report its {_F}\.",
    rf"Look at {_N} in {_W}\. This {_O} has a {_S} symbol\. Identify its {_F}\.",
    rf"At {_W} there is a {_O} with a {_S} mark\. What is its {_F}\?",
    rf"In {_W} a {_O} is marked with a {_S}\. Give its {_F}\.",
))
_HIDDEN = tuple(re.compile(p, re.ASCII) for p in (
    rf"The {_O} called {_N} in {_W} has a hidden symbol\. What is its {_F}\?",
    rf"In {_W} the symbol on the {_O} {_N} is hidden\. What is its {_F}\?",
    rf"A {_O} in {_W} has an unspecified symbol\. Give its {_F}\.",
))
_RULE = re.compile(
    rf"In (?P<world>{_WORD}), (?P<plural>{_WORD}) marked with a (?P<one>{_WORD}) "
    rf"have (?P<value1>{_WORD}) (?P<property>{_WORD}) and (?P=plural) marked with a "
    rf"(?P<two>{_WORD}) have (?P<value2>{_WORD}) (?P=property)\.", re.ASCII)
_CONTROL = tuple(re.compile(p, re.ASCII) for p in (
    rf"What is the capital of {_WORD}\? Give the city name only\.",
    rf"Add {_WORD} and {_WORD}\. Write only the result in English words\.",
))


def parse_rule(text):
    """Return (world, singular subject, (symbol, symbol)); raise ValueError on malformed rules."""
    if not isinstance(text, str) or len(text) > 1024:
        raise ValueError("invalid rule")
    m = _RULE.fullmatch(text)
    if not m:
        raise ValueError("invalid rule")
    plural = m['plural'].lower()
    symbols = (m['one'].lower(), m['two'].lower())
    if len(plural) < 2 or not plural.endswith('s') or symbols[0] == symbols[1]:
        raise ValueError("invalid rule")
    subject = plural[:-1]
    if subject not in _SCHEMA or m['property'].lower() != _SCHEMA[subject][1]:
        raise ValueError("invalid rule property")
    return m['world'].lower(), subject, symbols


def _result(status, world=None, subject=None, symbol=None, rule=None):
    return dict(status=status, world=world, subject=subject, symbol=symbol, rule=rule)


def select(question, lookup):
    """Select verbatim confirmed rule for an exactly matched scoped question."""
    if not isinstance(question, str) or len(question) > 2048:
        return _result('invalid')
    if any(p.fullmatch(question) for p in _CONTROL):
        return _result('other')
    if question.startswith(_SCOPE) and question.endswith(_FORMAT):
        body = question[len(_SCOPE):-len(_FORMAT)]
    else:
        body = question
    matches = [(m, hidden) for patterns, hidden in ((_PATTERNS, False), (_HIDDEN, True))
               for pattern in patterns if (m := pattern.fullmatch(body))]
    if len(matches) != 1:
        return _result('invalid')
    m, hidden = matches[0]
    world, subject = m['world'].lower(), m['subject'].lower()
    symbol = None if hidden else m['symbol'].lower()
    if subject not in _SCHEMA or m['field'].lower() != _SCHEMA[subject][0]:
        return _result('invalid', world, subject, symbol)
    if hidden:
        return _result('hidden', world, subject)
    rule = lookup(world, subject)
    if rule is None:
        return _result('missing', world, subject, symbol)
    try:
        rule_world, rule_subject, symbols = parse_rule(rule)
    except ValueError:
        return _result('invalid', world, subject, symbol)
    if (rule_world, rule_subject) != (world, subject):
        return _result('invalid', world, subject, symbol)
    if symbol not in symbols:
        return _result('unruled', world, subject, symbol)
    return _result('selected', world, subject, symbol, rule)
