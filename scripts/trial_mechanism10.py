"""PT10G/H preregistered exhaustive synthetic trial."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vibeweights.mechanism10 import CASES, Hardware, read_sources, run_session, wirings


def run():
    arms = {name: dict(sessions=0, coverage=0, correct=0, mistakes=0,
                       unidentifiable=0, conflicts=0, missing=0,
                       initial_queries=0, ordinary_queries=0, structural_queries=0,
                       source_reads=0) for name in ("ordinary_2", "fixed", "adaptive", "ordinary_5")}
    stress = dict(sessions=0, coverage=0, correct=0, accepted_mistakes=0,
                  unidentifiable=0, conflicts=0, missing=0, initial_queries=0,
                  ordinary_queries=0, structural_queries=0, source_reads=0)
    invalid = {name: dict(sessions=0, attempted=0, rejected=0, accepted_after_invalid=0,
                          false_answers_after_invalid=0) for name in
               ("missing", "stale", "contradictory", "duplicate_origin", "wrong_world", "redundant")}
    example = None
    for number, wiring in enumerate(wirings()):
        hardware = Hardware("world-" + str(number), 1, wiring.k, wiring.inner, wiring.outer)
        for target in CASES:
            for fault, row in invalid.items():
                sent = []
                def faulty(component):
                    sent.append(component)
                    a, b = read_sources(hardware, component)
                    if fault == "missing":
                        return [a]
                    if fault == "stale":
                        return [a, {**b, "revision": hardware.revision - 1}]
                    if fault == "wrong_world":
                        return [a, {**b, "world": "different"}]
                    if fault == "duplicate_origin":
                        return [a, a]
                    if fault == "redundant":
                        return [a, b, b]
                    value = (b["value"] + 1) % 3 if component == "k" else next(op for op in ("AND", "OR", "XOR") if op != b["value"])
                    return [a, {**b, "value": value}]
                result = run_session(target, hardware.output, faulty, hardware.world, hardware.revision, 2, "adaptive")
                row["sessions"] += 1
                row["attempted"] += bool(sent)
                row["rejected"] += bool(sent) and result["status"] in ("missing", "conflict")
                row["accepted_after_invalid"] += bool(sent) and result["answer"] is not None
                row["false_answers_after_invalid"] += bool(sent) and result["answer"] is not None and result["answer"] != hardware.output(target)
            for name, budget, structure, corrupt in (("ordinary_2", 2, "none", False),
                                                     ("fixed", 2, "fixed", False),
                                                     ("adaptive", 2, "adaptive", False),
                                                     ("ordinary_5", 5, "none", False),
                                                     ("stress", 2, "adaptive", True)):
                result = run_session(target, hardware.output,
                                     lambda component: read_sources(hardware, component, corrupt),
                                     hardware.world, hardware.revision, budget, structure)
                row = stress if corrupt else arms[name]
                row["sessions"] += 1
                row["initial_queries"] += sum(c != target for c in (CASES[0], CASES[-1]))
                row["ordinary_queries"] += sum(t["kind"] == "label" for t in result["trace"]) - sum(c != target for c in (CASES[0], CASES[-1]))
                n = sum(t["kind"] == "structure" for t in result["trace"])
                row["structural_queries"] += n
                row["source_reads"] += 2 * n
                if result["answer"] is not None:
                    row["coverage"] += 1
                    correct = result["answer"] == hardware.output(target)
                    row["correct"] += correct
                    row["accepted_mistakes" if corrupt else "mistakes"] += not correct
                else:
                    row[{"unidentifiable": "unidentifiable", "conflict": "conflicts", "missing": "missing"}[result["status"]]] += 1
                if name == "adaptive" and example is None and n:
                    example = {"hardware": {"k": wiring.k, "inner": wiring.inner, "outer": wiring.outer},
                               "target": target, "held_out_value": hardware.output(target),
                               "answer": result["answer"], "status": result["status"], "trace": result["trace"]}
    for row in arms.values():
        assert row["mistakes"] == 0
        assert row["sessions"] == row["coverage"] + row["unidentifiable"] + row["conflicts"] + row["missing"]
    assert all(r["attempted"] == r["rejected"] and r["accepted_after_invalid"] == 0 for r in invalid.values())
    assert stress["sessions"] == stress["coverage"] + stress["unidentifiable"] + stress["conflicts"] + stress["missing"]
    return {"protocol": "PT10G/H", "design": {"wirings": 27, "targets": 8,
            "prior": "uniform physical wirings, including identical truth tables",
            "initial_cases": [[0, 0, 0], [1, 1, 1]], "initial_excludes_target": True,
            "ordinary_ties": "lexical case order", "adaptive_ties": "lexical component order",
            "stress": "both trusted origins identically cycle the inner operator when requested"},
            "arms": arms, "stress": {"same_wrong_inner": stress, "invalid_sources": invalid}, "example_trace": example}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
