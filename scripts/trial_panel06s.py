"""Known-data sensitivity study. Score each decision under both possible truths."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import tempfile

from trial_scope06s import (Classroom, DATA, LIVE, Refused, clone, corpus, laboratory, pair,
                           protected, require, setup, start, weights)


def run_arm(pop, sensor, tasks, mode, first, second):
    labels = [first, second] if mode == "both" else [first]
    controls = [pair(r, value) for f in tasks for r,value in zip(f["check"], labels)]
    engine = Classroom(pop, sensor, LIVE, controls, review=mode)
    initial = weights(pop, sensor, tasks)
    frozen = protected(pop)
    report = []
    for f in tasks:
        before = engine.version()
        try:
            event = engine.topic([pair(r, True) for r in f["change"]], before)
        except Refused as exc:
            require("Gegenprobe bestätigt" in str(exc) and before == engine.version(),
                    "wrong refusal or partial write")
            event = None
        stats = engine.last
        if event is not None:
            action = engine._target(event)
            require(len(action["witnesses"]) == len(labels) and
                    {u["episode"] for u in action["updates"]} == set(action["ids"])
                    and not set(action["witnesses"]).intersection(action["ids"]),
                    "witness trained a head")
        # No information about this evaluation is used during an application.
        expected = first and (second or mode != "both")
        answers = [engine.diagnose(*pair(r, expected)) for r in f["held"]]
        keep = sum(a["answers"] == [pair(r)[1]] for a,r in zip(answers, f["held"], strict=True))
        switch = sum(a["answers"] == [pair(r,True)[1]] for a,r in zip(answers, f["held"], strict=True))
        require(all(a["released"] is None and a["calls"] == 6 for a in answers), "held conditions")
        report.append(dict(kind=f["kind"], accepted=event is not None, if_keep=keep,
                           if_switch=switch, **stats))
        require((event is not None) == expected and (switch if expected else keep) == 4,
                "unexpected switch or answer")
        require(stats["calls"] <= (72 if mode == "both" else 54)
                and (first or mode == "after" or stats["calls"] == 6), "cost bound")
    current = weights(pop, sensor, tasks)
    require(frozen == protected(pop) and all(
        (initial[r["kind"]] != current[r["kind"]]) == r["accepted"] for r in report),
        "unintended head changes")
    return dict(review=mode, support=labels, rows=report)


def run():
    tasks = corpus()
    arms = []
    for flipped in (False, True):
        snapshots, sensor = setup(tasks, flipped)
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            with laboratory(directory/"origin.db", snapshots, sensor) as pop:
                start(pop, sensor, tasks, 91 if flipped else 0)
                for mode in ("after", "before", "both"):
                    # Single-check arms do not receive a second datum or count it twice.
                    for first, second in product((False, True), (False,True) if mode == "both" else (None,)):
                        path = directory / f"arm-{len(arms)}.db"
                        clone(pop.db, path)
                        with laboratory(path, snapshots, sensor) as other:
                            arms.append(dict(flipped=flipped,
                                             **run_arm(other, sensor, tasks, mode, first, second)))
    return dict(passed=True, sha256=sha256(DATA.read_bytes()).hexdigest(), arms=arms)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, ensure_ascii=False))
