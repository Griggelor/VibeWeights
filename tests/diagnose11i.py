"""Post-hoc PT11I comparisons on recorded runs, never used for selection.

Final paired flips compare full trajectories. Review and corrected instead
compare candidates on the same two later observations at a single decision.
Positive gain means lower Brier loss for the choice actually made.
"""
import argparse
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path

from replay11i import (ROLES, TRIALS, check, compare, digest, encode, forecast, material,
                       read, target)


def summarize(gains):
    rounded = [round(x, 12) for x in gains]
    return [len(gains), sum(x > 0 for x in rounded), sum(x < 0 for x in rounded),
            fsum(gains)/len(gains) if gains else 0.]


def choices(events, results):
    routes, changed, counts = defaultdict(list), [], Counter()
    check(len(events) == 32, "rounds")
    for group in events:
        check(set(group) == set(ROLES), "paired events")
        for role in ROLES:
            e = group[role]
            order, loss, held, pick = e["order"], e["loss"], e["check"], e["pick"]
            check(len(order) == len(loss) and set(order) == set(loss) == set(held)
                  and "wait" in order and pick in order, "candidate coverage")
            check(all(type(x) in (float, int) and 0 <= x <= 1
                      for scores in (loss, held) for x in scores.values()), "invalid loss")
            counts[pick] += 1
            if pick != "wait":
                route = "combo" if pick.startswith("combo:") else pick
                routes[route].append(held["wait"] - held[pick])
            raw = min(order, key=lambda k: round(loss[k], 12))
            if raw != pick:
                changed.append(held[raw] - held[pick])
    compare(dict(counts), results["counts"], "selected paths")
    compare(len(changed), results["changed"], "corrected choices")
    check(sum(map(len, routes.values())) + counts["wait"] == 64, "review coverage")
    return {key: summarize(values) for key, values in routes.items()}, summarize(changed)


def diagnose(source, version, setting, row, modes):
    seed = row["seed"]
    journal = read(source)
    compare([seed, setting], [journal["seed"], journal["setting"]], source, "context")
    base, runs, results = journal["base"], journal["runs"], row["results"]
    check(digest(base) == row["base"] and digest(runs) == row["record"], source, "binding")
    check(set(runs) == set(results) == set(modes), source, "modes")
    _, panel = material(version, seed, setting)
    check(len(panel) == 512, source, "exam")
    joint = {}
    for mode, run in runs.items():
        right = {}
        for role in ROLES:
            state = run["heads"][role][1:]
            right[role] = {i for i, x in enumerate(panel)
                           if (forecast(base["shared"], state, x) >= .5)
                           == target(setting, 32, role, x)}
        joint[mode] = right["a"] & right["b"]
        scores = [len(right["a"]), len(right["b"]), len(joint[mode])]
        compare(scores, run["results"], source, mode, "journal")
        compare(scores, results[mode]["after"], source, mode, "report")
    learned = joint["learned"]
    flips = {m: [len(learned - hits), len(hits - learned)]
             for m, hits in joint.items() if m != "learned"}
    review, corrected = choices(runs["learned"]["events"], results["learned"])
    return dict(seed=seed, flips=flips, review=review, corrected=corrected)


def audit(folder, report):
    data = read(report)
    version = data["protocol"]
    check(version in TRIALS, "protocol")
    seeds, settings, modes = TRIALS[version]
    comparisons = data["decision"]["comparisons"]
    check(set(data["groups"]) == set(settings) == set(comparisons), "settings")
    groups, bases = {}, {}
    for setting, rows in data["groups"].items():
        compare(list(seeds), [r["seed"] for r in rows], setting, "starts")
        groups[setting] = []
        for row in rows:
            seed = row["seed"]
            check(bases.setdefault(seed, row["base"]) == row["base"], seed, "changed base")
            source = folder/f"{seed}-{setting}.json"
            groups[setting].append(diagnose(source, version, setting, row, modes))
        check(set(comparisons[setting]) == set(modes) - {"learned"}, setting, "contrasts")
        for mode, contrast in comparisons[setting].items():
            gaps = [won-lost for won, lost in (r["flips"][mode] for r in groups[setting])]
            compare([sum(gaps), sum(x > 0 for x in gaps), gaps.count(0)],
                    [contrast["delta"], contrast["wins"], contrast["ties"]], setting, mode)
    return dict(protocol=version, groups=groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
