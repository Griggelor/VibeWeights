"""PT11J7. A spending opportunity is not an obligation."""
import json

import trial_funding11j as prior
from lesson_funding11j import OPTIONAL as VERSION, OPEN_MODES as MODES, SETTINGS
from trial_choice11i import main
from trial_joint11d import ROOT
from vibeweights import peer11f
from vibeweights.school10 import require, digest, encode

SEEDS = tuple(range(1341, 1357))


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/funding11j.json").read_text(encoding="utf-8"))
    require(data["protocol"] == prior.VERSION and data["parent"] == prior.parent() and
            data["decision"] == prior.decision(data["groups"]), "invalid PT11J6 report")
    return digest(data)


def one(base, seed, inventory, folder=None):
    return prior.one(base, seed, inventory, folder, version=VERSION, modes=MODES)


def decision(groups):
    require(set(groups) == set(SETTINGS), "missing setting")
    comparisons, savings = {}, {}
    for s, rows in groups.items():
        require([r["seed"] for r in rows] == list(SEEDS) and
                [r["base"] for r in rows] == [r["base"] for r in groups["stable"]], "wrong starts")
        for r in rows:
            prior.validate(r, MODES)
            w = r["withdrawal"]
            require(w["exercise"]["funded"] is True and
                    type(w["delayed"]["funded"]) is bool and
                    w["immediate"]["funded"] is w["delayed"]["funded"] and
                    all(x["funded"] or x["choice"] == x["changed"] == 0 for x in w.values()),
                    "invalid missing feedback")
        comparisons[s] = {m: peer11f.compare(rows, "open", m) for m in MODES if m != "open"}
        savings[s] = sum(r["results"]["always"]["work"][0]-r["results"]["open"]["work"][0]
                         for r in rows)
    return dict(comparisons=comparisons, saved_examples=savings,
                optional=all(savings[s] > 0 and comparisons[s]["always"]["passed"] for s in SETTINGS),
                exploration=all(c["cautious"]["passed"] for c in comparisons.values()),
                autonomous_release=False, grade_one=False)


def aggregate(rows, source):
    groups = {s: [r[s] for r in rows] for s in SETTINGS}
    return dict(protocol=VERSION, parent=source, groups=groups, decision=decision(groups))


if __name__ == "__main__":
    main(SEEDS, parent, one, aggregate)
