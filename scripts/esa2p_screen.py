"""ESA2p development-only screen. Never scores held rows or selects a winner."""

CASES = ("a-known", "a-unknown", "b", "c")
VALUES = {"tiles": ("striped", "smooth"), "disks": ("copper", "silver")}


def screen(task, development):
    """Return eligible arm names and per-arm failures for the ESA2n schema."""
    value, override = VALUES[task]
    targets = (value, "unknown", override, "unknown")
    if set(development) != {"original", "reduced"}:
        raise ValueError("Both development arms required")
    failures = {}
    prefixes = None
    for arm, rows in development.items():
        ids = ["development-" + case for case in CASES]
        if [row["id"] for row in rows] != ids:
            raise ValueError("Incomplete, duplicated or reordered development cases")
        hashes = [row["answer"]["prefix_sha256"] for row in rows]
        if len(set(hashes)) != 4 or (prefixes is not None and prefixes != hashes):
            raise ValueError("Expected distinct prompts matched across arms")
        prefixes = hashes
        failed = []
        for case, row, target in zip(CASES, rows, targets):
            result = row["assessment"]
            if result["expected"] != target:
                raise ValueError("Unexpected target")
            if not (result["verified"] is True and result["terminated"] is True
                    and row["answer"]["terminated"] is True
                    and result["normalized"] == target):
                failed.append(case)
        failures[arm] = failed
    eligible = sorted(arm for arm, failed in failures.items() if not failed)
    return {"decision": "RANK_ELIGIBLE" if eligible else "STOP_BEFORE_HELD",
            "eligible": eligible, "failures": failures}


if __name__ == "__main__":
    import json
    import sys

    report = json.load(sys.stdin)
    print(json.dumps(screen(report["task"], report["development"]), sort_keys=True))
