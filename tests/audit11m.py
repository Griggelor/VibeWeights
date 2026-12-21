#!/usr/bin/env python3
"""Independent structural and arithmetic audit for PT11M JSON evidence."""
import json
import math
import sys
from pathlib import Path

ARMS = ("long", "short", "fixed", "linear", "blind")
ACTIONS = ("a1", "a2", "b1", "b2", "skip1", "skip2")


class AuditError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise AuditError(message)


def number(x, where):
    require(type(x) in (int, float) and math.isfinite(x), f"{where}: expected finite number")
    require(0 <= x <= 1, f"{where}: expected value in [0, 1]")
    return float(x)


def expected_choice(history, metric):
    # history contains only completed earlier blocks, newest first by age.
    scores = {}
    for action in ACTIONS:
        weighted = weight = 0.0
        for age, block in enumerate(reversed(history)):
            weighted += (0.95 ** age) * block[metric][action]
            weight += 0.95 ** age
        scores[action] = round(weighted / (2.0 + weight), 12)
    return min(ACTIONS, key=lambda a: scores[a])


def audit(data):
    require(isinstance(data, dict), "root must be an object")
    require(data.get("protocol") == "pt11m-v1", "protocol must be pt11m-v1")
    rows = data.get("rows")
    require(isinstance(rows, list) and len(rows) == 16, "rows must contain 16 starts")
    require(data.get("autonomous_release") is False and data.get("grade_one") is False,
            "unexpected release")
    seeds = set()
    totals = {a: 0 for a in ARMS}
    for ri, row in enumerate(rows):
        w = f"rows[{ri}]"
        require(isinstance(row, dict), f"{w}: expected object")
        seed = row.get("seed")
        require(type(seed) is int and seed == 1601 + ri and seed not in seeds, f"{w}.seed: expected unique integer")
        seeds.add(seed)
        require(isinstance(row.get("base"), str) and len(row["base"]) == 64 and all(c in "0123456789abcdef" for c in row["base"]), f"{w}.base: expected lowercase 64-hex digest")
        require(row.get("old") == 1024 and type(row.get("old")) is int, f"{w}.old must be 1024")
        require(row.get("withdrawals") == [True, True] and all(x is True for x in row["withdrawals"]), f"{w}.withdrawals must be [true,true]")
        require(row.get("restart") is True, f"{w}.restart must be true")
        arms = row.get("arms")
        require(isinstance(arms, dict) and set(arms) == set(ARMS), f"{w}.arms must contain exactly {ARMS}")
        for arm in ARMS:
            rec = arms[arm]
            require(isinstance(rec, dict), f"{w}.{arm}: expected object")
            blocks = rec.get("blocks")
            require(isinstance(blocks, list) and len(blocks) == 8, f"{w}.{arm}.blocks must have 8 entries")
            earlier = []
            for bi, block in enumerate(blocks):
                bw = f"{w}.{arm}.blocks[{bi}]"
                require(isinstance(block, dict), f"{bw}: expected object")
                choice = block.get("choice")
                require(choice in ACTIONS, f"{bw}.choice invalid")
                for metric in ("first", "later"):
                    vals = block.get(metric)
                    require(isinstance(vals, dict), f"{bw}.{metric}: expected object")
                    if arm in ("linear", "blind"):
                        require(vals == {}, f"{bw}.{metric} must be empty for {arm}")
                    else:
                        require(set(vals) == set(ACTIONS), f"{bw}.{metric}: expected all actions")
                        for action, value in vals.items():
                            number(value, f"{bw}.{metric}.{action}")
                if arm == "fixed":
                    require(choice == "a1", f"{bw}: fixed arm must choose a1")
                elif arm in ("long", "short"):
                    metric = "later" if arm == "long" else "first"
                    require(choice == expected_choice(earlier, metric), f"{bw}: {arm} choice used incorrect history/timing")
                else:
                    # Matched controls follow long's decisions at the same block.
                    require(choice == row["arms"]["long"]["blocks"][bi]["choice"], f"{bw}: control choice differs from long")
                earlier.append(block)
            exam = rec.get("exam")
            require(isinstance(exam, dict), f"{w}.{arm}.exam: expected object")
            for key in ("a", "b", "joint", "exact"):
                n = exam.get(key)
                require(type(n) is int and 0 <= n <= 128, f"{w}.{arm}.exam.{key}: expected integer in [0,128]")
            require(exam["exact"] == 128, f"{w}.{arm}.exam.exact must be 128")
            require(exam.get("unknown") is True, f"{w}.{arm}.exam.unknown must be true")
            require(exam["a"] + exam["b"] - 128 <= exam["joint"] <= min(exam["a"], exam["b"]),
                    "impossible joint score")
            totals[arm] += exam["joint"]
    comparisons = data.get("comparisons")
    require(isinstance(comparisons, dict) and set(comparisons) == set(ARMS) - {"long"}, "comparisons must cover every non-long arm")
    for arm in ARMS:
        if arm == "long":
            continue
        comp = comparisons[arm]
        require(isinstance(comp, dict), f"comparisons.{arm}: expected object")
        delta = totals["long"] - totals[arm]
        win_count = sum(r["arms"][arm]["exam"]["joint"] < r["arms"]["long"]["exam"]["joint"] for r in rows)
        require(type(comp.get("delta")) is int and comp["delta"] == delta, f"comparisons.{arm}.delta mismatch")
        require(type(comp.get("wins")) is int and comp["wins"] == win_count, f"comparisons.{arm}.wins mismatch")
        require(type(comp.get("passed")) is bool and comp["passed"] == (delta > 0 and win_count >= 9), f"comparisons.{arm}.passed mismatch")
    return {"protocol": "pt11m-v1", "rows": len(rows), "joint": totals, "comparisons": comparisons}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python tests/audit11m.py EVIDENCE.json", file=sys.stderr)
        return 2
    try:
        with Path(argv[0]).open(encoding="utf-8") as f:
            result = audit(json.load(f))
    except (OSError, json.JSONDecodeError, AuditError) as exc:
        print(f"AUDIT FAILED: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
