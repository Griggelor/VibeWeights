"""Verify two original archives and summarize paired lab outcomes with stdlib only."""
import hashlib
import json
import math
import sys
import zipfile

from lab01_velocity import CONTRACT, STAGES, WORLDS, experiment


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path, digest):
    with open(path, "rb") as f:
        require(hashlib.sha256(f.read()).hexdigest() == digest, "archive digest")
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, "CRC")
        raw = z.read("report.json")
        cold = json.loads(z.read("cold.json"))
    report = json.loads(raw)
    require(cold["report_sha256"] == hashlib.sha256(raw).hexdigest(), "cold binding")
    require(cold["status"] == "COLD_EXACT" and cold["native_outputs_regenerated"] is True
            and cold["native_calls"] == 20, "cold regeneration")
    require(report["contract"] == CONTRACT and report["world"] in WORLDS, "contract")
    rows = iter(report["rows"])

    def replay(prompt):
        row = next(rows)
        require(row["prompt"] == prompt, "prompt mismatch")
        state = row["state"]
        require(state and all(map(math.isfinite, state)) and math.hypot(*state) > 0, "state")
        return row["answer"], state

    expected = experiment(report["world"], replay)
    require(all(report[k] == v for k, v in expected.items()), "replay")
    return report


def compare(left, right):
    require(left["world"] != right["world"], "two different worlds")
    require(left["source"]["state_sha256"] == right["source"]["state_sha256"], "parent")
    matches = {}
    for report in (left, right):
        rows = report["rows"]
        for before, removed in zip(rows[:4], rows[-4:], strict=True):
            require(all(before[k] == removed[k] for k in ("prompt", "answer", "state")),
                    "context removal mismatch")
        matches[report["world"]] = {
            stage: [r["outcome"] for r in rows if r["stage"] == stage] for stage in STAGES}
    distances = []
    for a, b in zip(left["rows"], right["rows"], strict=True):
        x, y = a["state"], b["state"]
        require(len(x) == len(y), "width")
        equal_length = a["answer"]["prefix_tokens"] == b["answer"]["prefix_tokens"]
        if a["stage"] in ("before", "removed"):
            require(x == y and a["answer"] == b["answer"], "world leakage")
        cosine = math.fsum(i*j for i,j in zip(x,y)) / (math.hypot(*x)*math.hypot(*y))
        distances.append([a["stage"], a["kind"], equal_length, round(1-cosine, 8)])
    return dict(outcomes=matches, cosine_distances=distances)


if __name__ == "__main__":
    print(json.dumps(compare(verify(*sys.argv[1:3]), verify(*sys.argv[3:5])), indent=2))
