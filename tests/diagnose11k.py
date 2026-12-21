"""Audit paired PT11K histories, recall, withheld practice and joint exam flips.

Every event is already frozen. A successful veto is judged on the independent
pair for that choice, never on a later exam or on the selection panel itself.
"""
import argparse
from collections import Counter
from math import fsum, sqrt
from pathlib import Path

from replay11i import read
from replay11k import LEARNED, ROLES, TRIALS, check, digest, encode, marks, material


def paired(runs, other, seed):
    """The first distinguishing label belongs to A in round 25."""
    for mode, run in runs.items():
        alternate = other[mode]
        for key, length in (("states", 25), ("events", 24)):
            left, right = run[key], alternate[key]
            check(encode(left[:length]) == encode(right[:length]), seed, mode, key, "changed prefix")
            check(encode([x["b"] for x in left]) == encode([x["b"] for x in right]),
                  seed, mode, key, "changed B")
        for a, b in zip(run["events"][24:], alternate["events"][24:], strict=True):
            for field in ("labels", "probe", "check"):
                check(all(x+y == 1 for x, y in zip(a["a"][field], b["a"][field], strict=True)),
                      seed, mode, field, "missing reversal")


def recognition(events, setting):
    """The phase bit reports disagreement with an old head, not proof of permanence."""
    flags = {o: [e[o]["phase"] for e in events] for o in ROLES}
    check(all(type(x) is int and x in (0, 1) for row in flags.values() for x in row), "invalid phase")
    a = flags["a"]
    first = next((i+1 for i in range(24, 32) if a[i] == int(setting == "lasting")), None)
    return [sum(a[8:16]), sum(a[16:24]), sum(a[24:]), sum(flags["b"][8:]), first]


def decisions(run):
    recalls = changed = old = useful = 0
    kept = better = learned = worse = harmed = 0
    states = run["states"]
    for n, frame in enumerate(run["events"], 1):
        for o in ROLES:
            e = frame[o]
            pick, test = e["pick"], e["test"]
            check(pick in test and {"keep", "learn"} <= test.keys() and
                  all(type(x) in (float, int) and 0 <= x <= 1 for x in test.values()),
                  n, o, "invalid independent score")
            loss = round(test[pick]-test["keep"], 12)
            harmed += loss > 0
            if pick == "recall":
                source = e["source"]
                check(type(source) is int and 0 <= source < n-1 and
                      states[n][o] == states[source][o], n, o, "wrong archive state")
                recalls += 1
                changed += states[n][o] != states[n-1][o]
                if o == "a" and n >= 25 and source <= 16:
                    old += 1
                    useful += loss < 0
            elif pick == "keep":
                check(states[n][o] == states[n-1][o], n, o, "changed despite veto")
                kept += 1
                better += round(test["learn"]-test["keep"], 12) > 0
            elif pick == "learn":
                learned += 1
                worse += loss > 0
    return [recalls, changed, old, useful], [kept, better, learned, worse, harmed]


def correction(events):
    """Uncorrected ranking on each learned state, with the same prior choices."""
    gains = []
    routes = ("keep", "learn", "grow", "restart", "recall")
    for o in ROLES:
        counts = Counter()
        for n, frame in enumerate(events, 1):
            e = frame[o]
            names = routes if n > 1 else routes[:-1]
            check(set(names) == e["loss"].keys() == e["scores"].keys() == e["test"].keys(),
                  n, o, "candidate coverage")

            def choose(scores):
                return min(names, key=lambda k: round(scores[k]-e["bonus"]/sqrt(1+counts[k]), 12))

            raw, actual = choose(e["loss"]), e["pick"]
            check(actual == choose(e["scores"]), n, o, "corrected ranking")
            if raw != actual:
                gains.append(e["test"][raw]-e["test"][actual])
            counts[actual] += 1
    return [len(gains), sum(round(g, 12) > 0 for g in gains), sum(round(g, 12) < 0 for g in gains),
            fsum(gains)/len(gains) if gains else 0.]


def examine(base, runs, setting, panel, results, primary):
    joint = {}
    check(len(panel) == 512, "invalid exam")
    for mode, run in runs.items():
        final = run["states"][-1]
        hits = {}
        for o in ROLES:
            check(final[o][0] == o, setting, mode, "wrong final role")
            _, hits[o], _ = marks(base["shared"], final[o][1:], setting, 32, o, panel)
        joint[mode] = hits["a"] & hits["b"]
        scores = [len(hits["a"]), len(hits["b"]), len(joint[mode])]
        check(scores == results[mode]["after"], setting, mode, "exam")
    current = joint.pop(primary)
    return {m: [len(current-hits), len(hits-current)] for m, hits in joint.items()}


def diagnose(source, version, setting, row, modes, primary):
    journal = read(source)
    seed = row["seed"]
    check((journal["seed"], journal["setting"]) == (seed, setting), source, "context")
    base, runs = journal["base"], journal["runs"]
    check(digest(base) == row["base"] and digest(runs) == row["record"], source, "binding")
    check(set(runs) == set(row["results"]) == set(modes), source, "missing strategy")
    for mode, run in runs.items():
        check(len(run["events"]) == 32 and len(run["states"]) == 33 and
              all(set(frame) == set(ROLES) for frame in run["events"]+run["states"]),
              source, mode, "missing rounds")
    _, panel = material(version, seed, setting)
    flips = examine(base, runs, setting, panel, row["results"], primary)
    restores, veto = decisions(runs[primary])
    flags = recognition(runs[primary]["events"], setting)
    result = dict(seed=seed, flips=flips, restores=restores, veto=veto, recognition=flags)
    if version == LEARNED:
        result["correction"] = correction(runs[primary]["events"])
        check(result["correction"][0] == row["results"][primary]["changed"],
              source, "correction count")
    return result, runs


def audit(folder, report):
    data = read(report)
    version = data["protocol"]
    check(version in TRIALS, "protocol")
    seeds, settings, modes = TRIALS[version]
    check(set(data["groups"]) == set(settings), "settings")
    groups = {s: [] for s in settings}
    for rows in data["groups"].values():
        check([r["seed"] for r in rows] == list(seeds), "starts")
    for i, seed in enumerate(seeds):
        stamp = data["groups"]["stable"][i]["base"]
        linked = {}
        for setting in settings:
            row = data["groups"][setting][i]
            check(row["base"] == stamp, seed, "changed base")
            source = folder/f"{seed}-{setting}.json"
            summary, runs = diagnose(source, version, setting, row, modes, modes[0])
            groups[setting].append(summary)
            if setting in ("temporary", "lasting"):
                linked[setting] = runs
        paired(linked["temporary"], linked["lasting"], seed)
    return dict(protocol=version, groups=groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
