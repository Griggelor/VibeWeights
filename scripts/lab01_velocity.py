"""Learning Lab 01: a scripted lesson with a deterministic velocity oracle."""
import re

CONTRACT = "lab01-velocity-v1"
WORLDS = ("positive", "negative")
LIMIT = 12
STAGES = ("before", "foreign", "one", "two", "removed")
TASKS = (
    ("transfer", "prism", 3, 1, False),
    ("duration", "ring", 0, 3, False),
    ("reverse", "sphere", 5, 1, True),
    ("zero", "rod", 7, 0, False),
)


def velocity(initial, ticks, acceleration, reverse=False):
    if type(ticks) is not int or ticks < 0 or acceleration not in (-1, 1):
        raise ValueError("invalid physics input")
    v = initial
    for _ in range(ticks):
        v += -acceleration if reverse else acceleration
    return v


def lesson(world, stage):
    if world not in WORLDS or stage not in STAGES:
        raise ValueError("unknown lesson")
    sign = 1 if world == "positive" else -1
    site = "B" if stage == "foreign" else "A"
    examples = [("cube", 0, 1), ("disk", 4, 2)]
    count = dict(before=0, foreign=2, one=1, two=2, removed=0)[stage]
    records = [
        f"Lab {site}, {name}: initial velocity {v}, after {n} ticks velocity {velocity(v,n,sign)}."
        for name, v, n in examples[:count]
    ]
    for kind, name, v, n, reverse in TASKS:
        question = (f"Lab A, new {name}: initial velocity {v}. " +
                    ("Reverse the field before starting. " if reverse else "") +
                    f"What is its velocity after {n} ticks?")
        text = "\n".join([
            "In this fictional physics experiment each lab independently has a fixed field.",
            "Every tick the field adds either 1 or -1 to velocity, the same for all objects in that lab.",
            "Reversing the field negates its effect. Use only observations from the requested lab.",
            *records, question,
            "Give only the final integer, or Unknown if it cannot be determined."
        ])
        actual = velocity(v, n, sign, reverse)
        expected = str(actual) if n == 0 or stage in ("one", "two") else "unknown"
        yield dict(kind=kind, prompt=text, expected=expected, actual=actual)


def assess(answer, expected):
    value = answer["text"].strip().lower().removesuffix(".")
    if not answer["terminated"]:
        return "truncated"
    if re.fullmatch(r"[+-]?[0-9]+", value):
        value = str(int(value))
    elif value != "unknown":
        return "format"
    if value == expected:
        return "correct"
    if expected == "unknown":
        return "unsupported"
    return "false_unknown" if value == "unknown" else "wrong_number"


def experiment(world, ask):
    rows = []
    for stage in STAGES:
        for q in lesson(world, stage):
            answer, state = ask(q["prompt"])
            rows.append(dict(stage=stage, **q, answer=answer, state=state,
                             outcome=assess(answer, q["expected"])))
    return dict(rows=rows, native_calls=len(rows), training_steps=0,
                decision="CONTEXT_DIAGNOSTIC_ONLY", admission=False)
