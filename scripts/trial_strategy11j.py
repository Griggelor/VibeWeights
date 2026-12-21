"""Matched strategy comparisons and independent withdrawals for PT11J."""
from collections import Counter
import json
from math import fsum

import trial_compose11i as prior
from lesson11j import (VERSION, SETTINGS, MODES, NAMES, WIDTHS, CASES, LAG, ROLES, FIXED,
                       course, material, truth, predict, ledger11i)
from trial_change11h import panel, grade, legacy
from trial_choice11i import main
from trial_joint11d import ROOT
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import require, digest, encode

SEEDS = tuple(range(1301, 1317))


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/compose11i.json").read_text(encoding="utf-8"))
    require(data["protocol"] == prior.VERSION and data["parent"] == prior.parent() and
            data["decision"] == prior.decision(data["groups"]), "invalid PT11I evidence")
    return digest(data)


def repair(base, run, train, case):
    fresh = train(modes=("adaptive",), withdraw=case)
    revised = train(modes=("adaptive",), withdraw=case, resume=run["checkpoint"])
    require(fresh["saved"] == revised["saved"] and fresh["checkpoint"] == run["checkpoint"],
            "inexact restoration")
    before, after = run["events"]["adaptive"], fresh["events"]["adaptive"]
    boundary = 17 if case == "exercise" else 18
    require(before[:boundary] == after[:boundary] and run["frames"][:17] == fresh["frames"][:17]
            and run["states"][:boundary+1] == fresh["states"][:boundary+1], "feedback leaked")
    for x, y in ((before, after), (run["frames"], fresh["frames"]), (run["states"], fresh["states"])):
        require(all(p["b"] == q["b"] for p, q in zip(x, y, strict=True)), "changed other head")
    frame = fresh["frames"][17]["a"]
    field = {"exercise": "labels", "immediate": "now", "delayed": "late"}[case]
    require(frame[field].count(None) == (1 if case == "exercise" else 2), "missing withdrawal")
    try:
        ledger11i.restore(base, run["token"], len(after), fresh["saved"][0], run["saved"][1])
    except ValueError:
        pass
    else:
        raise ValueError("unapproved revision")
    changes = [(x["a"], y["a"]) for x, y in zip(before, after, strict=True)]
    return fresh["states"][-1]["a"][after[-1]["a"]["pick"]], dict(
        exact=True, width=sum(len(a["order"]) != len(b["order"]) for a, b in changes),
        choice=sum(a["pick"] != b["pick"] for a, b in changes))


def summarize(mode, log, frames):
    flat = [item[o] for item in log for o in ROLES]
    widths = Counter(len(e["order"]) for e in flat)
    now = [frames[i][o]["immediate"][e[o]["pick"]] for i, e in enumerate(log) for o in ROLES]
    late = [frames[i+LAG][o]["delayed"][e[o]["pick"]] for i, e in enumerate(log[:-LAG]) for o in ROLES]
    return dict(widths=[widths[w] for w in WIDTHS], picks=dict(Counter(e["pick"] for e in flat)),
                now=fsum(now)/len(now), late=fsum(late)/len(late),
                comparisons=sum(w*count*(12 if mode == "full" else 24//w)
                                for w, count in widths.items()))


def lesson(base, seed, setting, inventory, folder):
    rows, seen = material(seed, setting, inventory)
    def confirm(n, o, x):
        return truth(setting, n, o, x)
    def train(**kwargs):
        return course(base, seed, setting, rows, confirm, **kwargs)
    run = train()
    states, frames, events = (run[k] for k in ("states", "frames", "events"))
    ledger11i.restore(base, run["token"], len(rows), *run["saved"])
    corrected = {case: repair(base, run, train, case) for case in CASES}
    # All labels and exam scores below are outside the course and revision path.
    xs = panel(rng(VERSION, "exam", seed), seen, 512)
    targets = {n: {o: [confirm(n, o, x) for x in xs] for o in ROLES} for n in (16, 24, 32)}
    results, cache = {}, {}

    def forecasts(n, mode, o):
        key = events[mode][n-1][o]["pick"]
        if (n, o, key) not in cache:
            cache[n, o, key] = predict(base, states[n][o][key][1:], xs)
        return cache[n, o, key]

    for mode, log in events.items():
        result = summarize(mode, log, frames)
        for phase, n in (("early", 16), ("mid", 24), ("after", 32)):
            result[phase], result["brier"] = grade({o: forecasts(n, mode, o) for o in ROLES}, targets[n])
        results[mode] = result
    withdrawal = {}
    for case, (head, record) in corrected.items():
        revised = predict(base, head[1:], xs)
        record["changed"] = sum((x >= .5) != (y >= .5) for x, y in
                                zip(forecasts(32, "adaptive", "a"), revised, strict=True))
        withdrawal[case] = record
    if folder is not None:
        payload = dict(seed=seed, setting=setting, base=base, frames=frames, states=states, events=events)
        (folder/f"{seed}-{setting}.json").write_text(encode(payload), encoding="utf-8")
    return dict(seed=seed, base=digest(base), results=results, withdrawal=withdrawal,
                record=digest([frames, events, states]))


def one(base, seed, inventory, folder=None):
    stamp = digest(base)
    before = legacy(base, seed, inventory)
    groups = {s: lesson(base, seed, s, inventory, folder) for s in SETTINGS}
    require(stamp == digest(base) and before == legacy(base, seed, set()), "old skills changed")
    for mode in MODES:
        require(all(groups[s]["results"][mode]["early"] == groups["stable"]["results"][mode]["early"]
                    for s in ("return", "turn")), "future leaked")
    return groups


def validate(row):
    require(set(row["results"]) == set(MODES) and set(row["withdrawal"]) == set(CASES)
            and len(row["record"]) == len(row["base"]) == 64, "missing evidence")
    for m, r in row["results"].items():
        for phase in ("early", "mid", "after"):
            peer11f.check_scores(r[phase])
        require(len(r["widths"]) == 3 and sum(r["widths"]) == sum(r["picks"].values()) == 64
                and all(type(v) is int and v >= 0 for v in [*r["widths"], *r["picks"].values()])
                and set(r["picks"]) <= set(NAMES) and len(r["brier"]) == 2 and
                all(0 <= v <= 1 for v in [r["now"], r["late"], *r["brier"]])
                and (m not in FIXED or r["widths"][WIDTHS.index(FIXED[m])] == 64)
                and r["comparisons"] == (4608 if m == "full" else 1536), "wrong budget")
    for case, r in row["withdrawal"].items():
        require(r["exact"] is True and 0 <= r["changed"] <= 512 and 0 <= r["width"] <= 14
                and 0 <= r["choice"] <= 14+(case == "exercise"), "invalid intervention")


def decision(groups):
    require(set(groups) == set(SETTINGS), "missing setting")
    c = {}
    for s, rows in groups.items():
        require([r["seed"] for r in rows] == list(SEEDS) and
                [r["base"] for r in rows] == [r["base"] for r in groups["stable"]], "wrong starts")
        for r in rows:
            validate(r)
        c[s] = {m: peer11f.compare(rows, "adaptive", m) for m in MODES if m != "adaptive"}
    def wins(*modes):
        return all(v[m]["passed"] for v in c.values() for m in modes)
    return dict(comparisons=c, breadth=wins("narrow", "middle", "broad", "random"),
                horizon=wins("short"), exploration=wins("greedy"),
                autonomous_release=False, grade_one=False)


def aggregate(rows, source):
    groups = {s: [r[s] for r in rows] for s in SETTINGS}
    return dict(protocol=VERSION, parent=source, groups=groups, decision=decision(groups))


if __name__ == "__main__":
    main(SEEDS, parent, one, aggregate)
