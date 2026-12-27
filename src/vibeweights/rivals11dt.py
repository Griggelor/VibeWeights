"""A matched word permutation can identify a local cue for excluding a name."""
from collections import Counter

from .assurance11do import Guarded, Veto, features


def learn(roles, names, asserted, denied):
    if (type(asserted) is not str or type(denied) is not str
            or Counter(asserted.split()) != Counter(denied.split())):
        raise ValueError('expected a word-preserving contrast')
    yes = features(roles, asserted, names)
    no = features(roles, denied, names)
    markers = set()
    for feature in no-yes:
        tokens = feature.split()
        if len(tokens) != 3 or '#' not in (tokens[0], tokens[-1]):
            continue
        fixed = tokens[1:] if tokens[0] == '#' else tokens[:-1]
        if all(w.isalpha() for w in fixed) and ' '.join(fixed) in yes:
            markers.add(feature)
    if not markers:
        raise ValueError('no transferable name contrast')
    return Veto(frozenset(markers))


def apply(parent, head):
    if type(parent) is not Guarded or type(head) is not Veto:
        raise ValueError('invalid reader or head')
    return Guarded(parent.reader, Veto(parent.veto.patterns | head.patterns), parent.solo)
