"""Audit the post-diagnosis, class-balanced experiment using only serialized evidence."""
from collections import Counter
import json
from pathlib import Path
import sys
from math import isfinite

from audit11m import require


def audit(data):
    depth = data["protocol"] == "pt11m-depth-v1"
    main, control, start = ("deep", "flat", 1641) if depth else ("compose", "single", 1621)
    require((depth or data["protocol"] == "pt11m-discovery-v1") and data["grade_one"] is False
            and data["autonomous_release"] is False, "wrong protocol or release")
    require([r["seed"] for r in data["rows"]] == list(range(start, start+16)), "wrong starts")
    totals = Counter()
    wins = Counter()
    seen = set()
    for row in data["rows"]:
        require(row["old"] == 1024 and len(row["withdrawal"]) == 64, "missing revision")
        require(row["tasks"] not in seen and len(row["tasks"]) == 64, "repeated exam")
        seen.add(row["tasks"])
        arms = row["arms"]
        require(set(arms) == {main, control, "fixed"}, "missing control")
        for arm, result in arms.items():
            a, b = result["matrix"]
            for cells in (a, b):
                require(len(cells) == 4 and all(type(n) is int and n >= 0 for n in cells) and
                        sum(cells[:2]) == sum(cells[2:]) == 64, "unbalanced outcome")
            ha, hb = a[0]+a[3], b[0]+b[3]
            require(ha+hb-128 <= result["joint"] <= min(ha, hb), "impossible joint")
            totals[arm] += result["joint"]
            wins[arm] += arms[main]["joint"] > result["joint"]
            require(len(result["heads"]) == (0 if arm == "fixed" else 2), "missing head")
            for h in result["heads"]:
                require(sum(h["used"].values()) == 136 and len(h["rules"]) == 4,
                        "missing course")
                selected = None
                best = 0.
                for i, program in enumerate(h["rules"]):
                    op, u, v = program["expr"]
                    require(op in ("raw", "add", "sub", "mul", "distance", "magnitude")
                            and (arm != "single" or op == "raw"), "invalid operation")
                    if depth:
                        require(op not in ("distance", "magnitude"), "forbidden primitive")
                    for k in ([u] if op == "raw" else [u, v]):
                        require(type(k) is str or arm != "flat" and type(k) is int and 0 <= k < i, "cycle")
                    n = program["age"]
                    require(n == 136-32*(i+1) and isfinite(program["cut"])
                            and abs(program["gain"]) <= n, "bad time or gain")
                    if n >= 16 and program["gain"]/n > best:
                        best, selected = program["gain"]/n, i
                require(h["selected"] == selected, "unearned selection")
    require(set(data["comparisons"]) == {control, "fixed"}, "missing comparison")
    for arm, entry in data["comparisons"].items():
        delta = totals[main] - totals[arm]
        require(entry == dict(delta=delta, wins=wins[arm], passed=delta > 0 and wins[arm] >= 9),
                "incorrect comparison")
    return dict(totals)


if __name__ == "__main__":
    print(audit(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
