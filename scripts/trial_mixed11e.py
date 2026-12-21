"""E6. Test the fixed combined question policy on a fresh cohort."""
import argparse
import json
from pathlib import Path
import tempfile

import trial_offers11e as e5
from preschool_course11 import freeze
from vibeweights.school10 import digest, encode, require

VERSION = "pt11e6-v1"
SEEDS = tuple(range(841,857))


def source():
    report = json.loads((e5.ROOT/"docs/evidence/pt11/offers11e.json").read_text(encoding="utf-8"))
    require(report["protocol"]==e5.VERSION and report["parent"]==e5.source()
            and e5.decision(report["worlds"])==report["decision"], "bad E5 evidence")
    return digest(report)


def one(base,seed,inventory,folder=None):
    return e5.one(base,seed,inventory,folder,revised=True)


def aggregate(rows,parent):
    groups = {w:[r[w] for r in rows] for w in e5.WORLDS}
    return dict(protocol=VERSION,parent=parent,worlds=groups,decision=e5.decision(groups,True),
                costs=dict(direct=192,updates=216,conditional_forwards=512,free_forwards=768,
                           additional_mixed=64,mixed_distances=24*48+sum(range(25,48)),
                           fallback_forwards=672))


def run(folder):
    parent = source()
    folder.mkdir(exist_ok=True,parents=True)
    require(not any(folder.iterdir()),"empty folder required")
    rows = []
    for seed in SEEDS:
        states,_,inv = freeze(folder,seed)
        rows.append(one(states["spaced96"],seed,inv,folder))
    return aggregate(rows,parent)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir",type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
