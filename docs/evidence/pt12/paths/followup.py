"""Public inputs for an independent follow-up."""
from hashlib import sha256
from random import Random

NAMES = ("pier", "dock", "cave", "fort", "hill", "mill")
RULES = (
    "Is the pier lamp dark?",
    "Are the fort and mill lamps both lit?",
    "Is the dock lamp lit with at least one of the hill and cave lamps lit?",
    "Is the mill lamp dark with exactly one of the pier and fort lamps lit?",
    "The pairs are hill and mill, pier and dock. Does at least one of these "
    "pairs have both lamps lit?",
    "If the mill lamp is lit, answer this question: Is exactly one of the cave, "
    "dock and hill lamps lit? Otherwise, answer this question: Is exactly one "
    "of the fort and pier lamps lit?",
    "Statement one: The dock and mill lamps are both lit. Statement two: "
    "The hill and fort lamps are both dark. Is exactly one statement true?",
    "In the line from pier to dock to cave to fort to hill to mill, "
    "are there at least three consecutive lit lamps?",
)


def split():
    pairs = list(range(32))
    Random(53000).shuffle(pairs)
    words = [f"{n:06b}" for p in pairs for n in (p, 63 - p)]
    return words[:24], words[24:32], words[32:]


def questions():
    rows = []
    teach = split()[0]
    for i, rule in enumerate(RULES):
        for x in teach:
            data = ", ".join(f"{name} {'lit' if bit == '1' else 'dark'}"
                             for name, bit in zip(NAMES, x, strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Lamps: cave lit, fort dark.\nIs the cave lamp lit?\nAnswer: B\n"
                      "Lamps: cave dark, fort lit.\nIs the cave lamp lit?\nAnswer: A\n"
                      f"Lamps: {data}.\n{rule}\nAnswer:")
            rows.append((f"w{i}", x, prompt))
    return rows


def signature():
    return sha256("\n".join(p for _, _, p in questions()).encode()).hexdigest()
