"""Public inputs for the new six-bit panel. No examiner or capture code."""
from hashlib import sha256
from random import Random

NAMES = ("kitchen", "garage", "attic", "porch", "cellar", "office")
RULES = (
    "Is the cellar door closed?",
    "Are the kitchen and office doors in the same state?",
    "Is at least one of the attic and porch doors closed?",
    "Is the garage door open while the cellar door is closed?",
    "Is exactly one of the kitchen, porch and office doors open?",
    "Are at least two of the attic, garage and office doors closed?",
    "If the porch door is open, check whether the kitchen and cellar doors are both open. "
    "Otherwise check whether the garage door is closed. Does the check pass?",
    "Count the open doors in each pair. Are more doors open in the attic and office pair "
    "than in the kitchen and garage pair?",
)


def split():
    pairs = list(range(32))
    Random(124307).shuffle(pairs)
    words = [f"{n:06b}" for p in pairs for n in (p, 63 - p)]
    return words[:24], words[24:32], words[32:]


def questions():
    rows = []
    teach = split()[0]
    for i, rule in enumerate(RULES):
        for x in teach:
            data = ", ".join(f"{name} {'open' if bit == '1' else 'closed'}"
                             for name, bit in zip(NAMES, x, strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Doors: garage open, kitchen closed.\nIs the garage door open?\nAnswer: B\n"
                      "Doors: garage closed, kitchen open.\nIs the garage door open?\nAnswer: A\n"
                      f"Doors: {data}.\n{rule}\nAnswer:")
            rows.append((f"v{i}", x, prompt))
    return rows


def signature():
    return sha256("\n".join(p for _, _, p in questions()).encode()).hexdigest()
