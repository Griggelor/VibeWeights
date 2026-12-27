"""Structured PT11CZ inputs and paired PT11DC observations in presentation order."""
from itertools import islice

import relations11cz as cz


def _fields(text):
    """Use only the two CZ grammars. Preserve the presented order of both lists."""
    if m := cz._DIRECT.fullmatch(text):
        first, left, second, right, one, two, query = m.groups()
    elif m := cz._ALTERNATE.fullmatch(text):
        one, two, left, first, right, second, query = m.groups()
    else:
        raise ValueError("outside the CZ grammar")
    # We discard outcome names only when the two rules and query refer to
    # the same proposition, with exactly one negated rule.
    def proposition(clause):
        return clause.replace(" will not ", " will ")

    if (proposition(left) != proposition(query) or proposition(right) != proposition(query)
            or left == right):
        raise ValueError("expected opposite consequences for one proposition")
    rules = ((*first.split(), " will not " in left), (*second.split(), " will not " in right))
    facts = (tuple(one.split()), tuple(two.split()))
    return rules, facts, " will not " in query


def rows():
    """Parallel to cases(), including held-out forms. Gold never enters parsing."""
    for split, text, gold in cz.cases():
        yield split, *_fields(text), gold


def challenge(topic):
    """Substitute verbs in the first complete CZ teaching topic, then reverse facts."""
    _, verb_a, synonym_a, verb_b, synonym_b = topic
    for split, rules, facts, query, gold in islice(rows(), 32):
        if split != "train":
            raise ValueError("expected a complete CZ training topic")
        a, b = rules
        x, y = facts
        conditions = ((a[0], verb_a, a[2], a[3]), (b[0], verb_b, b[2], b[3]))
        reports = ((x[0], synonym_a, x[2]), (y[0], synonym_b, y[2]))
        yield conditions, reports, query, gold, False
        yield conditions, reports[::-1], query, gold, True
