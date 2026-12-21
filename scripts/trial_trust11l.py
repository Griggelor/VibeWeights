"""L1–4. Compare trust on the same starts and rebuild every withdrawal."""
from collections import Counter
import json
from math import fsum

import trial_open11k as previous
from lesson11l import (VERSION, ACTIVE, INVENT, SCALE, MODES, cases, course, material, truth,
                       predict, ledger11i, ROLES)
from trial_review11k import PHASES, panel, grade, legacy, main, ROOT, rng, peer11f
from vibeweights.school10 import require, digest, encode

SETTINGS = previous.SETTINGS
SEEDS = {VERSION: tuple(range(1501, 1517)), ACTIVE: tuple(range(1521, 1537)),
         INVENT: tuple(range(1541, 1557)), SCALE: tuple(range(1561, 1577))}


def parent():
    data = json.loads((ROOT/"docs/evidence/pt11/open11k.json").read_text(encoding="utf-8"))
    require(data["protocol"] == previous.VERSION and data["parent"] == previous.parent() and
            data["decision"] == previous.decision(data["groups"]), "invalid PT11K7 report")
    return digest(data)


def repair(base, run, train, case):
    fresh = train(withdraw=case)
    revised = train(resume=run["checkpoint"], withdraw=case)
    require(fresh["saved"] == revised["saved"] and fresh["checkpoint"] == run["checkpoint"]
            and fresh["private"] == revised["private"], "inexact recovery")
    before, after = run["events"], fresh["events"]
    for field in ("events", "states"):
        require(all(p["b"] == q["b"] for p, q in zip(run[field], fresh[field], strict=True)),
                "other head changed")
    require(run["private"]["b"] == fresh["private"]["b"], "other history changed")
    item = after[24]["a"]
    field = "labels" if case == "exercise" else case
    require(item[field].count(None) == (2 if case == "check" else 1), "withdrawal missing")
    if case == "check":
        require(not item["test"] and all(not e["a"]["outcome"] for e in after[24:27])
                and all(before[24]["a"][k] == item[k] for k in ("pick", "advisor", "advice", "loss"))
                and run["states"][25] == fresh["states"][25], "late evidence changed its own choice")
    if case == "extra":
        require(item["query"] == before[24]["a"]["query"], "retroactive question choice")
    try:
        ledger11i.restore(base, run["token"], len(after), fresh["saved"][0], run["saved"][1])
    except ValueError:
        pass
    else:
        raise ValueError("unapproved revision")

    def changes(key):
        return sum(a["a"][key] != b["a"][key] for a, b in zip(before, after, strict=True))
    return fresh["states"][-1]["a"], dict(exact=True, advice=changes("advisor"), choice=changes("pick"))


def summarize(events):
    items = [e[o] for e in events for o in ROLES]
    result = dict(picks=dict(Counter(x["pick"] for x in items)),
                  advisors=dict(Counter("new" if x["advisor"].startswith("v") else x["advisor"]
                                        for x in items)),
                  asked=sum(len(x["query"]) for x in items),
                  matured=sum(bool(x["outcome"]) for x in items),
                  now=fsum(x["test"][x["pick"]] for x in items)/len(items),
                  versions=[sum(bool(e[o]["version"]) for e in events) for o in ROLES])
    if "scale" in items[0]:
        result["outside"] = [sum(x["scale"] < 0 for x in items), sum(x["scale"] > 1 for x in items)]
    return result


def lesson(base, seed, setting, inventory, folder, version):
    rows, seen = material(seed, setting, inventory, version)
    modes = MODES[version]

    def confirm(n, o, x):
        return truth(setting, n, o, x)

    def train(mode=modes[0], **kw):
        return course(base, seed, setting, version, mode, rows, confirm, **kw)
    runs = {m: train(m) for m in modes}
    primary = runs[modes[0]]
    corrected = {case: repair(base, primary, train, case) for case in cases(version)}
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
        r = summarize(events)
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


def one(base, seed, inventory, folder=None, *, version=VERSION):
    stamp = digest(base)
    before = legacy(base, seed, inventory)
    groups, runs = {}, {}
    for s in SETTINGS:
        groups[s], runs[s] = lesson(base, seed, s, inventory, folder, version)
    require(stamp == digest(base) and before == legacy(base, seed, set()), "old skills changed")
    for mode in MODES[version]:
        a, b = (runs[s][mode] for s in ("temporary", "lasting"))
        for k, end in (("states", 25), ("events", 24)):
            require(a[k][:end] == b[k][:end] and
                    all(x["b"] == y["b"] for x, y in zip(a[k], b[k], strict=True)), "future leaked")
        require(all(x != y for x, y in zip(a["events"][24]["a"]["labels"],
                                         b["events"][24]["a"]["labels"], strict=True)), "missing fork")
    return groups


def validate(row, version):
    require(set(row["results"]) == set(MODES[version]) and set(row["withdrawal"]) == set(cases(version))
            and len(row["record"]) == len(row["base"]) == 64, "missing evidence")
    for m, r in row["results"].items():
        if version == SCALE:
            require(len(r["outside"]) == 2 and sum(r["outside"]) <= 64
                    and all(type(v) is int and v >= 0 for v in r["outside"])
                    and (m == "scale" or r["outside"] == [0, 0]), "invalid influence")
        for phase in PHASES:
            peer11f.check_scores(r[phase])
        require(sum(r["advisors"].values()) == sum(r["picks"].values()) == 64
                and all(type(v) is int and v > 0 for v in [*r["advisors"].values(), *r["picks"].values()])
                and set(r["picks"]) <= {"learn", "grow", "keep", "restart", "recall"}
                and set(r["advisors"]) <= {"raw", "memory", "judge", "new"}
                and r["asked"] == (128 if version == ACTIVE and m != "none" else 0)
                and r["matured"] == (64 if m == "instant" else 60)
                and r["versions"] == ([30, 30] if version == INVENT else [0, 0])
                and len(r["brier"]) == 2 and all(0 <= v <= 1 for v in [r["now"], *r["brier"]])
                and (m != "forget" or "recall" not in r["picks"] and "memory" not in r["advisors"])
                and (m not in ("off", "direct") or "judge" not in r["advisors"])
                and (m != "only" or r["advisors"] == {"judge": 64})
                and (version == INVENT and m != "fixed" or "new" not in r["advisors"]),
                "bad comparison")
    for case, r in row["withdrawal"].items():
        require(r["exact"] is True and all(type(r[k]) is int and 0 <= r[k] <= 8-(case == "check")
                                            for k in ("choice", "advice"))
                and type(r["changed"]) is int and 0 <= r["changed"] <= 512, "invalid intervention")


def decision(groups, version=VERSION):
    require(set(groups) == set(SETTINGS), "missing setting")
    modes = MODES[version]
    c = {}
    for s, rows in groups.items():
        require([r["seed"] for r in rows] == list(SEEDS[version]) and
                [r["base"] for r in rows] == [r["base"] for r in groups["stable"]], "wrong starts")
        for r in rows:
            validate(r, version)
        c[s] = {m: peer11f.compare(rows, modes[0], m) for m in modes[1:]}

    def wins(*controls, settings=SETTINGS):
        return all(c[s][m]["passed"] for s in settings for m in controls)
    result = dict(comparisons=c, autonomous_release=False, grade_one=False)
    if version == VERSION:
        result.update(memory=wins("flat", "forget", settings=("temporary", "lasting")),
                      judge=wins("off", "only"), rejected=wins("accepted", "instant"),
                      reopen=wins("lock"), direct=wins("direct"))
    elif version == ACTIVE:
        result.update(questions=wins("random", "quiet"), extra=wins("none"))
    elif version == SCALE:
        result.update(influence=wins("bounded", "trust", "direct"))
    else:
        result.update(invention=wins("latest", "fixed", "alone"))
    return result


def aggregate(rows, source, version=VERSION):
    groups = {s: [r[s] for r in rows] for s in SETTINGS}
    return dict(protocol=version, parent=source, groups=groups, decision=decision(groups, version))


def run(version):
    from functools import partial
    main(SEEDS[version], parent, partial(one, version=version), partial(aggregate, version=version))


if __name__ == "__main__":
    run(VERSION)
