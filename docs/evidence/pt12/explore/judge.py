"""Independent PT12N11 scoring oracle. No model or training imports."""

_NUM_CHECK = ((7, 4), (2, 6), (9, 8), (1, 5), (4, 3),
              (6, 9), (8, 3), (3, 5), (5, 1), (4, 8))
_NUM_EXAM = (
    (8, 6), (21, 93), (1, 9), (7, 2), (54, 6), (4, 5),
    (12, 38), (3, 1), (99, 81), (24, 9), (2, 8), (5, 4),
    (1, 67), (9, 6), (37, 46), (6, 7), (10, 4), (8, 9),
    (71, 29), (5, 3), (6, 1), (8, 57), (3, 7), (88, 52),
    (4, 9), (14, 99), (9, 5), (63, 2), (5, 8), (6, 23),
    (95, 13), (2, 4), (31, 76), (7, 6), (19, 84), (43, 18),
)
_WORD_CHECK = (
    ('plum', 'harbor'), ('basket', 'toy'), ('spoon', 'drum'),
    ('ink', 'violet'), ('clock', 'ant'), ('shell', 'garden'),
    ('bay', 'cream'), ('meadow', 'knot'), ('brick', 'lantern'), ('copper', 'bee'),
)
_WORD_EXAM = (
    ('ribbon', 'moss'), ('elk', 'peach'), ('frost', 'butterfly'),
    ('wheat', 'tin'), ('tunnel', 'pond'), ('sparrow', 'key'),
    ('ice', 'pencil'), ('pearl', 'rabbit'), ('fern', 'sailboat'),
    ('honey', 'nut'), ('jar', 'pillow'), ('castle', 'wing'),
    ('grape', 'umbrella'), ('river', 'ash'), ('violin', 'goat'),
    ('wax', 'mirror'), ('driftwood', 'cave'), ('bowl', 'elephant'),
    ('ocean', 'needle'), ('cherry', 'fig'), ('acorn', 'kite'),
    ('train', 'pumpkin'), ('van', 'candle'), ('cloud', 'rug'),
    ('gold', 'watermelon'), ('blanket', 'pen'), ('fireplace', 'clay'),
    ('hen', 'village'), ('tiger', 'salt'), ('seed', 'walnut'),
    ('pocket', 'bat'), ('rope', 'mountain'), ('zipper', 'hat'),
    ('soup', 'jacket'), ('log', 'envelope'), ('strawberry', 'cat'),
)


def _numeric(k: int) -> bool:
    if type(k) is not int or not 0 <= k < 14:
        raise ValueError(f'Unknown task {k!r}')
    return k < 8


def checks(k: int) -> list[tuple[str, str]]:
    if _numeric(k):
        return [(str(a), str(b)) for a, b in _NUM_CHECK]
    return list(_WORD_CHECK)


def exam(k: int) -> list[tuple[str, str]]:
    if _numeric(k):
        return [(str(a), str(b)) for a, b in _NUM_EXAM]
    return list(_WORD_EXAM)


def answer(k: int, x: tuple[str, str]) -> str:
    if _numeric(k):
        a, b = map(int, x)
        return str((a + b, a * b, 2 * (a + b), 60 * a + b,
                    a * a + b, 3 * a + 2 * b, a * b + a, max(a, b))[k])
    left, right = x
    return (left + right, right + left, left[0] + right[0],
            left[:2] + right[-2:], left[::-1],
            left if len(left) >= len(right) else right)[k - 8]
