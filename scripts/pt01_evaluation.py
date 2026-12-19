"""Answer scoring runs outside of the inference processes."""
import json
from pathlib import Path
from pt01_inputs import read_file, inputs, WORLDS


def score(rows, folder, split, family):
    labels = read_file(folder, split + "-labels.json")
    labels.update(read_file(folder, split + "-control-labels.json"))
    ids = [k for k, _ in inputs(folder, family, split)]
    if [r["key"] for r in rows] != ids or len(ids) != 9:
        raise ValueError("fixed family membership required")
    successes = []
    for r in rows:
        a = r["answer"]
        successes.append(a["terminated"] is True and a["text"].strip().casefold() ==
                         labels[r["key"]].casefold())
    return dict(correct=successes, applications=sum(successes[:4]), controls=sum(successes[4:]))


def comparison(parent, child):
    gains = sum(b and not a for a, b in zip(parent["correct"][:4], child["correct"][:4]))
    losses = sum(a and not b for a, b in zip(parent["correct"], child["correct"]))
    return dict(gains=gains, losses=losses,
                passed=parent["applications"] <= 1 and parent["controls"] == 5
                and child["applications"] >= 3 and child["controls"] == 5
                and gains >= 2 and losses == 0)


def baseline(report, folder):
    family = report["family"]
    if family not in WORLDS or report["contract"] != "pt01-parent-v1":
        raise ValueError("unknown source")
    scores = {a: score([x for x in report["rows"] if x["arm"] == a], folder,
                       "development", family) for a in ("blind", "scoped", "both", "reverse")}
    return dict(scores=scores, gate=comparison(scores["blind"], scores["scoped"]))
