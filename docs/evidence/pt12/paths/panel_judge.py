"""Isolated binary examiner. Full is 1 and empty is 0."""


def truth(i, x):
    if type(i) is not int or not 0 <= i < 12:
        raise ValueError("invalid rule index")
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("expected six binary digits")
    red, blue, green, gold, pink, white = map(int, x)
    return int((
        white,
        blue or gold,
        red != pink,
        not green or white,
        blue + pink + white == 2,
        red + green + gold + white >= 3,
        pink if gold else not blue,
        (red == white) and (blue != green),
        2 <= blue + green + gold + pink + white <= 3,
        (gold != pink) if white else (red == blue),
        red + blue + green > gold + pink + white,
        sum((red != green, blue != pink, gold != white)) >= 2,
    )[i])
