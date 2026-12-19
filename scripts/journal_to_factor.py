"""Synthetic journal-to-weight trial. Uses an ephemeral, experiment-owned journal only."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from persistence_lab_01 import open_app, propose_adopt
from text_factor_trial import PLACES, SIGNS, CLASSES, dataset
from vibeweights.knowledge06 import current_rule
from vibeweights.text_factor import TextFactor

FOCUS = PLACES[0]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def key(text):
    places = [w for w in PLACES if w in text.split()]
    signs = [w for w in SIGNS if w + "." in text.split()]
    check(len(places) == len(signs) == 1, "synthetic input format")
    return places[0], signs[0]


def material(app, bound):
    # The explicitly scoped curriculum contains question strings and keys, never class labels.
    return [(text, current_rule(app, world=world, subject=sign, relation="material"))
            for text, (world, sign) in bound]


def revisions(tmp, bound):
    ids = {}
    practice, _ = dataset()
    with open_app(tmp) as app:
        for text, label in practice:
            world, sign = key(text)
            ids[world, sign] = propose_adopt(app, world,
                dict(subject=sign, relation="material", value=label))
        _, (world, sign) = next(row for row in bound if row[1][0] == FOCUS)
        app.semantic_fact("Unconfirmed conflicting value.", world=world, action="propose",
                          fact=dict(subject=sign, relation="material", value="Eisen"),
                          expected=ids[world, sign], session="pending")
        propose_adopt(app, "unrelated", dict(subject=sign, relation="material", value="Eisen"))
    with open_app(tmp) as app:
        taught = material(app, bound)
        check(taught == practice, "current approved values only")
    with open_app(tmp) as app:
        for text, old in taught:
            world, sign = key(text)
            if world == FOCUS:
                label = CLASSES[1 - CLASSES.index(old)]
                ids[world, sign] = propose_adopt(app, world,
                    dict(subject=sign, relation="material", value=label), expected=ids[world, sign])
    with open_app(tmp) as app:
        corrected = material(app, bound)
        changes = [(text, y) for (text, y), (_, old) in zip(corrected, taught) if y != old]
        check(len(changes) == 6 and all(key(q)[0] == FOCUS for q, _ in changes), "six local changes")
    with open_app(tmp) as app:
        for text, _ in changes:
            world, sign = key(text)
            result = app.semantic_fact("Withdraw synthetic assumption.", world=world,
                       action="withdraw", query=dict(subject=sign, relation="material"),
                       expected=ids[world, sign], session="withdraw")
            check(result["status"] == "WITHDRAWN", "explicit withdrawal")
    with open_app(tmp) as app:
        after = material(app, bound)
        check(all((y is None if key(q)[0] == FOCUS else y == previous)
                  for (q, y), (_, previous) in zip(after, corrected)), "scoped withdrawal")
    return taught, changes, after


def exercise(out):
    out.mkdir(exist_ok=False)
    practice, probes = dataset()
    bound = [(q, key(q)) for q, _ in practice]
    check(len({pair for _, pair in bound}) == 48, "distinct training pairs")
    with tempfile.TemporaryDirectory() as work:
        initial, changes, after = revisions(Path(work), bound)
    # The journal has been closed and removed. Replay the three authorized synthetic snapshots.
    expert = TextFactor.initialize(initial, seed=11)
    states = {"parent": asdict(expert)}
    expert.update(initial, steps=320)
    states["learned"] = asdict(expert)
    expert.update(changes, steps=40, only=FOCUS.casefold())
    states["corrected"] = asdict(expert)
    check(all(v is None for q, v in after if key(q)[0] == FOCUS), "entire room withdrawn")
    # Negative control: merely removing journal records has no effect on a loaded expert.
    states["without_propagation"] = asdict(expert)
    expert.withdraw(FOCUS.casefold())
    states["withdrawn"] = asdict(expert)
    cases = [p for p in probes if p["world"]]
    inputs = dict(states={"11": states}, questions=[p["text"] for p in cases])
    file = out/"cold-input.json"
    file.write_text(json.dumps(inputs, sort_keys=True), encoding="utf-8")
    outputs = []
    for _ in range(2):
        data = subprocess.check_output([sys.executable, str(Path(__file__).with_name("text_factor_trial.py")),
                                        "--cold", str(file)])
        outputs.append(json.loads(data)["11"])
    check(outputs[0] == outputs[1], "repeated cold inference")
    report = dict(contract="journal-to-factor-01", seed=11, initial_count=len(initial),
                  correction_count=len(changes), current_count=sum(v is not None for _, v in after),
                  cold_exact=True, stages={}, admission=False, predictions=outputs[0])
    for stage, answers in outputs[0].items():
        stats = dict(other=0, focus=0, new=0, abstain=0)
        for x, answer in zip(cases, answers):
            focus = x["world"] == FOCUS
            target = x["target"]
            if focus and stage == "corrected":
                target = CLASSES[1-CLASSES.index(target)]
            elif focus and stage in ("withdrawn", "without_propagation"):
                target = "Unknown"
            stats["focus" if focus else "other"] += int(target == answer)
            stats["new"] += int(target == answer and x["kind"] == "new")
            stats["abstain"] += int(answer == "Unknown")
        report["stages"][stage] = stats
    (out/"report.json").write_text(json.dumps(report, sort_keys=True, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    print(exercise(p.parse_args().out)["stages"])
