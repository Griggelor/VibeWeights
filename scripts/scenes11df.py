"""Directed DF observations. The case passed to a reader contains no labels."""
from itertools import product

from vibeweights.open11df import Case

if __package__:
    from .paraphrases11df import AMBIGUOUS, TOPICS
    from .relations11cz import YES, NO, OPEN, BOTH
else:
    from paraphrases11df import AMBIGUOUS, TOPICS
    from relations11cz import YES, NO, OPEN, BOTH


_SYNONYMS = frozenset(pair for _, a, x, b, y in TOPICS for pair in ((a, x), (b, y)))


def truth(pair):
    """Simulated response for an ordered (rule, observation) question."""
    rule, observation = pair
    return rule == observation or (rule, observation) in _SYNONYMS


def _rules(index, a, b):
    negative = bool(index % 2)
    return (("Pia", a, "Leo", negative), ("Pia", b, "Leo", not negative))


def _gold(case):
    # A set prevents two descriptions of the same event from adding a conclusion.
    consequences = {neg for actor, rule, other, neg in case.rules
                    for source, word, target in case.facts
                    if actor == source and other == target and truth((rule, word))}
    if not consequences:
        return OPEN
    if len(consequences) == 2:
        return BOTH
    return YES if case.negative in consequences else NO


def scenes():
    """Cross the direction of each fact independently with the query sign."""
    for i, (_, a, x, b, y) in enumerate(TOPICS):
        rules = _rules(i, a, b)
        _, _, u, _, v = TOPICS[(i + 5) % len(TOPICS)]
        forms = (
            ("pair", (x, y)), ("left", (x,)), ("right", (y,)),
            ("replace", (x, v)), ("extra", (x, y, v)), ("foreign", (u, v)),
            ("repeat", (a, x)), ("literal", (a, b)),
        )
        for kind, words in forms:
            for flips in product((False, True), repeat=len(words)):
                facts = tuple(("Leo", word, "Pia") if flip else ("Pia", word, "Leo")
                              for word, flip in zip(words, flips, strict=True))
                for negative in (False, True):
                    case = Case(rules, facts, negative)
                    yield kind, case, _gold(case)


def ambiguous():
    """Each reading enables one rule. The two readings give opposite answers."""
    for i, (a, b, word) in enumerate(AMBIGUOUS):
        for negative in (False, True):
            yield Case(_rules(i, a, b), (("Pia", word, "Leo"),), negative)
