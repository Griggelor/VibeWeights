"""Public inputs for the N61 blind validation."""
from hashlib import sha256
from random import Random

NAMES = ("apple", "pear", "plum", "peach", "fig", "grape")
RULES = (
    "Is the pear ripe with both the fig and the apple unripe?",
    "Is the peach ripe, or are both the plum and the grape ripe, or both conditions true?",
    "If the plum is ripe, answer this question: Is exactly one of the apple "
    "and the peach ripe? Otherwise, answer this question: Is the fig unripe?",
    "Are exactly two of the pear, plum, grape and fig ripe?",
    "Condition one: The apple and grape are both ripe. Condition two: The pear "
    "and peach are both unripe. Is at least one condition true?",
    "Are the peach and fig in the same state of ripeness AND at least one of "
    "the plum and pear ripe?",
    "If the apple is ripe, answer this question: Are at least two of the grape, "
    "peach and fig ripe? Otherwise, answer this question: Is the pear ripe "
    "and the plum unripe?",
    "The left bowl holds the apple and pear. The middle bowl holds the plum "
    "and peach. The right bowl holds the fig and grape. Does at least one of "
    "the two outer bowls have more ripe fruits than the middle bowl?",
)


def split():
    pairs = list(range(32))
    # First seed from 61000 with both classes in every part for each rule.
    Random(61003).shuffle(pairs)
    words = [f"{n:06b}" for p in pairs for n in (p, 63 - p)]
    return words[:24], words[24:32], words[32:]


def questions():
    rows = []
    teach = split()[0]
    for i, rule in enumerate(RULES):
        for x in teach:
            data = ", ".join(f"{name} {'ripe' if bit == '1' else 'unripe'}"
                             for name, bit in zip(NAMES, x, strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Fruit: apple ripe, fig unripe.\nIs the apple ripe?\nAnswer: B\n"
                      "Fruit: apple unripe, fig ripe.\nIs the apple ripe?\nAnswer: A\n"
                      f"Fruit: {data}.\n{rule}\nAnswer:")
            rows.append((f"w{i}", x, prompt))
    return rows


def signature():
    return sha256("\n".join(p for _, _, p in questions()).encode()).hexdigest()
