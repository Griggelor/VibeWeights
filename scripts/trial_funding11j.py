"""PT11J6. Allocate extra passes and private neurons before seeing their effect."""
from collections import Counter
import json
from math import fsum

import trial_strategy11j as prior
from lesson_funding11j import VERSION, SETTINGS, MODES, ROLES, LAG, course, ledger11i
from lesson11j import truth, material, predict, CASES
from trial_change11h import panel, grade, legacy
from trial_choice11i import main
from trial_joint11d import ROOT
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import require, digest, encode

SEEDS = tuple(range(1321, 1337))


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/strategy11j.json").read_text(encoding="utf-8"))
    require(data["protocol"] == prior.VERSION and data["parent"] == prior.parent() and
            data["decision"] == prior.decision(data["groups"]), "invalid PT11J report")
    return digest(data)


def summary(run):
    events, states = run["events"], run["states"]
    flat = [e[o] for e in events for o in ROLES]
    counts = Counter(e["action"] for e in flat)
    basis = sum(4*(len(states[i][o][2])+len(states[i+1][o][2]))
                for i, e in enumerate(events) for o in ROLES if e[o]["action"] == "G")
    return dict(counts=[counts[k] for k in ("R", "G", None)],
                work=[4*(len(flat)+counts["R"]+counts["G"]), basis],
                now=fsum(e["gain"] or 0. for e in flat)/len(flat),
                late=fsum(e["later"] or 0. for e in flat)/(len(flat)-LAG*len(ROLES)))


def repair(base, run, train, case, at):
    fresh = train(withdraw=(case, at))
    revised = train(resume=run["checkpoint"], withdraw=(case, at))
    require(revised["saved"] == fresh["saved"] and fresh["checkpoint"] == run["checkpoint"],
            "inexact recovery")
    for k in ("events", "states", "baseline"):
        before, after = run[k], fresh[k]
        boundary = at-1 if k == "events" else at+(case != "exercise")
        require(before[:boundary] == after[:boundary] and
                all(x["b"] == y["b"] for x, y in zip(before, after, strict=True)), "feedback leaked")
    before, after = run["events"], fresh["events"]
    if case != "exercise":
        require(before[at-1]["a"]["action"] == after[at-1]["a"]["action"], "retroactive action")
    key = {"exercise": "labels", "immediate": "now", "delayed": "late"}[case]
    require(after[at-1]["a"][key][0] is None, "missing withdrawal")
    try:
        ledger11i.restore(base, run["token"], len(after), fresh["saved"][0], run["saved"][1])
    except ValueError:
        pass
    else:
        raise ValueError("unapproved revision")
    count = sum(x["a"]["action"] != y["a"]["action"] for x, y in zip(before, after, strict=True))
    return fresh["states"][-1]["a"], dict(exact=True, round=at, choice=count)


def lesson(base, seed, setting, inventory, folder, version, modes):
    rows, seen = material(seed, setting, inventory, version)
    def confirm(n, o, x):
        return truth(setting, n, o, x)
    def train(mode=modes[0], **kw):
        return course(base, seed, setting, mode, rows, confirm, version=version, **kw)
    runs = {m: train(m) for m in modes}
    primary = runs[modes[0]]
    source = next((i for i in [*range(17, 28), *range(16, 12, -1)]
                   if primary["events"][i-1]["a"]["action"]), 18)
    interventions = {"exercise": 18, "immediate": source, "delayed": source+LAG}
    changes = {case: repair(base, primary, train, case, at) for case, at in interventions.items()}
    for run in runs.values():
        ledger11i.restore(base, run["token"], len(rows), *run["saved"])
    xs = panel(rng(version, "exam", seed), seen, 512)
    targets = {n: {o: [confirm(n, o, x) for x in xs] for o in ROLES} for n in (16, 24, 32)}
    results, records, withdrawal = {}, {}, {}
    for mode, run in runs.items():
        result = summary(run)
        for key, n in (("early", 16), ("mid", 24), ("after", 32)):
            probabilities = {o: predict(base, run["states"][n][o][1:], xs) for o in ROLES}
            result[key], result["brier"] = grade(probabilities, targets[n])
        results[mode] = result
        records[mode] = {k: run[k] for k in ("events", "states", "baseline")}
    active = predict(base, primary["states"][-1]["a"][1:], xs)
    for case, (head, record) in changes.items():
        revised = predict(base, head[1:], xs)
        record["changed"] = sum((x >= .5) != (y >= .5) for x, y in zip(active, revised, strict=True))
        if version != VERSION:
            record["funded"] = case == "exercise" or primary["events"][source-1]["a"]["action"] is not None
        withdrawal[case] = record
    if folder is not None:
        data = dict(seed=seed, setting=setting, base=base, runs=records)
        (folder/f"{seed}-{setting}.json").write_text(encode(data), encoding="utf-8")
    return dict(seed=seed, base=digest(base), results=results, withdrawal=withdrawal,
                record=digest(records))


def one(base, seed, inventory, folder=None, *, version=VERSION, modes=MODES):
    stamp = digest(base)
    before = legacy(base, seed, inventory)
    groups = {s: lesson(base, seed, s, inventory, folder, version, modes) for s in SETTINGS}
    require(stamp == digest(base) and before == legacy(base, seed, set()), "old skills changed")
    for mode in modes:
        require(all(groups[s]["results"][mode]["early"] == groups["stable"]["results"][mode]["early"]
                    for s in ("return", "turn")), "future leaked")
    return groups


def validate(row, modes=MODES):
    require(set(row["results"]) == set(modes) and set(row["withdrawal"]) == set(CASES)
            and len(row["record"]) == len(row["base"]) == 64, "missing evidence")
    for m, r in row["results"].items():
        for phase in ("early", "mid", "after"):
            peer11f.check_scores(r[phase])
        repeat, grow, unused = r["counts"]
        require(all(type(v) is int and v >= 0 for v in [*r["counts"], *r["work"]]) and
                repeat+grow+unused == 64 and len(r["brier"]) == 2 and
                all(0 <= v <= 1 for v in r["brier"]) and -1 <= r["now"] <= 1 and -1 <= r["late"] <= 1
                and r["work"][0] == 4*(64+repeat+grow) and
                (m in ("open", "cautious") or unused == {"always": 0, "base": 64}.get(m, 32)), "invalid effort")
        if m in ("adaptive", "fixed", "random"):
            require(r["counts"] == [16, 16, 32] and r["work"] == [384, 512], "unequal training")
        if m in ("repeat", "grow"):
            require(grow == (32 if m == "grow" else 0), "wrong action")
    for case, r in row["withdrawal"].items():
        require(r["exact"] is True and 0 <= r["changed"] <= 512 and 13 <= r["round"] <= 31
                and 0 <= r["choice"] <= 32-r["round"]+(case == "exercise"), "invalid intervention")
    require(row["withdrawal"]["exercise"]["round"] == 18 and
            row["withdrawal"]["delayed"]["round"] == row["withdrawal"]["immediate"]["round"]+LAG,
            "wrong withdrawal window")


def decision(groups):
    require(set(groups) == set(SETTINGS), "missing setting")
    c = {}
    pairs = (("adaptive", "fixed"), ("adaptive", "random"), ("flex", "repeat"),
             ("flex", "grow"), ("flex", "base"), ("always", "flex"))
    for s, rows in groups.items():
        require([r["seed"] for r in rows] == list(SEEDS) and
                [r["base"] for r in rows] == [r["base"] for r in groups["stable"]], "wrong starts")
        for r in rows:
            validate(r)
        c[s] = {m+"_"+k: peer11f.compare(rows, m, k) for m, k in pairs}
    def wins(*keys):
        return all(v[k]["passed"] for v in c.values() for k in keys)
    return dict(comparisons=c, timing=wins("adaptive_fixed", "adaptive_random"),
                type_choice=wins("flex_repeat", "flex_grow"), extra=wins("flex_base"),
                doubling=wins("always_flex"), autonomous_release=False, grade_one=False)


def aggregate(rows, source):
    groups = {s: [r[s] for r in rows] for s in SETTINGS}
    return dict(protocol=VERSION, parent=source, groups=groups, decision=decision(groups))


if __name__ == "__main__":
    main(SEEDS, parent, one, aggregate)
