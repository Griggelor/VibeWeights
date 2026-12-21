"""K1–5. Select the review period, exploration strength and private state."""
from collections import Counter
import json
from math import fsum

import trial_optional11j as prior
from lesson11k import (VERSION, OPEN, OPEN_MODES, SETTINGS, MODES, SIZES, BONUSES, CASES, FIXED, ROLES,
                       course, material, truth, predict, ledger11i, policy)
from trial_change11h import panel, grade, legacy
from trial_choice11i import main
from trial_joint11d import ROOT
from trial_rates07 import rng
from vibeweights import peer11f
from vibeweights.school10 import require, digest, encode

SEEDS = tuple(range(1401, 1417))
PHASES = {"early": 16, "mid": 24, "first": 25, "later": 28, "after": 32}


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/optional11j.json").read_text(encoding="utf-8"))
    require(data["protocol"] == prior.VERSION and data["parent"] == prior.parent() and
            data["decision"] == prior.decision(data["groups"]), "invalid PT11J report")
    return digest(data)


def repair(base, run, train, case):
    fresh = train(withdraw=case)
    revised = train(resume=run["checkpoint"], withdraw=case)
    require(fresh["saved"] == revised["saved"] and fresh["checkpoint"] == run["checkpoint"]
            and fresh["judges"] == revised["judges"],
            "inexact recovery")
    before, after = run["events"], fresh["events"]
    for field in ("events", "states"):
        require(all(p["b"] == q["b"] for p, q in zip(run[field], fresh[field], strict=True)),
                "other head changed")
    item = after[24]["a"]
    field = "labels" if case == "exercise" else case
    require(item[field].count(None) == (2 if case == "check" else 1), "withdrawal missing")
    if case == "check":
        require(not item["test"] and not item["feedback"] and
                all(before[24]["a"][k] == item[k] for k in ("pick", "h", "bonus", "winners", "loss"))
                and run["states"][25] == fresh["states"][25], "late evidence changed its own choice")
    try:
        ledger11i.restore(base, run["token"], len(after), fresh["saved"][0], run["saved"][1])
    except ValueError:
        pass
    else:
        raise ValueError("unapproved revision")
    def changes(key):
        return sum(a["a"][key] != b["a"][key] for a, b in zip(before, after, strict=True))
    return fresh["states"][-1]["a"], dict(exact=True, size=changes("h"),
                                          bonus=changes("bonus"), choice=changes("pick"))


def summarize(mode, events, version):
    items = [e[o] for e in events for o in ROLES]
    def counts(key, menu):
        tally = Counter(x[key] for x in items)
        return [tally[k] for k in menu]
    total = sum(4*min(e[o]["h"], n if mode == "blind" else n-e[o]["start"]+1)
                for n, e in enumerate(events, 1) for o in ROLES)
    r = dict(sizes=counts("h", range(1, len(events)+1) if version == OPEN else SIZES), bonuses=counts("bonus", BONUSES),
             picks=dict(Counter(x["pick"] for x in items)), checked=total,
             now=fsum(x["test"][x["pick"]] for x in items)/len(items))
    if version == OPEN:
        r["beyond"] = sum(min(e[o]["h"], n-e[o]["start"]+1) > 8
                          for n, e in enumerate(events, 1) for o in ROLES)
    if "delay" in items[0]:
        changed = 0
        for o in ROLES:
            past = {}
            for e in events:
                x = e[o]
                raw = policy.rank(x["loss"], past, x["bonus"])
                changed += raw != x["pick"]
                past[x["pick"]] = past.get(x["pick"], 0)+1
        r.update(delays=counts("delay", (1, 4, 8)), centers=[events[-1][o]["centers"] for o in ROLES],
                 trained=sum(x["trained"] for x in items), changed=changed)
    return r


def lesson(base, seed, setting, inventory, folder, version, modes, factory):
    rows, seen = material(seed, setting, inventory, version)
    def confirm(n, o, x):
        return truth(setting, n, o, x)
    def train(mode=modes[0], **kw):
        return course(base, seed, setting, mode, rows, confirm, version=version, factory=factory, **kw)
    runs = {m: train(m) for m in modes}
    primary = runs[modes[0]]
    corrected = {case: repair(base, primary, train, case) for case in CASES}
    for run in runs.values():
        ledger11i.restore(base, run["token"], len(rows), *run["saved"])
    xs = panel(rng(version, "exam", seed), seen, 512)
    targets = {n: {o: [confirm(n, o, x) for x in xs] for o in ROLES} for n in PHASES.values()}
    results, records, withdrawal = {}, {}, {}
    forecasts = {}
    def forecast(state):
        key = (*map(tuple, state[1]), state[2])
        if key not in forecasts:
            forecasts[key] = predict(base, state[1:], xs)
        return forecasts[key]
    for mode, run in runs.items():
        events, states = run["events"], run["states"]
        r = summarize(mode, events, version)
        for key, n in PHASES.items():
            r[key], r["brier"] = grade({o: forecast(states[n][o]) for o in ROLES}, targets[n])
        results[mode] = r
        records[mode] = dict(events=events, states=states)
    active = forecast(primary["states"][-1]["a"])
    for case, (head, record) in corrected.items():
        record["changed"] = sum((x >= .5) != (y >= .5)
                                for x, y in zip(active, forecast(head), strict=True))
        withdrawal[case] = record
    if folder is not None:
        payload = dict(seed=seed, setting=setting, base=base, runs=records)
        (folder/f"{seed}-{setting}.json").write_text(encode(payload), encoding="utf-8")
    return dict(seed=seed, base=digest(base), results=results, withdrawal=withdrawal,
                record=digest(records)), records


def one(base, seed, inventory, folder=None, *, version=VERSION, settings=SETTINGS,
        modes=MODES, factory=None):
    stamp = digest(base)
    before = legacy(base, seed, inventory)
    groups, runs = {}, {}
    for s in settings:
        groups[s], runs[s] = lesson(base, seed, s, inventory, folder, version, modes, factory)
    require(stamp == digest(base) and before == legacy(base, seed, set()), "old skills changed")
    for mode in modes:
        a, b = (runs[s][mode] for s in ("temporary", "lasting"))
        for k, end in (("states", 25), ("events", 24)):
            require(a[k][:end] == b[k][:end] and
                    all(x["b"] == y["b"] for x, y in zip(a[k], b[k], strict=True)), "future leaked")
        require(all(x != y for x, y in zip(a["events"][24]["a"]["labels"],
                                         b["events"][24]["a"]["labels"], strict=True)), "missing fork")
    return groups


def validate(row, modes):
    require(set(row["results"]) == set(modes) and set(row["withdrawal"]) == set(CASES)
            and len(row["record"]) == len(row["base"]) == 64, "missing evidence")
    for m, r in row["results"].items():
        for phase in PHASES:
            peer11f.check_scores(r[phase])
        expanding = modes == OPEN_MODES
        if expanding:
            require(type(r["beyond"]) is int and 0 <= r["beyond"] <= sum(r["sizes"][8:]) <= 48
                    and (m != "eight" or r["sizes"] == [2]*7+[50]+[0]*24)
                    and (m != "all" or r["sizes"] == [2]*32)
                    and (m != "capped" or not sum(r["sizes"][8:])), "bad open period")
        require(len(r["sizes"]) == (32 if expanding else 4) and len(r["bonuses"]) == 3 and
                sum(r["sizes"]) == sum(r["bonuses"]) == sum(r["picks"].values()) == 64 and
                all(type(v) is int and v >= 0 for v in [*r["sizes"], *r["bonuses"], *r["picks"].values()])
                and set(r["picks"]) <= {"learn", "grow", "keep", "restart", "recall"}
                and type(r["checked"]) is int and 256 <= r["checked"] <= (4224 if expanding else 2048) and not r["checked"] % 4
                and len(r["brier"]) == 2 and all(0 <= v <= 1 for v in [r["now"], *r["brier"]])
                and (expanding or m not in FIXED or r["sizes"][SIZES.index(FIXED[m])] == 64)
                and (m != "forced" or "keep" not in r["picks"])
                and (m != "forget" or "recall" not in r["picks"])
                and (m != "plain" or r["bonuses"][0] == 64)
                and (m != "bold" or r["bonuses"][-1] == 64), "bad comparisons")
    for case, r in row["withdrawal"].items():
        require(r["exact"] is True and 0 <= r["changed"] <= 512 and
                0 <= r["choice"] <= 8-(case == "check") and 0 <= r["size"] <= 7+(case == "exercise")
                and 0 <= r["bonus"] <= 7+(case == "exercise"), "invalid intervention")


def compare(groups, seeds, settings, modes):
    require(set(groups) == set(settings), "missing setting")
    c = {}
    for s, rows in groups.items():
        require([r["seed"] for r in rows] == list(seeds) and
                [r["base"] for r in rows] == [r["base"] for r in groups["stable"]], "wrong starts")
        for r in rows:
            validate(r, modes)
        c[s] = {m: peer11f.compare(rows, modes[0], m) for m in modes[1:]}
    return c


def decision(groups):
    c = compare(groups, SEEDS, SETTINGS, MODES)
    first = {}
    for s in ("temporary", "lasting"):
        rows = [dict(results={m: dict(after=r["first"]) for m, r in row["results"].items()})
                for row in groups[s]]
        first[s] = {m: peer11f.compare(rows, "adaptive", m) for m in ("blind", "forget")}
    return dict(comparisons=c, first=first,
                period=all(v[m]["passed"] for v in c.values() for m in FIXED),
                recognition=all(first[s]["blind"]["passed"] and c[s]["blind"]["delta"] >= 0 for s in first),
                exploration=all(v[m]["passed"] for v in c.values() for m in ("plain", "bold")),
                veto=all(c[s]["forced"]["passed"] for s in ("stable", "noise")),
                recall=all(v["temporary"]["forget"]["passed"] for v in (first, c)),
                autonomous_release=False, grade_one=False)


def aggregate(rows, source, version=VERSION, settings=SETTINGS, assess=decision):
    groups = {s: [r[s] for r in rows] for s in settings}
    return dict(protocol=version, parent=source, groups=groups, decision=assess(groups))


if __name__ == "__main__":
    main(SEEDS, parent, one, aggregate)
