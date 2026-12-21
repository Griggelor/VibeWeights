"""Audit PT11J work, paired utility, re-entry and final gains after training.

The other contenders are evaluated on the same examples. The delayed check
uses the model as it was at selection, even if a rule changed in between.
Neither the diagnostic nor the final exam feeds the controller.
"""
import argparse
from math import fsum
from pathlib import Path

from replay11i import read
from replay11j import (MODES, NAMES, ROLES, SEEDS, SETTINGS, VERSION, check, digest,
                       encode, forecast, material, target)


def resources(frames):
    """Sum actual round counters, excluding the initial copy and evaluation."""
    rows = [frame[o] for frame in frames for o in ROLES]
    for i, frame in enumerate(rows):
        check(set(frame["immediate"]) == set(frame["work"]) == set(NAMES)
              and set(frame["delayed"]) == (set(NAMES) if i >= 4*len(ROLES) else set()),
              "coverage", i)
        for vector in frame["work"].values():
            check(len(vector) == 4 and all(type(v) is int and v >= 0 for v in vector),
                  "invalid work", i)
        for panel in (frame["immediate"], frame["delayed"]):
            check(all(type(v) in (float, int) and 0 <= v <= 1 for v in panel.values()),
                  "invalid Brier loss", i)

    def gain(name, ref, key):
        differences = [r[key][ref]-r[key][name] for r in rows if r[key]]
        return fsum(differences)/len(differences)

    work, utilities = {}, {}
    for k in NAMES:
        vectors = [r["work"][k] for r in rows]
        work[k] = list(map(sum, zip(*vectors, strict=True)))
        utilities[k] = [gain(k, "once", "immediate"), gain(k, "once", "delayed"),
                        gain(k, "twice", "immediate")]
    return work, utilities


def reentries(events, frames):
    """A previous loss followed by at least one full round off the shortlist."""
    returned = chosen = better_now = better_later = matured = 0
    for o in ROLES:
        last = {}
        for i, group in enumerate(events):
            event = group[o]
            order, loss = event["order"], event["loss"]
            check(len(order) >= 2 and len(order) == len(loss) and
                  set(order) == set(loss) <= set(NAMES), "invalid order", o, i)
            winner, second = sorted(order, key=lambda k: round(loss[k], 12))[:2]
            check(event["pick"] == winner, "invalid winner", o, i)
            for k in order:
                if k in last:
                    t, won = last[k]
                    if not won and t+1 < i:
                        returned += 1
                        if k == winner:
                            chosen += 1
                            now = frames[i][o]["immediate"]
                            better_now += round(now[second]-now[k], 12) > 0
                            if i+4 < len(frames):
                                later = frames[i+4][o]["delayed"]
                                matured += 1
                                better_later += round(later[second]-later[k], 12) > 0
                last[k] = (i, k == winner)
    return [returned, chosen, better_now, better_later, matured]


def examine(base, final, panel, setting, events, results):
    """Reuse the independently evaluated per-head hit sets across all modes."""
    hits = {}
    for o in ROLES:
        truth = [target(setting, 32, o, x) for x in panel]
        for k in NAMES:
            name, pair, units = final[o][k]
            check(name == k, "wrong final head", o, k)
            hits[o, k] = {i for i, x in enumerate(panel)
                          if (forecast(base["shared"], (pair, units), x) >= .5) == truth[i]}

    def scores(a, b):
        return [len(a), len(b), len(a & b)]

    standalone = {k: scores(hits["a", k], hits["b", k]) for k in NAMES}
    joint = {}
    for m in MODES:
        a, b = (hits[o, events[m][-1][o]["pick"]] for o in ("a", "b"))
        check(scores(a, b) == results[m]["after"], setting, m, "final decisions")
        joint[m] = a & b
    main = joint.pop("adaptive")
    flips = {m: [len(main - other), len(other - main)] for m, other in joint.items()}
    return standalone, flips


def diagnose(source, setting, row):
    journal = read(source)
    seed = row["seed"]
    check((journal["seed"], journal["setting"]) == (seed, setting), source, "context")
    base, frames, events, states = (journal[k] for k in ("base", "frames", "events", "states"))
    check(digest(base) == row["base"] and digest([frames, events, states]) == row["record"],
          source, "binding")
    check(set(events) == set(row["results"]) == set(MODES) and len(frames) == 32
          and len(states) == 33 and all(len(seq) == 32 for seq in events.values()),
          source, "missing rounds")
    work, utilities = resources(frames)
    returns = {m: reentries(events[m], frames) for m in ("adaptive", "greedy", "short")}
    _, panel = material(seed, setting)
    standalone, flips = examine(base, states[-1], panel, setting, events, row["results"])
    return dict(seed=seed, work=work, utilities=utilities, returns=returns,
                standalone=standalone, flips=flips)


def audit(folder, report):
    data = read(report)
    check(data["protocol"] == VERSION and set(data["groups"]) == set(SETTINGS), "protocol")
    groups, bases = {}, {}
    for setting, rows in data["groups"].items():
        check([r["seed"] for r in rows] == list(SEEDS), setting, "starts")
        groups[setting] = []
        for row in rows:
            seed = row["seed"]
            check(bases.setdefault(seed, row["base"]) == row["base"], seed, "changed base")
            source = folder/f"{seed}-{setting}.json"
            groups[setting].append(diagnose(source, setting, row))
    return dict(protocol=VERSION, groups=groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
