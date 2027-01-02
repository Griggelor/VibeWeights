"""Private examiner for the follow-up. A lit lamp is 1."""
def truth(i, x):
    if type(i) is not int or i not in range(8):
        raise ValueError("invalid rule index")
    if not isinstance(x, str) or len(x) != 6 or set(x) - {"0", "1"}:
        raise ValueError("expected six binary digits")
    pier, dock, cave, fort, hill, mill = map(int, x)
    return int((
        not pier,
        fort and mill,
        dock and (hill or cave),
        pier + fort == 1 and not mill,
        (hill and mill) or (pier and dock),
        (cave + dock + hill == 1) if mill else (fort != pier),
        (dock + mill == 2) != (hill + fort == 0),
        any(x[j:j+3] == '111' for j in range(4)),
    )[i])
