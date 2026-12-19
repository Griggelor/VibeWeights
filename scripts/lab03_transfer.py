"""Frozen context diagnostic. Scoring never feeds back into generation."""
import re
from collections import Counter

WORLDS = ("positive", "negative")
CONTRACT = "lab03-transfer-v1"
LIMIT = 96
ARMS = {
    "direct": "Give only the final integer, or Unknown if it cannot be determined.",
    "explain": ("Briefly explain your calculation. On the last line write Final: "
                "followed by the integer, or Unknown if it cannot be determined."),
}


def cases(world):
    if world not in WORLDS:
        raise ValueError(world)
    sign = 1 if world == "positive" else -1
    rule = ("In each room, every cart changes velocity by exactly +1 or -1 per tick. "
            "The change is constant and shared by all carts in that room. "
            "Different rooms have independent rules. ")
    query = "In room A a new sled cart starts at velocity 6. What is its velocity after {} ticks?"
    demo = "In room {} a brass cart starts at velocity 3. After {} tick{} its velocity is {}. "
    for key, room, duration, ticks in (
        ("explicit", "A", 0, 3), ("one", "A", 1, 3), ("two", "A", 2, 3),
        ("zero", "A", None, 0), ("foreign", "B", 2, 3), ("missing", "A", None, 3)
    ):
        evidence = ""
        if duration == 0:
            evidence = f"In room A the change per tick is {sign:+d}. "
        elif duration:
            evidence = demo.format(room, duration, "" if duration == 1 else "s", 3 + sign * duration)
        target = "Unknown" if key in ("foreign", "missing") else str(6 + sign * ticks)
        yield key, rule + evidence + query.format(ticks), target


VALUE = r"(?:Unknown|0|-?[1-9][0-9]*)"


def score(answer, target, arm):
    """Literal output or a unique final line. No last-number fallback."""
    if arm not in ARMS:
        raise ValueError(arm)
    text = answer["text"].strip()
    if not answer["terminated"]:
        return dict(value=None, format_ok=False, outcome="truncated")
    bare = re.fullmatch(VALUE, text)
    lines = text.splitlines()
    marked = re.findall(r"(?im)^\s*Final:", text)
    last = re.fullmatch(r"Final: (" + VALUE + r")", lines[-1]) if lines and len(marked) == 1 else None
    value = text if bare else last[1] if last else None
    valid = bool(bare) if arm == "direct" else bool(last and len(lines) > 1)
    if value is None:
        outcome = "unparsed"
    elif value == target:
        outcome = "correct"
    elif value == "Unknown":
        outcome = "false_unknown"
    elif target == "Unknown":
        outcome = "unsupported"
    else:
        outcome = "wrong_number"
    return dict(value=value, format_ok=valid, outcome=outcome)


def experiment(world, ask):
    rows = []
    for key, base, target in cases(world):
        for arm, instruction in ARMS.items():
            text = base + "\n" + instruction
            answer = ask(text)
            rows.append(dict(case=key, arm=arm, prompt=text, target=target, answer=answer,
                             **score(answer, target, arm)))
    return dict(rows=rows, native_calls=len(rows), training_steps=0, admission=False,
                outcomes=dict(Counter(r["outcome"] for r in rows)), decision="DIAGNOSTIC_ONLY")
