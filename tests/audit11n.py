#!/usr/bin/env python3
"""Independent structure and score audit for PT11N VibeWeights evidence."""
import json
import re
import sys
from pathlib import Path

ARMS = ("active", "linked", "subject", "mixed", "random", "flat", "blind")
COMPARISONS = ("active-linked", "active-random", "active-flat", "active-blind", "linked-subject", "linked-mixed")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


class AuditError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise AuditError(message)


def digest(value, where):
    require(isinstance(value, str) and HEX64.fullmatch(value) is not None,
            f"{where}: expected lowercase 64-hex digest")


def audit(data):
    require(isinstance(data, dict), "root must be an object")
    require(data.get("protocol") == "pt11n-v1", "protocol must be pt11n-v1")
    require(data.get("grade_one") is False and data.get("autonomous_release") is False,
            "release flags must be false")
    rows = data.get("rows")
    require(isinstance(rows, list) and len(rows) == 16, "rows must contain 16 starts")
    totals = {a: 0 for a in ARMS}
    wins = {k: 0 for k in COMPARISONS}
    for ri, row in enumerate(rows):
        w = f"rows[{ri}]"
        require(isinstance(row, dict), f"{w}: expected object")
        require(type(row.get("seed")) is int and row["seed"] == 1701 + ri,
                f"{w}.seed: expected 1701..1716 in order")
        for key in ("base", "parent", "bag"):
            digest(row.get(key), f"{w}.{key}")
        arms = row.get("arms")
        require(isinstance(arms, dict) and set(arms) == set(ARMS), f"{w}.arms must contain {ARMS}")
        for arm in ARMS:
            rec = arms[arm]
            require(isinstance(rec, dict), f"{w}.{arm}: expected object")
            phases = rec.get("phases")
            require(isinstance(phases, list) and len(phases) == 4, f"{w}.{arm}.phases must have 4 entries")
            for pi, phase in enumerate(phases):
                p = f"{w}.{arm}.phases[{pi}]"
                require(isinstance(phase, dict), f"{p}: expected object")
                require(type(phase.get("n")) is int and phase["n"] == (pi + 1) * 250, f"{p}.n mismatch")
                require(type(phase.get("old")) is int and phase["old"] == 1024, f"{p}.old must be 1024")
                require(phase.get("restart") is True, f"{p}.restart must be true")
                digest(phase.get("receipt"), f"{p}.receipt")
                require(type(phase.get("facts")) is int and phase["facts"] == 12, f"{p}.facts must be 12")
                choice = phase.get("choices")
                require(isinstance(choice, str) and len(choice) == 25 and all(c in "01234" for c in choice), f"{p}.choices must be 25 digits in 0..4")
                asked = phase.get("asked")
                require(type(asked) is int and 0 <= asked <= 25, f"{p}.asked out of range")
                require(asked == sum(c != "0" for c in choice), f"{p}.asked differs from choices")
                searched = phase.get("searched")
                require(type(searched) is int and searched >= 0, f"{p}.searched must be a nonnegative integer")
                if pi:
                    require(searched >= phases[pi - 1].get("searched", 0), f"{p}.searched must be cumulative")
                if arm in ("linked", "subject", "mixed"):
                    require(choice == "0" * 25, f"{p}: {arm} must repeat throughout")
                if arm == "random":
                    require("0" not in choice, f"{p}: random must not repeat (0)")
                if arm == "active":
                    require(phase.get("withdrawal") is True, f"{p}.withdrawal must be true")
                require(isinstance(phase.get("exam"), list) and len(phase["exam"]) == 5, f"{p}.exam must have five families")
                for fi, exam in enumerate(phase["exam"]):
                    e = f"{p}.exam[{fi}]"
                    require(isinstance(exam, dict), f"{e}: expected object")
                    size = 128 if fi == 4 else 64
                    for side in ("a", "b"):
                        counts = exam.get(side)
                        require(isinstance(counts, list) and len(counts) == 4 and all(type(x) is int and x >= 0 for x in counts), f"{e}.{side}: expected four nonnegative integer confusion counts")
                        tn, fp, fn, tp = counts
                        require(tn + fp == size // 2 and fn + tp == size // 2, f"{e}.{side}: classes must be equally strong and total {size}")
                    ac = exam["a"][0] + exam["a"][3]
                    bc = exam["b"][0] + exam["b"][3]
                    joint = exam.get("joint")
                    require(type(joint) is int and max(0, ac + bc - size) <= joint <= min(ac, bc), f"{e}.joint impossible for marginal correct counts")
                if pi == 3:
                    totals[arm] += phase["exam"][4]["joint"]
            if arm in ("flat", "blind"):
                require([p["choices"] for p in phases] == [p["choices"] for p in arms["active"]["phases"]], f"{w}.{arm} choices must match active")
        for pi in range(4):
            searches = [arms[a]["phases"][pi]["searched"] for a in ARMS]
            require(len(set(searches)) == 1, f"{w}.phases[{pi}]: searched must match across arms")
        for key in COMPARISONS:
            left, right = key.split("-")
            if arms[left]["phases"][3]["exam"][4]["joint"] > arms[right]["phases"][3]["exam"][4]["joint"]:
                wins[key] += 1
    comps = data.get("comparisons")
    require(isinstance(comps, dict) and set(comps) == set(COMPARISONS), "comparisons keys mismatch")
    for key in COMPARISONS:
        comp = comps[key]
        require(isinstance(comp, dict), f"comparisons.{key}: expected object")
        left, right = key.split("-")
        delta = totals[left] - totals[right]
        passed = delta > 0 and wins[key] >= 9
        require(type(comp.get("delta")) is int and comp["delta"] == delta, f"comparisons.{key}.delta mismatch")
        require(type(comp.get("wins")) is int and comp["wins"] == wins[key], f"comparisons.{key}.wins mismatch")
        require(type(comp.get("passed")) is bool and comp["passed"] == passed, f"comparisons.{key}.passed mismatch")
    return {"protocol": "pt11n-v1", "rows": 16, "family4_joint": totals, "comparisons": comps}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python tests/audit11n.py EVIDENCE.json", file=sys.stderr)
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
