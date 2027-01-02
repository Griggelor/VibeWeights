"""Public inputs for an independent confirmation panel."""
from hashlib import sha256
from random import Random

NAMES = ("owl", "crow", "duck", "hawk", "swan", "dove")
RULES = (
    "Is the duck flying?",
    "Are the crow and swan both perched?",
    "Are the owl, hawk and dove all in the same state?",
    "Is the swan flying with exactly one of the duck and crow flying?",
    "If the hawk is flying, consider the duck and dove. Otherwise consider the owl "
    "and swan. Is at least one of the two selected birds flying?",
    "The first group is the crow, duck and dove. The second group is the owl, swan "
    "and hawk. Do the two groups have equal numbers of flying birds?",
    "The pairs are owl and crow, duck and hawk, swan and dove. Is there at least "
    "one pair in which both birds are flying?",
    "If the crow and swan are in the same state, select the dove. Otherwise select "
    "the hawk. Is the selected bird perched?",
)


def split():
    pairs = list(range(32))
    # First seed from 124319 with both classes in every partition for each task.
    Random(124322).shuffle(pairs)
    words = [f"{n:06b}" for p in pairs for n in (p, 63 - p)]
    return words[:24], words[24:32], words[32:]


def questions():
    rows = []
    teach = split()[0]
    for i, rule in enumerate(RULES):
        for x in teach:
            data = ", ".join(f"{name} {'flying' if bit == '1' else 'perched'}"
                             for name, bit in zip(NAMES, x, strict=True))
            prompt = ("Classify the observation. Choose A for no, B for yes.\n"
                      "Birds: owl flying, crow perched.\nIs the owl flying?\nAnswer: B\n"
                      "Birds: owl perched, crow flying.\nIs the owl flying?\nAnswer: A\n"
                      f"Birds: {data}.\n{rule}\nAnswer:")
            rows.append((f"w{i}", x, prompt))
    return rows


def signature():
    return sha256("\n".join(p for _, _, p in questions()).encode()).hexdigest()
