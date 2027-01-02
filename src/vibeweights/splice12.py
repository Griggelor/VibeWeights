"""A small deterministic hypothesis space for transformations of two words.

A model is a JSON array containing one or two fragments. Each fragment is
``[source, slice, reverse]``; source is ``a`` or ``b``, and reverse is a
boolean. ``basis`` returns all supported models in increasing complexity.
The basis is a hypothesis space: choosing a model from examples is the caller's
responsibility, and a matching example does not guarantee generalization.
"""

# Order gives simpler slices precedence when complexity is equal.
_SLICES = ("all", "first1", "last1", "first2", "last2", "first3",
           "last3", "drop_first", "drop_last")
_REVERSE_SLICES = frozenset(("all", "first2", "last2", "first3", "last3"))


def _fragments():
    return [(source, part, reverse)
            for source in ("a", "b")
            for part in _SLICES
            for reverse in (False, True)
            if not reverse or part in _REVERSE_SLICES]


def _cost(fragment):
    _, part, reverse = fragment
    return (0 if part == "all" else 1) + int(reverse)


def basis():
    """Return 812 independent JSON-compatible models, simplest first.

    Returned lists are fresh on each call and may safely be edited by callers.
    Both fragments may refer to either input, including the same input twice.
    """
    fragments = _fragments()
    models = [(f,) for f in fragments]
    models.extend((f, g) for f in fragments for g in fragments)
    models.sort(key=lambda model: (sum(_cost(f) for f in model) + len(model) - 1,
                                   len(model), model))
    return [[list(fragment) for fragment in model] for model in models]


def infer(model, a: str, b: str) -> str:
    """Apply a supported model to two nonempty ASCII alphabetic words.

    Invalid inputs or models raise ValueError; slices follow Python semantics,
    including empty fragments for a one-letter word with a dropped endpoint.
    """
    for word in (a, b):
        if not isinstance(word, str) or not word or not word.isascii() or not word.isalpha():
            raise ValueError("inputs must be nonempty ASCII alphabetic words")
    if not isinstance(model, list) or not 1 <= len(model) <= 2:
        raise ValueError("model must contain one or two fragments")
    allowed = set(_fragments())
    result = []
    for fragment in model:
        if (not isinstance(fragment, list) or len(fragment) != 3
                or not isinstance(fragment[0], str) or not isinstance(fragment[1], str)
                or type(fragment[2]) is not bool
                or tuple(fragment) not in allowed):
            raise ValueError("invalid model fragment")
        source, part, reverse = fragment
        word = a if source == "a" else b
        if part == "all":
            value = word
        elif part.startswith("first"):
            value = word[:int(part[-1])]
        elif part.startswith("last"):
            value = word[-int(part[-1]):]
        elif part == "drop_first":
            value = word[1:]
        else:
            value = word[:-1]
        result.append(value[::-1] if reverse else value)
    return "".join(result)
