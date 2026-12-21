"""K6. Can growing local scoring functions improve on the previous rule?"""
import json

import trial_review11k as prior
from lesson_criterion11k import VERSION, MODES, DELAYS, FIXED, Evaluator
from trial_choice11i import main
from trial_joint11d import ROOT
from vibeweights.school10 import require, digest, encode

SEEDS = tuple(range(1421, 1437))
SETTINGS = ("stable", "temporary", "lasting", "turn")


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/review11k.json").read_text(encoding="utf-8"))
    require(data["protocol"] == prior.VERSION and data["parent"] == prior.parent() and
            data["decision"] == prior.decision(data["groups"]), "invalid PT11K report")
    return digest(data)


def one(base, seed, inventory, folder=None):
    return prior.one(base, seed, inventory, folder, version=VERSION, settings=SETTINGS,
                     modes=MODES, factory=Evaluator)


def decision(groups):
    c = prior.compare(groups, SEEDS, SETTINGS, MODES)
    for rows in groups.values():
        for row in rows:
            for m, r in row["results"].items():
                require(len(r["delays"]) == len(DELAYS) and sum(r["delays"]) == 64
                        and len(r["centers"]) == 2 and
                        all(type(k) is int and k >= 0 for k in
                            [*r["centers"], *r["delays"], r["trained"], r["changed"]])
                        and sum(r["centers"]) <= r["trained"] <= 318 and r["changed"] <= 64
                        and (m not in FIXED or r["delays"][DELAYS.index(FIXED[m])] == 64)
                        and (m != "raw" or r["changed"] == r["trained"] == 0),
                        "invalid private evaluator")
    def wins(*modes):
        return all(v[m]["passed"] for v in c.values() for m in modes)
    return dict(comparisons=c, criterion=wins("raw"), timing=wins("instant", "lag4", "lag8"),
                features=wins("scalar"), autonomous_release=False, grade_one=False)


def aggregate(rows, source):
    return prior.aggregate(rows, source, VERSION, SETTINGS, decision)


if __name__ == "__main__":
    main(SEEDS, parent, one, aggregate)
