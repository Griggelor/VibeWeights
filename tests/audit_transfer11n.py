"""Audit class counts, matched costs, paired interventions and all predeclared decisions."""
import json
from pathlib import Path
import sys

from audit11n import digest, require


def read(path, tag, first):
    data = json.loads(path.read_text(encoding="utf-8"))
    require(data["protocol"] == f"pt11n-{tag}-v1" and data["grade_one"] is False
            and data["autonomous_release"] is False, "wrong protocol")
    require([r["seed"] for r in data["rows"]] == list(range(first, first+16)), "wrong starts")
    return data


def comparison(entry, a, b):
    ds = [x-y for x, y in zip(a, b, strict=True)]
    wins = sum(d > 0 for d in ds)
    require(entry == dict(delta=sum(ds), wins=wins, passed=sum(ds) > 0 and wins >= 9),
            "incorrect decision")


def audit(folder):
    alignment = read(folder/"transfer11n.json", "transfer", 1721)
    sequence = read(folder/"sequence11n.json", "sequence", 1741)
    totals = {m: [] for m in ("prefix", "suffix", "binding", "masked")}
    others = {m: [] for m in ("binding", "carry", "cut")}
    for row, control in zip(alignment["rows"], sequence["rows"], strict=True):
        require(row["parent"] == control["parent"], "parent mismatch")
        digest(row["parent"], "PT11M")
        for arm in totals:
            records = row["arms"][arm]
            n = 5 if arm == "binding" and row["seed"] <= 1722 else 1
            require(len(records) == n, "missing scale trial")
            for i, record in enumerate(records, 1):
                digest(record["receipt"], "receipt")
                require(record["n"] == i*1000 and record["searched"] == 96*(i*1100//32), "cost")
                exam = record["exam"]
                for key in ("a", "b"):
                    tn, fp, fn, tp = exam[key]
                    require(min(tn, fp, fn, tp) >= 0 and tn+fp == fn+tp == 64, "class")
                a, b = [exam[k][0]+exam[k][3] for k in ("a", "b")]
                require(max(0, a+b-128) <= exam["joint"] <= min(a, b), "joint")
                for name in ("threshold", "cause"):
                    pair = record[name]
                    require(0 <= pair["correct"] <= pair["changed"] <= 64, "pairs")
            totals[arm].append(records[0]["exam"]["joint"])
        d = control["dynamics"]
        require(d["seen"] == 275 and 0 <= d["checks"] <= d["seen"] and
                abs(d["gain"]) <= d["checks"], "bad development history")
        require(len(control["receipts"]) == 4 and control["revision"] not in control["receipts"],
                "missing revision")
        require(0 <= control["delegated"] <= 128 and
                (control["delegated"] == 0 or (d["checks"] >= 16 and d["gain"] > 0)), "premature use")
        for mode in others:
            scores = control["scores"][mode]
            require(0 <= scores["joint"] <= 128 and 0 <= scores["threshold"] <= 64 and
                    0 <= scores["cause"] <= 64, "score")
            others[mode].append(scores["joint"])
        for length in ("3", "6"):
            r = control["stress"][length]
            require(0 <= r["carry"] <= 128-r["abstain"] <= 128 and 0 <= r["cut"] <= 128, "depth")
    for pair in ("suffix-prefix", "binding-prefix", "binding-suffix", "binding-masked"):
        a, b = pair.split("-")
        comparison(alignment["comparisons"][pair], totals[a], totals[b])
    for key in ("cut", "binding"):
        comparison(sequence["comparisons"][key], others["carry"], others[key])
    return [{k: sum(v) for k, v in data.items()} for data in (totals, others)]


if __name__ == "__main__":
    print(audit(Path(sys.argv[1])))
