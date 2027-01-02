"""Public inputs for the N63 switch series."""
from hashlib import sha256
from random import Random

NAMES = ("red", "blue", "green", "white", "black", "yellow")
RULES = (
    "Are at least two of the red, green and black switches on?",
    "Are the blue and yellow switches both on AND the white and green switches both off?",
    "Is exactly one of the red, white and yellow switches on?",
    "If the white switch is on, are both the blue and black switches on? "
    "Otherwise, is at least one of the red and green switches on?",
    "Group one is red and blue. Group two is black and yellow. Is the same number of switches on in both groups?",
    "Are exactly three of the blue, green, white, black and yellow switches on?",
    "The pairs are red with blue, green with white and black with yellow. "
    "Is exactly one switch in each pair on?",
    "The top row is red, blue and green. The bottom row is white, black and yellow. "
    "Are more switches on in the top row than in the bottom row?",
)


def split():
    pairs = list(range(32))
    # First seed from 63000 with both classes in every part for each rule.
    Random(63008).shuffle(pairs)
    words = [f"{n:06b}" for p in pairs for n in (p, 63 - p)]
    return words[:24], words[24:32], words[32:]


def questions():
    rows = []
    teach = split()[0]
    for i, rule in enumerate(RULES):
        for x in teach:
            data = ", ".join(f"{name} {'on' if bit == '1' else 'off'}"
                             for name, bit in zip(NAMES, x, strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Switches: red on, black off.\nIs the red switch on?\nAnswer: B\n"
                      "Switches: red off, black on.\nIs the red switch on?\nAnswer: A\n"
                      f"Switches: {data}.\n{rule}\nAnswer:")
            rows.append((f"w{i}", x, prompt))
    return rows


def signature():
    return sha256("\n".join(p for _, _, p in questions()).encode()).hexdigest()
