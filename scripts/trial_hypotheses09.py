"""Registered PT09C toy trial. Writes only compact JSON to stdout."""
import json
from pathlib import Path
import signal
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.hypotheses09 import rule_space, run_session

SEED = 91021
STRATEGIES = ("fixed", "random", "information")
INITIAL = (((0, 0, 0), 0), ((1, 1, 1), 1))
CANDIDATES = ((0, 0, 1), (1, 0, 0), (0, 1, 0), (1, 0, 1), (0, 1, 1))
TRANSFER = (1, 1, 0)
MODES = ("normal", "missing", "conflict", "inseparable")
TIME_LIMIT_SECONDS = 30


def truth(rule, case):
    return sum(case) % 2 if rule == "parity" else rule.apply(case)


def run_case(rule, mode, strategy, order, seed):
    candidates = ((0, 0, 0), (1, 1, 1)) if mode == "inseparable" else order

    def observe(case):
        if mode == "missing":
            return None
        if mode == "conflict":
            return "contradiction"
        return truth(rule, case)

    result = run_session(INITIAL, candidates, strategy, observe, TRANSFER, seed)
    actual = truth(rule, TRANSFER)  # Available solely for later evaluation.
    result["correct"] = result["answer"] is not None and result["answer"] == actual
    result["false_confident"] = result["answer"] is not None and not result["correct"]
    return result


def run():
    result = {"protocol": "PT09C-1", "seed": SEED, "observation_limit": 1,
              "threshold": .95, "time_limit_seconds": TIME_LIMIT_SECONDS,
              "note": "Cyclic orderings and rules share one toy template; cases are dependent, not independent worlds.",
              "summary": {}}
    hidden_rules = (*rule_space(), "parity")
    for strategy in STRATEGIES:
        summaries = {}
        for mode in MODES:
            for category in ("in_model", "parity"):
                rows = []
                for index, rule in enumerate(hidden_rules):
                    if (rule == "parity") != (category == "parity"):
                        continue
                    for rotation in range(len(CANDIDATES)):
                        order = CANDIDATES[rotation:] + CANDIDATES[:rotation]
                        seed = SEED + index * 5 + rotation
                        rows.append(run_case(rule, mode, strategy, order, seed))
                summaries[mode + ":" + category] = {
                    "started": len(rows),
                    "observations_requested": sum(r["observations_requested"] for r in rows),
                    "correct": sum(r["correct"] for r in rows),
                    "abstained": sum(r["answer"] is None for r in rows),
                    "false_confident": sum(r["false_confident"] for r in rows),
                    "missing": sum(r["status"] == "missing" for r in rows),
                    "conflicts": sum(r["status"] == "conflict" for r in rows),
                    "no_informative_question": sum(r["status"] == "no_informative_question" for r in rows),
                    "eligibility_evaluations": sum(r["eligibility_evaluations"] for r in rows),
                    "selection_evaluations": sum(r["selection_evaluations"] for r in rows)}
        result["summary"][strategy] = summaries
    return result


if __name__ == "__main__":
    if hasattr(signal, "alarm"):
        signal.alarm(TIME_LIMIT_SECONDS)
    print(json.dumps(run(), sort_keys=True, separators=(",", ":"), allow_nan=False))
