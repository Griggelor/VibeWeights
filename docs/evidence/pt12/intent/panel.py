"""Fixed PT12N19 instructions and independent evaluation pairs."""
from docs.evidence.pt12.explore import judge

TEXT = (
    ("Add the two numbers.", "Return their sum.", "Increase the first number by the second."),
    ("Multiply both numbers together.", "Find their product.", "Return the first number times the second."),
    ("Double the sum of both numbers.", "Add the numbers and multiply the result by two.", "Sum twice the first and twice the second."),
    ("Multiply the first number by sixty and add the second.", "Add the second number to sixty times the first.", "Convert the first number of hours and the second number of minutes to total minutes."),
    ("Square the first number and add the second.", "Add the second number to the square of the first.", "Multiply the first by itself, then increase that product by the second."),
    ("Add three times the first number to twice the second.", "Triple the first, double the second and sum the results.", "Sum three copies of the first number and two of the second."),
    ("Multiply the numbers and add the first number to the product.", "Increase the second number by one and multiply that result by the first.", "Add the first number to the product of both numbers."),
    ("Return the maximum of the two numbers.", "Pick the greater value or their common value if equal.", "Sort the numbers in ascending order and return the last value."),
    ("Join the words in input order without spaces.", "Append the second word directly to the first.", "Write the first word immediately followed by the second with no separator."),
    ("Join the words in reverse order without spaces, preserving spelling.", "Append the first word directly to the second.", "Write the second word immediately followed by the first with no separator."),
    ("Join the first letters of both words in input order without spaces.", "Return the initial of the first word immediately followed by the initial of the second.", "Keep only the first letter of each word and concatenate them in order."),
    ("Join the first two letters of the first word to the last two of the second without spaces.", "Append the final two letters of the second word directly to the opening two of the first.", "Concatenate the two-letter prefix of the first word and the two-letter suffix of the second, in that order."),
    ("Reverse the letters of the first word only.", "Spell just the first word backwards.", "Return only the first word read from right to left."),
    ("Return the longer word, choosing the first on a tie.", "Pick the word with more letters or the first if lengths match.", "Return the second word only if strictly longer, otherwise the first."),
    ("Multiply the numbers and add the second number to the product.", "Increase the first number by one and multiply that result by the second.", "Add the second number to the product of both numbers."),
    ("Add twice the first number to three times the second.", "Double the first, triple the second and sum the results.", "Sum two copies of the first number and three of the second."),
    ("Return the minimum of the two numbers.", "Pick the lesser value or their common value if equal.", "Sort the numbers in ascending order and return the first value."),
    ("Reverse the letters of the second word only.", "Spell just the second word backwards.", "Return only the second word read from right to left."),
    ("Return the shorter word, choosing the first on a tie.", "Pick the word with fewer letters or the first if lengths match.", "Return the second word only if strictly shorter, otherwise the first."),
    ("Join the last letter of the first word to the first letter of the second without spaces.", "Append the initial of the second word directly to the final letter of the first.", "Return the first word's last letter immediately followed by the second word's first letter."),
    ("Return the absolute difference between the numbers.", "Subtract the minimum value from the maximum value.", "Find the distance between the two numbers on the number line."),
    ("Return only the first word's letters sorted alphabetically, keeping repeats and omitting spaces.", "Arrange all letters of just the first word from a to z in one string, including duplicates.", "Concatenate every letter of the first word alone in ascending alphabetical order, preserving multiplicity."),
)

_NUMBERS = (
    (0, 0), (0, 61), (61, 0), (30, 30), (99, 100), (100, 99),
    (30, 93), (93, 30), (144, 144), (104, 57), (57, 104), (66, 88),
    (35, 54), (98, 49), (82, 71), (43, 69), (70, 60), (45, 80),
    (121, 37), (33, 155), (79, 91), (113, 42), (97, 97), (84, 52),
    (58, 76), (89, 39), (73, 118), (109, 67), (50, 81), (62, 41),
)
_WORDS = (
    ("oak", "oak"), ("zoo", "ape"), ("ape", "zoo"), ("sleet", "birch"),
    ("birch", "sleet"), ("butterscotch", "yam"), ("yam", "butterscotch"),
    ("letter", "level"), ("radar", "balloon"), ("marble", "map"),
    ("yak", "puzzle"), ("coffee", "moon"), ("noon", "seashell"),
    ("twelve", "twin"), ("badger", "forest"), ("egg", "otter"),
    ("kayak", "owl"), ("plaid", "flannel"), ("tulip", "poppy"),
    ("snowfall", "leaf"), ("bee", "pineapple"), ("almanac", "apple"),
    ("iris", "sapphire"), ("tortoise", "eel"), ("crow", "magpie"),
    ("meerkat", "sun"), ("elm", "bamboo"), ("squirrel", "deer"),
    ("cocoa", "coconut"), ("breeze", "zigzag"),
)


def is_num(i: int) -> bool:
    if type(i) is not int or not 0 <= i < len(TEXT):
        raise ValueError(f"Unknown task {i!r}")
    return i < 8 or i in (14, 15, 16, 20)


def exam(i: int) -> list[tuple[str, str]]:
    if is_num(i):
        return [(str(a), str(b)) for a, b in _NUMBERS]
    return list(_WORDS)


def answer(i: int, x: tuple[str, str]) -> str:
    numeric = is_num(i)
    if i < 14:
        return judge.answer(i, x)
    if numeric:
        a, b = map(int, x)
        return str({14: a * b + b, 15: 2 * a + 3 * b, 16: min(a, b), 20: abs(a - b)}[i])
    first, second = x
    if i == 17:
        return second[::-1]
    if i == 18:
        return first if len(first) <= len(second) else second
    if i == 19:
        return first[-1] + second[0]
    return "".join(sorted(first))
