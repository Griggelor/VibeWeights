"""Isolated binary examiner. A closed door is 0 and an open door is 1."""


def truth(i, x):
    if type(i) is not int or not 0 <= i < 8:
        raise ValueError("invalid rule index")
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("expected six binary digits")
    kitchen, garage, attic, porch, cellar, office = map(int, x)
    return int((
        not cellar,
        kitchen == office,
        not (attic and porch),
        garage and not cellar,
        kitchen + porch + office == 1,
        attic + garage + office <= 1,
        (kitchen and cellar) if porch else not garage,
        attic + office > kitchen + garage,
    )[i])
