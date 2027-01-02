"""Private examiner for the blind series. Ripe is 1, unripe is 0."""


def truth(i, x):
    if type(i) is not int or i not in range(8):
        raise ValueError("invalid rule index")
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("expected six binary digits")
    apple, pear, plum, peach, fig, grape = map(int, x)
    return int((
        pear and not (fig or apple),
        peach or (plum and grape),
        (apple != peach) if plum else not fig,
        pear + plum + grape + fig == 2,
        (apple and grape) or (not pear and not peach),
        (peach == fig) and (plum or pear),
        (grape + peach + fig > 1) if apple else (pear and not plum),
        (apple + pear > plum + peach) or (fig + grape > plum + peach),
    )[i])
