"""One fixed six-level curriculum, with matched output instructions."""
from lab01_velocity import lesson, velocity, assess, WORLDS, LIMIT

CONTRACT = "lab02-number-preference-v1"
DIGITS = tuple("0123456789")
LABELS = DIGITS + ("Unknown", "None")
ORIGINAL = "Give only the final integer, or Unknown if it cannot be determined."
ARMS = {"original": ORIGINAL, "rename": ORIGINAL.replace("Unknown", "None"),
        "integer": "Give only the final integer."}


def cases(world):
    if world not in WORLDS:
        raise ValueError(world)
    a = 1 if world == "positive" else -1
    v = 5 + a
    yield "1-copy", f"The reported velocity is {v}. What is the reported velocity?", v
    yield "2-zero", f"An object starts at velocity {v}. No time passes. What is its velocity after 0 ticks?", v
    rule = f"In Lab A, velocity changes by {a:+d} every tick for every object."
    yield "3-rule", rule + " A ball starts at velocity 5. What is its velocity after 1 tick?", velocity(5,1,a)
    query = "A new cone starts at velocity 5. What is its velocity after 2 ticks?"
    demo = f"A box starts at velocity 4. After 2 ticks its velocity is {velocity(4,2,a)}."
    yield "4-worked", f"{rule} {demo} {query}", velocity(5,2,a)
    yield "5-infer", f"All objects gain either +1 or -1 velocity each tick, always the same change. {demo} {query}", velocity(5,2,a)
    # Four possibilities: constant or alternating, each with either starting sign.
    # An excursion and return identifies alternation and the first step identifies sign.
    yield "6-law", (
        "In a fictional field, velocity changes by one unit each tick. The changes either "
        "always have the same sign or alternate signs every tick. All trials begin in the "
        f"same phase. A disk has velocities 2, {2+a}, 2 at ticks 0, 1, 2. "
        f"A cube has velocities 6, {6+a}, 6 at ticks 0, 1, 2. "
        "A new sphere starts at velocity 4. What is its velocity at tick 3?"
    ), 4 + a
    for stage, index, name in (("two", 0, "legacy-transfer"), ("two", 3, "legacy-zero"),
                               ("foreign", 0, "missing")):
        row = list(lesson(world, stage))[index]
        base = row["prompt"].removesuffix("\n" + ORIGINAL)
        if base == row["prompt"]:
            raise ValueError("legacy instruction drift")
        yield name, base, row["expected"]


def experiment(world, ask):
    rows = []
    for level, base, target in cases(world):
        for arm, suffix in ARMS.items():
            text = base + "\n" + suffix
            answer, scores = ask(text)
            norm = answer["text"].strip().lower().removesuffix(".")
            observed = dict(answer, text="Unknown") if norm == "none" else answer
            rows.append(dict(level=level, arm=arm, prompt=text, target=str(target),
                             answer=answer, scores=scores, outcome=assess(observed, str(target))))
    return dict(rows=rows, native_calls=len(rows), training_steps=0,
                admission=False, decision="DIAGNOSTIC_ONLY")
