"""Public inputs for the PT12N52 panel. No examiner dependency."""
from hashlib import sha256
from random import Random

NAMES = ("red", "blue", "green", "gold", "pink", "white")
RULES = (
    "Is the white cup full?",
    "Is at least one of the blue and gold cups full?",
    "Are the red and pink cups in different states?",
    "Is the green cup empty or the white cup full, or both?",
    "Are exactly two of the blue, pink and white cups full?",
    "Are at least three of the red, green, gold and white cups full?",
    "If the gold cup is full, answer this question: Is the pink cup full? "
    "Otherwise, answer this question: Is the blue cup empty?",
    "Do both conditions hold? The red and white cups are in the same state, "
    "and the blue and green cups are in different states.",
    "Among the blue, green, gold, pink and white cups, are exactly two or "
    "exactly three full?",
    "If the white cup is full, answer this question: Are the gold and pink cups "
    "in different states? Otherwise, answer this question: Are the red and blue "
    "cups in the same state?",
    "Tray one holds red, blue and green. Tray two holds gold, pink and white. "
    "Does tray one have more full cups than tray two?",
    "The pairs are red and green, blue and pink, gold and white. "
    "Do at least two pairs each contain exactly one full cup?",
)


def split():
    pairs = list(range(32))
    # First seed from 52000 with both classes in each partition for every rule.
    Random(52004).shuffle(pairs)
    words = [f"{n:06b}" for p in pairs for n in (p, 63 - p)]
    return words[:24], words[24:32], words[32:]


def questions():
    rows = []
    teach = split()[0]
    for i, rule in enumerate(RULES):
        for x in teach:
            data = ", ".join(f"{name} {'full' if bit == '1' else 'empty'}"
                             for name, bit in zip(NAMES, x, strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Cups: red full, blue empty.\nIs the red cup full?\nAnswer: B\n"
                      "Cups: red empty, blue full.\nIs the red cup full?\nAnswer: A\n"
                      f"Cups: {data}.\n{rule}\nAnswer:")
            rows.append((f"w{i}", x, prompt))
    return rows


def signature():
    return sha256("\n".join(p for _, _, p in questions()).encode()).hexdigest()
