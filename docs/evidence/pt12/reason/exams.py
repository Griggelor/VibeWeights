"""Held-out whole problems. Only the examiner sees the targets."""

from decimal import Context, Decimal, Inexact, localcontext
from random import Random


def third(op, a, b):
    """Independent decimal arithmetic with one extra place for overflow."""
    with localcontext(Context(prec=max(len(a), len(b)) + 1, traps=[Inexact])):
        x, y = Decimal(a), Decimal(b)
        if op == "A":
            return str(x + y)
        if op == "B":
            return str(x + x + x + y)
        raise ValueError(op)


def _pairs(n):
    # Reuse operands across operations to expose operation confusion.
    high = "9" * n
    sparse = "1" + "0" * (n - 1)
    striped = "90" * (n // 2)
    special = [
        ("zero", sparse, "0"), ("zero", "0", sparse),
        ("chain", high, "1"), ("chain", "3" * n, "1"),
        ("overflow", high, high), ("overflow", high, "8" * n),
        ("order", striped, "1"), ("order", "1", striped),
    ]
    yield from special
    used = {(a, b) for _, a, b in special}
    rng = Random(12000 + n)

    def digits(width):
        return str(rng.randrange(10 ** (width - 1), 10 ** width))

    for i in range(100):
        short = rng.randrange(1, n)
        widths = [(n, n), (n, n), (short, n), (n, short)][i % 4]
        while True:
            a, b = map(digits, widths)
            # Exclude reserved two-digit lessons in both orders (A commutes).
            if widths == (2, 2) and (a[0] in "234567" or b[0] in "234567"):
                continue
            if (a, b) not in used and (b, a) not in used:
                break
        used.add((a, b))
        yield f"digits_{n}", a, b


def cases():
    """Yield group, operation, left, right, expected as strings."""
    for n in (2, 4, 8, 16, 32, 64):
        for group, a, b in _pairs(n):
            yield group, "A", a, b, str(int(a) + int(b))
            yield group, "B", a, b, str(3 * int(a) + int(b))
