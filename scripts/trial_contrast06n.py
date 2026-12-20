"""One ambiguous starting address, counterbalanced across A and B."""
import json

from trial_inquiry06n import DATA, run


def contrast_study():
    first = run("challenge06n.json", 0)
    second = run("challenge06n.json", 1)
    previous = json.loads((DATA / "inquiry_scores.json").read_bytes())
    original = {case["kind"]: case["action"] for case in previous["cases"]}
    if any(original[c["kind"]] == c["action"] for c in first["cases"]):
        raise ValueError("Expected complementary speech acts")
    return dict(ambiguous_a=first, ambiguous_b=second, passed=first["passed"] and second["passed"])


if __name__ == "__main__":
    result = contrast_study()
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
    raise SystemExit(0 if result["passed"] else 1)
