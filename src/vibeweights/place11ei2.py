"""An opt-in scope check for two coordinated at/by introductions."""
from dataclasses import replace

from .attribute11ea import _CONNECTORS


def _presence(prefix):
    # This optional grammar does not interpret e.g. 'looking at the tower'
    # as a location for the observer.
    if prefix[:1] == ('is',):
        prefix = prefix[1:]
    return prefix in ((), ('on', 'duty'), ('waiting',), ('standing',), ('seated',),
                      ('sitting',), ('posted',), ('stationed',), ('resting',))


_ADDITIONAL = frozenset(('behind', 'under', 'beside', 'near', 'above', 'below'))


def resolve(frame, *, extended=False):
    """Return (handled, shortened). Never silently relax a conflicting relation."""
    w, p = frame.tokens, frame.tokens.index('*')
    extra = extended and not _ADDITIONAL.isdisjoint(w)
    locations = {'at', 'by'}
    reserved = _CONNECTORS | {'*', '#'}
    if extra:
        locations.update(_ADDITIONAL)
        reserved |= _ADDITIONAL
    refs = [i for i in range(len(w)-2)
            if w[i] == 'the' and w[i+1] in ('one', 'person') and w[i+2] in locations]
    mixed = all(t in w for t in locations)
    named_places = [w[i+2] for i in range(len(w)-2)
                    if w[i] in locations and w[i+1] == 'the']
    if not refs or not (extra or mixed or len(named_places) >= 3):
        return False, None
    blocked = True, None
    if frame.blocked or len(refs) != 1:
        return blocked
    q, = refs
    if q+5 > len(w) or w[q+3] != 'the' or w[q+4] in reserved:
        return blocked
    # The named participant, predicate and reference form a contiguous clause.
    relative = False
    if q+5 == p and w[p+1:p+2] == ('#',):
        begin, end = q, p+2
    elif p and q == p+1 and w[p-1] == '#':
        begin, end = p-1, q+5
    elif q >= 4 and w[q-4:q] == ('it', 'is', '#', 'whom') and q+5 == p:
        # The fronted object is the only name in this clause. Moving it
        # past the verb cannot change the relative order of any two names.
        begin, end, relative = q-4, p+1, True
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
                or phrase[-1] in reserved
                or not (_presence(phrase[:-3]) or (extra and phrase[:-2] == ('is', 'up', 'near')))):
            return blocked
        places.append((phrase[-3], phrase[-1]))
    a, b = places
    if a[1] == b[1] or (w[q+2], w[q+4]) not in places:
        return blocked
    pair = ('#', 'as', a[1], 'and', '#', 'as', b[1])
    clause = w[begin:q]+('the', w[q+4])+w[q+5:end]
    if relative:
        clause = ('the', w[q+4], '*', '#')
    return True, replace(frame, tokens=pair+clause if front else clause+pair)
