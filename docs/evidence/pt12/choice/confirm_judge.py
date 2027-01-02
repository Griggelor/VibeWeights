"""Independent examiner. Flying is 1 and perched is 0."""


def truth(i, x):
    if type(i) is not int or not 0 <= i < 8:
        raise ValueError("invalid rule index")
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("expected six binary digits")
    owl, crow, duck, hawk, swan, dove = map(int, x)
    return int((
        duck,
        not (crow or swan),
        owl == hawk == dove,
        swan and duck != crow,
        (duck or dove) if hawk else (owl or swan),
        crow + duck + dove == owl + swan + hawk,
        (owl and crow) or (duck and hawk) or (swan and dove),
        not (dove if crow == swan else hawk),
    )[i])
