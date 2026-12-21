"""I7. Fund a new proposal assembled from previously tested local programs."""
import json

import trial_choice11i as choice
from trial_joint11d import ROOT
from vibeweights.school10 import digest, require

VERSION = choice.EXTENDED
SEEDS = tuple(range(1221, 1237))
SETTINGS = ("stable", "return", "xor")
MODES = ("learned", "random", "fixed")


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/choice11i.json").read_text(encoding="utf-8"))
    require(prior["protocol"] == choice.VERSION and prior["parent"] == choice.parent() and
            prior["decision"] == choice.decision(prior["groups"]), "bad choice report")
    return digest(prior)


def one(base, seed, inventory, folder=None):
    return choice.one(base, seed, inventory, folder, version=VERSION, settings=SETTINGS, modes=MODES)


def decision(groups):
    c = choice.compare(groups, SEEDS, SETTINGS, MODES)
    for rows in groups.values():
        for row in rows:
            for mode, r in row["results"].items():
                proposed = r["programmes"]
                require(sum(proposed.values()) == (0 if mode == "fixed" else 62) and
                        all(2 <= len(p) <= 4 and set(p) <= set("LGW") and type(v) is int and
                            0 < v <= 62 for p, v in proposed.items()) and
                        all(v <= proposed.get(k[6:], 0) for k, v in r["counts"].items()
                            if k.startswith("combo:")), "unexpected programme")
    return dict(comparisons=c, composition=all(x["passed"] for v in c.values() for x in v.values()),
                autonomous_release=False, grade_one=False)


def aggregate(rows, source):
    return choice.aggregate(rows, source, VERSION, SETTINGS, decision)


if __name__ == "__main__":
    choice.main(SEEDS, parent, one, aggregate)
