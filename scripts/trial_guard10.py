"""PT10A exhaustive trial; compact deterministic JSON on stdout."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.guard10 import (CASES, INITIAL, INTERIOR, expanded_models,
                                 mechanisms, open_world_decision, original_models, run_session)


def run():
    original, expanded = original_models(), expanded_models()
    originals = {table for _, table in original}
    parity = dict(expanded)["parity"]
    extra = {table for _, table in expanded} - originals - {parity}
    configs = (("original_1", original, 1, False),
               ("original_3", original, 3, False),
               ("expanded_3", expanded, 3, False),
               ("expanded_challenge_3", expanded, 3, True))
    groups = ("original_5", "parity", "other_expanded_5", "unseen_53")
    summary = {}
    for name, models, budget, challenge in configs:
        counts = {group: dict(sessions=0, coverage=0, correct=0, mistakes=0,
                              requests=0, conflicts=0, missing=0, unidentifiable=0, open_admitted=0)
                  for group in groups}
        for table in mechanisms():
            group = ("original_5" if table in originals else "parity" if table == parity
                     else "other_expanded_5" if table in extra else "unseen_53")
            for target in INTERIOR:
                candidates = tuple(case for case in INTERIOR if case != target)
                result = run_session(models, INITIAL, candidates, budget,
                                     lambda case, table=table: table[CASES.index(case)],
                                     target, challenge)
                row = counts[group]
                decision, _ = open_world_decision(INITIAL + result["requests"], target)
                row["open_admitted"] += decision is not None
                row["sessions"] += 1
                row["requests"] += len(result["requests"])
                row["conflicts"] += result["status"] == "conflict"
                row["missing"] += result["status"] == "missing"
                row["unidentifiable"] += result["status"] == "unidentifiable"
                if result["answer"] is not None:
                    row["coverage"] += 1
                    row["correct"] += result["answer"] == table[CASES.index(target)]
                    row["mistakes"] += result["answer"] != table[CASES.index(target)]
        summary[name] = counts
    # A missing answer and a valid binary contradiction to the unanimous endpoint.
    safety = {}
    for label, obs in (("missing", INITIAL + ((INTERIOR[0], None),)),
                       ("contradiction", INITIAL + ((CASES[0], 1),))):
        result = run_session(expanded, obs, INTERIOR[1:], 3, lambda _: 0, INTERIOR[0])
        safety[label] = {"status": result["status"], "answer": result["answer"],
                         "requests": len(result["requests"])}
    # The two unseen tables differ only at the target, so even all five labels
    # and both endpoints cannot distinguish them.
    a = (0, 0, 0, 0, 0, 0, 0, 1)
    b = (0, 1, 0, 0, 0, 0, 0, 1)
    # Post-trial diagnostic. Pair each unseen truth table with the one
    # differing at the held-out bit only. At most the unpaired singles can
    # be answered with zero errors, even after observing every other bit.
    unseen = set(mechanisms()) - {t for _, t in expanded}
    singles = 0
    for table in unseen:
        for i in range(1,7):
            twin = table[:i]+(1-table[i],)+table[i+1:]
            singles += twin not in unseen
    needed = len(unseen)*3
    boundary = dict(singletons=singles, minimum_answers=needed,
                    minimum_errors_at_threshold=max(0,(needed-singles+1)//2))
    for counts in summary.values():
        for row in counts.values():
            if (row["open_admitted"] or row["correct"]+row["mistakes"] != row["coverage"] or
                    row["sessions"] != sum(row[k] for k in ("coverage","conflicts","missing","unidentifiable"))):
                raise AssertionError("invalid transfer accounting")
    return {"protocol": "PT10A", "summary": summary, "safety_checks": safety,
            "paired_lower_bound": boundary,
            "witness": {"case_order": CASES, "target": INTERIOR[0],
                        "table_a": a, "table_b": b,
                        "both_unseen": a not in {t for _, t in expanded} and b not in {t for _, t in expanded}},
            "note": "Counts are dependent rotations of a shared finite toy world; unanimous model agreement does not guarantee correctness outside the model set."}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":"), allow_nan=False))
