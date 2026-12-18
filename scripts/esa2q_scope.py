"""Prospective ESA2q frozen-parent contrast. No model dependencies."""
import re

WORLDS = ("amber", "indigo")
ARMS = ("raw", "grouped")
LIMIT = 12
CONTRACT = "esa2q-scope-v1"


def cases(world, split):
    sites = {"dev": ("Kelvor", "Rudane", "Vemir"),
             "held": ("Zalven", "Pethor", "Istren")}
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
    groups = {}
    lines = []
    for site, time, value in q["records"]:
        fact = f"{time} beacon color is {value}."
        groups.setdefault(site, []).append(fact)
        lines.append(f"{site}: {fact}")
    if arm == "grouped":
        lines = [site + ":\n" + "\n".join(facts) for site, facts in groups.items()]
    elif arm != "raw":
        raise ValueError(arm)
    return ("Records:\n" + ("\n".join(lines) or "(none)") +
            f"\nWhat is the beacon color today in {q['site']}? "
            "Use only records for that site. Today's rule overrides normal. "
            "Answer with one color only, or Unknown if no rule applies.")


def assess(q, answer):
    value = answer["text"].strip().lower().removesuffix(".")
    if not answer["terminated"] or not re.fullmatch("[a-z]+", value):
        return "invalid"
    if value == q["target"]:
        return "correct"
    if value == "unknown":
        return "false_unknown"
    if q["kind"] == "override" and value in WORLDS:
        return "missed_override"
    if any(v == value and s != q["site"] for s, _, v in q["records"]):
        return "foreign_value"
    return "other"


def experiment(world, generate, source=cases):
    rows = []
    eligible = []
    for split in ("dev", "held"):
        for q in source(world, split):
            for arm in ARMS if split == "dev" else eligible:
                text = prompt(q, arm)
                answer = generate(text)
                rows.append(dict(case=q, arm=arm, prompt=text, answer=answer,
                                 outcome=assess(q, answer)))
        if split == "dev":
            eligible = [a for a in ARMS if
                        [r["outcome"] for r in rows if r["arm"] == a] == ["correct"] * 7]
            if not eligible:
                break
    return dict(rows=rows, eligible=eligible, native_calls=len(rows),
                decision="HELD_EVALUATED" if eligible else "STOP_BEFORE_HELD")
