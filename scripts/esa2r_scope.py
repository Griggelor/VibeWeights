"""ESA2r: frozen parent factorial, matched raw records."""
from esa2q_scope import WORLDS, LIMIT, assess, prompt as raw_prompt

CONTRACT = "esa2r-fallback-prefix-v1"
ARMS = ("base", "fallback", "prefix", "both")
RULE = "If there is no rule for today, use that site's normal rule if available. "
PREFIX = "\nAnswer:"

def cases(world, split):
    sites = {"dev": ("Norvik", "Talren", "Wespar"),
             "held": ("Brelon", "Cavrin", "Fendris")}
    a, b, c = sites[split]
    x, y = WORLDS[::1 if world == WORLDS[0] else -1]
    if world not in WORLDS:
        raise ValueError(world)
    for kind, records, target in (
        ("known", [(a, "normal", x), (b, "normal", y)], x),
        ("foreign", [(b, "normal", x), (c, "normal", y)], "unknown"),
        ("missing", [], "unknown"),
        ("override", [(a, "normal", x), (b, "normal", x), (a, "today", y)], y),
    ):
        for reverse in range(2 if records else 1):
            yield dict(id=f"{split}-{kind}-{reverse}", kind=kind, site=a,
                       records=[list(r) for r in records[:: -1 if reverse else 1]], target=target)


def prompt(q, arm):
    if arm not in ARMS:
        raise ValueError(arm)
    text = raw_prompt(q, "raw")
    if arm in ("fallback", "both"):
        text = text.replace("Answer with", RULE + "Answer with")
    return text + (PREFIX if arm in ("prefix", "both") else "")


def experiment(world, generate, source=cases):
    rows = []
    eligible = []
    for split in ("dev", "held"):
        for q in source(world, split):
            for arm in ARMS if split == "dev" else eligible:
                text = prompt(q, arm)
                answer = generate(text)
                rows.append(dict(case=q, arm=arm, prompt=text, answer=answer,
                                 outcome=assess(q, answer) if answer["terminated"] else "truncated"))
        if split == "dev":
            eligible = [a for a in ARMS if
                        [r["outcome"] for r in rows if r["arm"] == a] == ["correct"] * 7]
            if not eligible:
                break
    return dict(rows=rows, eligible=eligible, native_calls=len(rows),
                decision="HELD_EVALUATED" if eligible else "STOP_BEFORE_HELD")

