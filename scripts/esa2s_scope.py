"""Fresh, diagnostic-only free generation vs sequence likelihood."""
from esa2q_scope import WORLDS, LIMIT, assess, prompt

CONTRACT = "esa2s-free-sequence-v1"
LABELS = ("amber", "indigo", "Unknown")

def cases(world):
    split = "diagnostic"
    a, b, c = "Mirval", "Dorven", "Surnel"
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



def rank(scores):
    import math
    if set(scores) != set(LABELS) or any(
        not math.isfinite(x["logp"]) or x["logp"] > 0 for x in scores.values()
    ):
        raise ValueError("invalid candidate scores")
    first, second, _ = sorted(scores, key=lambda k: scores[k]["logp"], reverse=True)
    margin = scores[first]["logp"] - scores[second]["logp"]
    return dict(top=first.lower() if margin else None, margin=margin)


def experiment(world, generate, score):
    rows = []
    for q in cases(world):
        p = prompt(q, "raw")
        a = generate(p)
        outcome = assess(q, a) if a["terminated"] else "truncated"
        scores = {label: score(p, label, a["prefix_sha256"]) for label in LABELS}
        rows.append(dict(case=q, prompt=p, answer=a, outcome=outcome,
                         scores=scores, **rank(scores)))
    return dict(rows=rows, native_calls=len(rows)*4, free_calls=len(rows),
                sequence_calls=len(rows)*3, decision="DIAGNOSTIC_ONLY")
