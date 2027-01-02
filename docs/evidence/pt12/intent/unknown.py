"""Blind open-set challenges for PT12N19. Run as a script to check separation."""

TEXT = (
    "Add both numbers, except return zero when they are equal.",
    "Return the larger number unless either is zero, in which case return zero.",
    "Convert the first number of minutes and second number of seconds to total whole minutes, discarding leftover seconds.",
    "Return the total price for the first number of items at the second price each, with one free item per complete group of ten.",
    "Return the average of both numbers rounded down to a whole number.",
    "Compute the perimeter of a square whose side is the larger of the two numbers.",
    "Return the last decimal digit of the product of the two numbers.",
    "Return the number of inclusive integer positions from the smaller number through the larger.",
    "Write the first decimal numeral immediately followed by the second, retaining a leading zero.",
    "Count how many distinct decimal digits appear in both numbers.",
    "Return the longer word, choosing the second word if lengths match.",
    "Join the words in input order without spaces, dropping the second word's first letter if it matches the last letter of the first word.",
    "Arrange the two whole words in alphabetical order and concatenate them without spaces.",
    "Return the shared starting substring of greatest length, or the empty string if none.",
    "Return the first word with all letters found in the second word removed.",
    "Return the total number of vowels across both words, counting only a, e, i, o and u.",
    "Join the words in input order without spaces, keeping only the first occurrence of each letter.",
    "Move the first letter of the second word to its end and return only that word.",
    "Interleave the words one letter at a time starting with the first word, then append any remaining letters.",
    "Return the distinct letters common to both words in alphabetical order without spaces.",
)


def answer(j: int, x: tuple[str, str]) -> str:
    if type(j) is not int or not 0 <= j < len(TEXT):
        raise ValueError(f"Unknown challenge {j!r}")
    left, right = x
    if j < 10:
        a, b = map(int, x)
        if j == 0:
            return str(0 if a == b else a + b)
        if j == 1:
            return str(max(a, b) if a and b else 0)
        if j == 2:
            return str(a + b // 60)
        if j == 3:
            return str((a - a // 10) * b)
        if j == 4:
            return str((a + b) // 2)
        if j == 5:
            return str(4 * max(a, b))
        if j == 6:
            return str(a * b % 10)
        if j == 7:
            return str(abs(a - b) + 1)
        if j == 8:
            return left + right
        return str(len(set(left) & set(right)))
    if j == 10:
        return left if len(left) > len(right) else right
    if j == 11:
        return left + (right[1:] if left[-1:] == right[:1] else right)
    if j == 12:
        return "".join(sorted(x))
    if j == 13:
        for index, (a, b) in enumerate(zip(left, right)):
            if a != b:
                return left[:index]
        return left[:min(len(left), len(right))]
    if j == 14:
        return "".join(c for c in left if c not in right)
    if j == 15:
        return str(sum(c in "aeiou" for c in left + right))
    if j == 16:
        return "".join(dict.fromkeys(left + right))
    if j == 17:
        return right[1:] + right[:1]
    if j == 18:
        n = min(len(left), len(right))
        return "".join(a + b for a, b in zip(left, right)) + left[n:] + right[n:]
    return "".join(sorted(set(left) & set(right)))


def selfcheck() -> None:
    import unittest
    from docs.evidence.pt12.intent import panel

    check = unittest.TestCase()
    check.assertEqual(len(TEXT), 20)
    check.assertEqual(len(set(TEXT)), 20)
    for start, sample in ((0, ("12", "125")), (10, ("pear", "peel"))):
        cases = panel.exam(0 if start == 0 else 8)
        signatures = {tuple(panel.answer(i, x) for x in cases)
                      for i in range(len(panel.TEXT)) if panel.is_num(i) == (start == 0)}
        expected = (("137", "125", "14", "1375", "68", "500", "0", "114", "12125", "2")
                    if start == 0 else
                    ("peel", "pearpeel", "pearpeel", "pe", "ar", "4", "pearl", "eelp", "ppeeaerl", "ep"))
        for j, value in enumerate(expected, start):
            check.assertEqual(answer(j, sample), value, j)
            signature = tuple(answer(j, x) for x in cases)
            check.assertNotIn(signature, signatures, j)
            signatures.add(signature)
    for j, x, value in ((0, ("30", "30"), "0"), (1, ("0", "37"), "0"),
                        (8, ("0", "0"), "00"), (11, ("owl", "log"), "owlog"),
                        (12, ("zoo", "ape"), "apezoo"), (13, ("egg", "eggplant"), "egg"),
                        (18, ("ox", "chair"), "ocxhair")):
        check.assertEqual(answer(j, x), value)
    for invalid in (-1, 20, None, True, 0.0, "0"):
        check.assertRaises(ValueError, answer, invalid, ("0", "0"))


if __name__ == "__main__":
    selfcheck()
