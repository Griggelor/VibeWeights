"""K7. Let the set of retrospective periods grow with experience."""
import json

import trial_criterion11k as previous
import trial_review11k as prior
from lesson11k import OPEN as VERSION, OPEN_MODES as MODES
from trial_choice11i import main
from trial_joint11d import ROOT
from vibeweights.school10 import require, digest, encode

SEEDS = tuple(range(1441, 1457))
SETTINGS = previous.SETTINGS


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/criterion11k.json").read_text(encoding="utf-8"))
    require(data["protocol"] == previous.VERSION and data["parent"] == previous.parent() and
            data["decision"] == previous.decision(data["groups"]), "invalid PT11K6 report")
    return digest(data)


def one(base, seed, inventory, folder=None):
    return prior.one(base, seed, inventory, folder, version=VERSION, settings=SETTINGS, modes=MODES)


def decision(groups):
    c = prior.compare(groups, SEEDS, SETTINGS, MODES)
    advantages = {m: all(row[m]["passed"] for row in c.values()) for m in MODES[1:]}
    return dict(comparisons=c, advantages=advantages, autonomous_release=False, grade_one=False)


def aggregate(rows, source):
    return prior.aggregate(rows, source, VERSION, SETTINGS, decision)


if __name__ == "__main__":
    main(SEEDS, parent, one, aggregate)
