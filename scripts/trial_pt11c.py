"""Supervised PT11C trials. Train all branches before opening held-out panels."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import tempfile

import core11c as core
import stories11c as stories
from imagine11c import train_generated
from inquiry11c import MODES
from preschool_course11 import freeze
from trial_gate10 import run as readiness
from trial_preschool11 import ROOT, WORLDS, lesson
from trial_rates07 import SUBJECTS, examples, rng, step
from trial_school10 import probability
from vibeweights.school10 import digest, encode, require
from vibeweights.pt11c import (SEEDS, VERSION, SWITCH, OLD, MAIN, REFERENCE, FROZEN,
                              STORY_MODELS, FOLLOW, SUBJECT_ORDER, decision)


def prerequisites():
    root = ROOT/"docs/evidence"
    gate = readiness(root/"pt10")
    def read(name):
        return json.loads((root/name).read_text(encoding="utf-8"))
    a, b = read("pt11/preschool11.json"), read("pt11/questions11.json")
    require(gate == read("pt10/gate10.json") and gate["controlled_pilot_eligible"] and
            digest(gate) == a["pt10"] and digest(a) == b["parent"] and
            a["protocol"] == "pt11a-v1" and b["protocol"] == "pt11b-v1" and
            a["decision"]["bounded_pass"] and a["seeds"] == b["seeds"] and
            not set(SEEDS).intersection(a["seeds"]), "wrong prerequisite")
    return digest(b)


def follow(general, specialist, rate, practice):
    """Continue teaching old skills. A private switch keeps its local representation."""
    model = deepcopy(general)
    for subject, row in practice:
        step(model, subject, row, rate, 1.)
    require(all(model["heads"][name] == general["heads"][name]
                for name in ("omitted", "new", "switch")), "unrelated head changed")
    pair = [model, specialist if specialist is not None else model]
    decoded = json.loads(encode(pair))
    require(decoded == pair, "follow-up restart")
    return tuple(decoded)


def learn_all(start, seed, inventory):
    initial = digest(start)
    branches = {"before": (start, start)}
    logs = {}
    blocked = set(inventory)
    for mode in MODES:
        for rate in core.RATES:
            name = f"{mode}_{rate:g}"
            states, logs[name] = core.train(start, seed, rate, mode, inventory)
            for n, state in states.items():
                branches[f"{name}@{n}"] = (state, state)
    states, log = train_generated(start, seed, inventory)
    logs["generated"] = log
    for n, state in states.items():
        branches[f"generated@{n}"] = (state, state)
    for group in core.pools(seed):
        blocked.update(group)
    blocked.update(log.pop("queries"))
    for name, row in logs.items():
        require(row["cost"] == {"updates":192, "forwards":768}
                and row["restart_equal"] and row["inactive_equal"], "invalid learning receipt")
    fault = core.repair(start, seed, inventory)
    require(fault["receipt"] == logs[REFERENCE]["receipt"], "wrong correction target")

    ref = branches[REFERENCE+"@24"][0]
    # Two interventions and a specialist with a private copy of the learned core.
    branches["restore_core"] = (start, dict(shared=start["shared"], heads=ref["heads"]))
    branches["restore_head"] = (ref, dict(shared=ref["shared"], heads=start["heads"]))
    branches["private"] = (start, ref)
    practice = []
    for n in range(96):
        subject = ("old_a","old_b")[n%2]
        for x,y in examples(subject, f"{VERSION}-later-{n}", 8, seed):
            require(tuple(x) not in blocked, "repeated lesson")
            blocked.add(tuple(x))
            practice.append((subject, (x, y)))
    for name, rate in FOLLOW.items():
        if name == "private":
            pair = follow(start, ref, rate, practice)
        else:
            pair = follow(branches[name+"@24"][0], None, rate, practice)
        branches[name+"@96later"] = pair
    require(digest(start) == initial, "training changed origin")
    return branches, logs, fault, blocked


def panel(seed, split, blocked):
    # Independent reference, no stored training signals. Identical rows across arms.
    r = rng(VERSION, "switch-exam", split, seed)
    data = {"switch":[]}
    for _ in range(SWITCH):
        a,b,c = (r.uniform(-1,1) for _ in range(3))
        data["switch"].append(((a,b,c,1.), 5*a + 3*c > 7*b))
    for subject in SUBJECTS:
        data[subject] = examples(subject, VERSION+"-exam-"+split, OLD, seed)
    for rows in data.values():
        for x,_ in rows:
            require(tuple(x) not in blocked, "held-out overlap")
            blocked.add(tuple(x))
    return data


def flags(pair, data):
    general, specialist = pair
    return {s:[(probability(specialist if s=="switch" else general, s, x) >= .5) == y
               for x,y in data[s]] for s in SUBJECT_ORDER}


def changes(before, after):
    return [sum(after), sum(a and not b for a,b in zip(before, after, strict=True)),
            sum(b and not a for a,b in zip(before, after, strict=True))]


def assess(seed, frozen, books):
    models, logs, fault, reserved = frozen
    stamp = digest(models)
    blocked = reserved.copy()
    scores = {}
    for split in ("same", "fresh"):
        data = panel(seed, split, blocked)
        baseline = flags(models["before"], data)
        for key, pair in models.items():
            if split == "fresh" and key != "before" and not key.endswith("@96later"):
                continue
            got = flags(pair, data)
            output = key if split == "same" else key.replace("@96later","")+"@fresh"
            scores[output] = [changes(baseline[s], got[s]) for s in SUBJECT_ORDER]
    cases = stories.panel(seed)
    for case in cases:
        for signal in case.signals:
            require(signal+(1.,) not in blocked, "story signal overlap")
            blocked.add(signal+(1.,))
    results = {}
    for name in STORY_MODELS:
        model = models[name+"@24"][1]
        predictions = [tuple(probability(model, "switch", x+(1.,)) for x in case.signals)
                       for case in cases]
        results[name] = stories.evaluate(cases, predictions, books)
    require(stamp == digest(models), "evaluation changed checkpoint")
    drift = {key: [round(row["drift"]["24"][part], 8) for part in ("shared","switch")]
             for key,row in logs.items()}
    return dict(scores=scores, stories=results, drift=drift,
                generated=logs["generated"]["synthetic"],
                replay={k:v for k,v in fault.items() if not k.endswith("receipt")})


def aggregate(all_runs, parent):
    require(len(all_runs) == len(SEEDS), "incomplete runs")
    data = dict(protocol=VERSION, parent=parent, seeds=list(SEEDS),
                subjects=list(SUBJECT_ORDER), measures=["hits","lost","gained"],
                work=dict(rounds=24, updates=192, forwards=768, diverse_distances=2016,
                          follow_updates=768, private_extra_weights=16),
                generated=[row["generated"] for row in all_runs],
                replay=[row["replay"] for row in all_runs],
                drift={key:[row["drift"][key] for row in all_runs] for key in all_runs[0]["drift"]},
                scores={}, stories={}, story_by_seed={})
    for key in all_runs[0]["scores"]:
        data["scores"][key] = [row["scores"][key] for row in all_runs]
    for name in STORY_MODELS:
        totals = {arm:Counter() for arm in stories.ARMS}
        paired = []
        for row in all_runs:
            results = row["stories"][name]
            for arm, counts in results.items():
                totals[arm].update(counts)
            paired.append([results["hard"]["wrong"], results["selective"]["wrong"],
                           results["selective"]["abstain"]])
        data["stories"][name] = totals
        data["story_by_seed"][name] = paired
    return dict(**data, decision=decision(data))


def run(folder):
    parent = prerequisites()
    folder.mkdir(exist_ok=True, parents=True)
    require(not any(folder.iterdir()), "empty journal directory required")
    frozen = []
    for seed in SEEDS:
        models, _, inventory = freeze(folder, seed)
        branch = learn_all(models["spaced96"], seed, inventory)
        frozen.append(branch)
        # Optional durable end states. Earlier stages are reproducible from the menus.
        models, logs, fault, _ = branch
        payload = encode(dict(protocol=VERSION, seed=seed, models=models, logs=logs, replay=fault))
        path = folder/f"pt11c-{seed}.json"
        path.write_text(payload, encoding="utf-8")
        require(path.read_text(encoding="utf-8") == payload, "snapshot mismatch")
    books = [lesson(i, roles)["taught"] for i,roles in enumerate(WORLDS)]
    rows = [assess(seed, state, books) for seed,state in zip(SEEDS,frozen,strict=True)]
    return aggregate(rows, parent)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
