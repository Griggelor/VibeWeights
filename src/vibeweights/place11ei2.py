"""An opt-in scope check for two coordinated at/by introductions."""
from dataclasses import replace

from .attribute11ea import _CONNECTORS


def resolve(frame):
    """Return (handled, shortened). Never silently relax a conflicting relation."""
    w, p = frame.tokens, frame.tokens.index('*')
    locations = ('at', 'by')
    refs = [i for i in range(len(w)-2)
            if w[i] == 'the' and w[i+1] in ('one', 'person') and w[i+2] in locations]
    if not refs or not all(t in w for t in locations):
        return False, None
    blocked = True, None
    if frame.blocked or len(refs) != 1:
        return blocked
    q, = refs
    if q+5 > len(w) or w[q+3] != 'the' or w[q+4] in _CONNECTORS | {'*', '#'}:
        return blocked
    # The named participant, predicate and reference form a contiguous clause.
    if q+5 == p and w[p+1:p+2] == ('#',):
        begin, end = q, p+2
    elif p and q == p+1 and w[p-1] == '#':
        begin, end = p-1, q+5
    else:
        return blocked
    if begin and end == len(w):
        intro, front = w[:begin], True
    elif not begin and end < len(w):
        intro, front = w[end:], False
    else:
        return blocked
    if intro.count('and') != 1 or intro.count('#') != 2:
        return blocked
    j = intro.index('and')
    left, right = intro[:j], intro[j+1:]
    if left.count('#') != 1 or right[:1] != ('#',):
        return blocked
    start = left.index('#')
    if left[:start] not in ((), ('with',), ('while',), ('when',)):
        return blocked
    places = []
    for phrase in (left[start+1:], right[1:]):
        if (len(phrase) < 3 or phrase[-3] not in locations or phrase[-2] != 'the'
                or phrase[-1] in _CONNECTORS | {'*', '#'}
                or any(t in locations for t in phrase[:-3])):
            return blocked
        places.append((phrase[-3], phrase[-1]))
    a, b = places
    if a[1] == b[1] or (w[q+2], w[q+4]) not in places:
        return blocked
    pair = ('#', 'as', a[1], 'and', '#', 'as', b[1])
    clause = w[begin:q]+('the', w[q+4])+w[q+5:end]
    return True, replace(frame, tokens=pair+clause if front else clause+pair)
