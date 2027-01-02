"""Private examiner for N63. On is 1 and off is 0."""


def truth(i, x):
    if type(i) is not int or i not in range(8):
        raise ValueError("invalid rule index")
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("expected six binary digits")
    red, blue, green, white, black, yellow = map(int, x)
    return int((
        red + green + black >= 2,
        blue and yellow and not white and not green,
        red + white + yellow == 1,
        (blue and black) if white else (red or green),
        red + blue == black + yellow,
        blue + green + white + black + yellow == 3,
        (red != blue) and (green != white) and (black != yellow),
        red + blue + green > white + black + yellow,
    )[i])
