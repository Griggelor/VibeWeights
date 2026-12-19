"""Fresh crossed evidence plus a separate extension of ten Lab 03 failures."""
from lab03_transfer import ARMS, WORLDS, cases, score

CONTRACT = "lab04-scope-v1"
LIMIT = 256
PARTS = ("extend", "fresh")
OLD = {
    "positive": (("explicit", "direct"), ("explicit", "explain"), ("one", "explain"),
                 ("foreign", "explain"), ("missing", "explain")),
    "negative": (("explicit", "direct"), ("one", "direct"), ("one", "explain"),
                 ("two", "direct"), ("missing", "explain")),
}


def questions(world, part):
    if world not in WORLDS or part not in PARTS:
        raise ValueError((world, part))
    if part == "extend":
        original = {key: (base, target) for key, base, target in cases(world)}
        for key, arm in OLD[world]:
            stem, target = original[key]
            yield key, arm, stem + "\n" + ARMS[arm], target
        return
    sign = 1 if world == "positive" else -1
    rule = ("In each room, every cart changes velocity by exactly +1 or -1 per tick. "
            "The change is constant and shared by all carts in that room. "
            "Different rooms have independent rules. ")
    for place, other, start, demo, ticks in (("C", "D", 4, 6, 2), ("D", "C", 7, 4, 3)):
        for mode, room in (("local", place), ("foreign", other), ("control", None)):
            duration = 0 if mode == "control" and place == "D" else ticks
            evidence = (f"In room {room} a copper cart starts at velocity {demo}. "
                        f"After 2 ticks its velocity is {demo + 2 * sign}. ") if room else ""
            query = (f"In room {place} a new glass cart starts at velocity {start}. "
                     f"What is its velocity after {duration} ticks?")
            target = str(start + duration * sign) if mode == "local" or not duration else "Unknown"
            yield place + "-" + mode, "explain", rule + evidence + query + "\n" + ARMS["explain"], target


def experiment(world, part, ask):
    rows = []
    for key, arm, text, target in questions(world, part):
        answer = ask(text)
        result = score(answer, target, arm)
        rows.append(dict(case=key, arm=arm, prompt=text, target=target, answer=answer,
                         strict=result["format_ok"] and result["outcome"] == "correct", **result))
    return dict(rows=rows, native_calls=len(rows), training_steps=0, admission=False,
                decision="DIAGNOSTIC_ONLY")
