"""I1–6. Compare learning paths, delayed review and private reversibility."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

import trial_growth11h as growth
from cost11i import costs
from lesson11i import (VERSION, EXTENDED, SETTINGS, MODES, ROLES, course, material,
                       truth, predict, ledger11i)
from preschool_course11 import freeze
from trial_change11h import panel, grade, legacy
from trial_joint11d import ROOT
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import digest, encode, require

SEEDS = tuple(range(1201, 1217))


def parent():
    prior = json.loads((ROOT/"docs/evidence/pt11/growth11h.json").read_text(encoding="utf-8"))
    require(prior["protocol"] == growth.VERSION and prior["parent"] == growth.parent() and
            prior["decision"] == growth.decision(prior["groups"]), "bad H6 report")
    return digest(prior)


def repair(base, run, train, case):
    fresh = train(withdraw=case)
    revised = train(resume=run["checkpoint"], withdraw=case)
    require(fresh["saved"] == revised["saved"] and fresh["checkpoint"] == run["checkpoint"],
            "inexact restoration")
    before, after = run["events"], fresh["events"]
    require(before[:17] == after[:17] and [e["b"] for e in before] == [e["b"] for e in after]
            and all(a["b"] == b["b"] for a, b in zip(run["states"], fresh["states"], strict=True)),
            "withdrawal leaked")
    item = after[17]["a"]
    if case == "feedback":
        require(not item["check"] and item["later"] == [None, None] and
                fresh["states"][:19] == run["states"][:19] and
                item["pick"] == before[17]["a"]["pick"], "future feedback leaked")
    else:
        require(item["labels"] == [None]+before[17]["a"]["labels"][1:], "wrong exercise")
    try:
        ledger11i.restore(base, run["token"], len(after), fresh["saved"][0], run["saved"][1])
    except ValueError:
        pass
    else:
        raise ValueError("unapproved revision")
    changed = sum(a["a"]["pick"] != b["a"]["pick"] for a, b in zip(before, after, strict=True))
    return fresh["heads"]["a"], changed


def summarize(run, extended):
    states, events = run["states"], run["events"]
    flat = [e[o] for e in events for o in ROLES]
    def uncorrected(e):
        return min(e["order"], key=lambda k: round(e["loss"][k], 12))
    result = dict(counts=dict(Counter(e["pick"] for e in flat)),
                  asked=sum(e["axis"] is not None for e in flat),
                  used=sum(e["queued"] for e in flat if e["pick"] not in ("wait", "recall")),
                  switches=sum(e[o]["pick"] == "recall" and states[i][o][0] != states[i+1][o][0]
                               for i, e in enumerate(events) for o in ROLES),
                  widths=[len(states[-1][o][2]) for o in ROLES],
                  changed=sum(e["pick"] != uncorrected(e) for e in flat),
                  costs=costs(events, states))
    if extended:
        result["programmes"] = dict(Counter(k[6:] for e in flat for k in e["order"]
                                            if k.startswith("combo:")))
    return result


def lesson(base, seed, setting, inventory, folder, version, modes):
    rows, seen = material(seed, setting, inventory, version)
    def confirm(n, o, x):
        return truth(setting, n, o, x)
    def train(mode="learned", **kw):
        return course(base, seed, setting, mode, rows, confirm, version=version, **kw)
    runs = {m: train(m) for m in modes}
    main = runs["learned"]
    corrected = {case: repair(base, main, train, case) for case in ("exercise", "feedback")}
    for run in runs.values():
        ledger11i.restore(base, run["token"], len(rows), *run["saved"])
    xs = panel(rng(version, "exam", seed), seen, 512)
    targets = {n: {o: [confirm(n, o, x) for x in xs] for o in ROLES} for n in (16, 24, 32)}
    results, records, withdrawal = {}, {}, {}
    for mode, run in runs.items():
        result = summarize(run, version == EXTENDED)
        for key, n in (("early", 16), ("mid", 24), ("after", 32)):
            probs = {o: predict(base, run["states"][n][o][1:], xs) for o in ROLES}
            result[key], result["brier"] = grade(probs, targets[n])
        results[mode] = result
        records[mode] = dict(events=run["events"], heads=run["heads"], results=result["after"])
    active = predict(base, main["heads"]["a"][1:], xs)
    for case, (head, count) in corrected.items():
        revised = predict(base, head[1:], xs)
        withdrawal[case] = dict(exact=True, choice=count, changed=sum(
            (p >= .5) != (q >= .5) for p, q in zip(active, revised, strict=True)))
    if folder is not None:
        payload = dict(seed=seed, setting=setting, base=base, runs=records)
        (folder/f"{seed}-{setting}.json").write_text(encode(payload), encoding="utf-8")
    return dict(seed=seed, base=digest(base), results=results, withdrawal=withdrawal,
                record=digest(records))


def one(base, seed, inventory, folder=None, *, version=VERSION, settings=SETTINGS, modes=MODES):
    stamp = digest(base)
    before = legacy(base, seed, inventory)
    results = {s: lesson(base, seed, s, inventory, folder, version, modes) for s in settings}
    require(stamp == digest(base) and before == legacy(base, seed, set()), "old skills changed")
    for mode in modes:
        require(results["stable"]["results"][mode]["early"] ==
                results["return"]["results"][mode]["early"], "future leaked")
    return results


def validate(row, modes):
    require(set(row["results"]) == set(modes) and len(row["record"]) == len(row["base"]) == 64,
            "missing evidence")
    for mode, result in row["results"].items():
        for phase in ("early", "mid", "after"):
            peer11f.check_scores(result[phase])
        counts, work = result["counts"], result["costs"]
        require(sum(counts.values()) == 64 and len(result["widths"]) == len(result["brier"]) == 2
                and all(type(n) is int and n >= 0 for n in [*counts.values(), *work.values(),
                                                           *result["widths"]])
                and all(0 <= v <= 1 for v in result["brier"]) and work["teacher_answers"] == 576
                and work["peer_requests"] == result["asked"] <= 64
                and work["discarded_candidates"]+64 == work["raw_candidates"]
                and work["selected_training_examples"] <= work["tested_training_examples"]
                and 0 <= result["used"] <= 4*counts.get("wait", 0)
                and 0 <= result["switches"] <= counts.get("recall", 0)
                and 0 <= result["changed"] <= 64, "invalid choices")
        require(not (mode.startswith("no_") and mode[3:] in counts)
                and (mode != "local" or result["asked"] == 0)
                and (mode != "raw" or result["changed"] == 0)
                and (mode != "discard" or result["used"] == 0)
                and (mode != "practice" or counts == {"learn": 64})
                and (mode != "plain" or counts.keys() <= {"learn", "grow", "wait"}), "bad control")
    for case in ("exercise", "feedback"):
        e = row["withdrawal"][case]
        require(e["exact"] is True and 0 <= e["changed"] <= 512 and
                0 <= e["choice"] <= 15-(case == "feedback"), "bad replay")


def compare(groups, seeds, settings, modes):
    require(set(groups) == set(settings), "missing setting")
    contrasts = {}
    bases = [r["base"] for r in groups["stable"]]
    for setting, rows in groups.items():
        require([r["seed"] for r in rows] == list(seeds) and [r["base"] for r in rows] == bases,
                "wrong starts")
        for row in rows:
            validate(row, modes)
        contrasts[setting] = {m: peer11f.compare(rows, "learned", m) for m in modes if m != "learned"}
    return contrasts


def decision(groups):
    c = compare(groups, SEEDS, SETTINGS, MODES)
    return dict(comparisons=c, correction=all(v["raw"]["passed"] for v in c.values()),
                selection=all(v[m]["passed"] for v in c.values() for m in ("plain", "practice")),
                help=c["split"]["local"]["passed"], recall=c["return"]["no_recall"]["passed"],
                growth=c["xor"]["no_grow"]["passed"], autonomous_release=False, grade_one=False)


def aggregate(rows, source, version=VERSION, settings=SETTINGS, assess=decision):
    groups = {s: [row[s] for row in rows] for s in settings}
    return dict(protocol=version, parent=source, groups=groups, decision=assess(groups),
                costs=dict(attempts=160, probes=64, later=64))


def main(seeds=SEEDS, source=parent, run=one, report=aggregate):
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path)
    args = parser.parse_args()
    prior = source()
    with tempfile.TemporaryDirectory() as tmp:
        folder = args.journal_dir or Path(tmp)
        folder.mkdir(exist_ok=True, parents=True)
        require(not any(folder.iterdir()), "empty folder required")
        rows = []
        for seed in seeds:
            states, _, inv = freeze(folder, seed)
            rows.append(run(states["spaced96"], seed, inv, folder))
        print(encode(report(rows, prior)))


if __name__ == "__main__":
    main()
