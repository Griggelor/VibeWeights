"""Rebuild PT11G6 candidates and controls from the original frozen bases.

The matched control is derived from the independently reconstructed review
decisions. Saved schedules and diagnostic results cannot influence selection.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11g import (ROLES, SETTINGS, WORLDS, brier, check, choose, close, demand,
                       digest, encode, grade, label, learn, offer, starting_pair, stream)
from replay_memory11g import material

VERSION = "pt11g6-v1"
SEEDS = range(1041, 1057)
PREFIXES = ("make", "cycle")
# Review must be computed before matched. All other comparisons are independent.
POLICIES = ("review", "matched", "once", "twice", "recent", "shuffled")
MODES = {f"{s}_{p}" for s in PREFIXES for p in POLICIES}


def best(losses):
    return min((1, 0, 2), key=lambda k: round(losses[k], 12))


def charge(world, owner, points, slot, cost):
    labels, batch = [], []
    for i, x in enumerate(points):
        if math.fsum(x[:3]) > .3:
            cost["invalid"] += 1
            labels.append(None)
        elif i == slot:
            cost["outage"] += 1
            labels.append(None)
        else:
            cost["confirmed"] += 1
            labels.append(label(world, owner, x))
            batch.append((x, labels[-1]))
    return labels, batch


def select(core, head, batch, history, choice, fixed):
    if choice in ("once", "twice", "matched"):
        # A fixed number of passes requires only the selected final state.
        k = {"once": 1, "twice": 2, "matched": fixed}[choice]
        return k, learn(core, head, batch*k), None
    one = learn(core, head, batch)
    options = (head, one, learn(core, one, batch))
    if choice == "recent":
        samples = history[-2:]
    elif choice == "shuffled":
        samples = [(x, history[i ^ 1][1]) for i, (x, _) in enumerate(history)]
    else:
        samples = history
    k = best([brier(core, candidate, samples) for candidate in options])
    return k, options[k], options


def diagnostic(core, options, k, samples, log):
    losses = [brier(core, candidate, samples) for candidate in options]
    log[0] += k == best(losses)
    log[1] += round(losses[k], 12) > round(losses[1], 12)
    log[2] += losses[1] - losses[k]
    log[3] += losses[k] - min(losses)


def replay(seed, world, prefix, choice, base, run, lesson, row, totals, schedule=None):
    order, rounds, exam, reserved = lesson
    mode = f"{prefix}_{choice}"
    core = base["shared"]
    heads = starting_pair(base, seed)
    past = {o: [] for o in ROLES}
    steps = {o: [] for o in ROLES}
    audit = {o: [0]*4 for o in ROLES}
    work, histogram = Counter(), Counter()
    scores = row["results"][mode]
    check((schedule is not None) == (choice == "matched"), "wrong control")
    check(set(run["heads"]) == set(ROLES) and len(run["events"]) == 24, "course size")
    for t, (pool, fresh, blocked, panel) in enumerate(rounds):
        axes = {o: demand(pool[o]) for o in ROLES}
        sent = {o: offer(pool[o], axes[p]) for o, p in zip(ROLES, ROLES[::-1])}
        event = run["events"][t]
        check(set(event) == set(ROLES), t+1, "roles")
        future = {}
        for o, p in zip(ROLES[::-1], ROLES):
            source = order[o][t % 4] if prefix == "cycle" else "make"
            incoming = [pool[p][i] for i in sent[p]]
            points = choose(core, heads[o], source, pool[o], incoming, axes[o])
            check(len(set(points)) == 6 and reserved.isdisjoint(points), t+1, o, "reuse")
            labels, updates = charge(world, o, points, blocked[o], work)
            paid = [(x, label(world, o, x)) for x in fresh[o]]
            past[o].extend(paid)
            fixed = None if schedule is None else schedule[o][t]
            k, future[o], options = select(core, heads[o], updates, past[o], choice, fixed)
            steps[o].append(k)
            histogram[k] += 1
            work["applied"] += len(updates)*k
            work["probes"] += 2
            if choice == "review":
                tests = [(x, label(world, o, x)) for x in panel[o]]
                diagnostic(core, options, k, tests, audit[o])
                work["audit_questions"] += len(tests)
            expected = dict(axis=axes[o], offer=sent[o], source=source, points=points,
                            labels=labels, probe=[y for _, y in paid], passes=k)
            for key, value in expected.items():
                check(encode(value) == encode(event[o][key]), t+1, o, key)
        heads = future
        if t+1 in (8, 12, 24):
            phase = {8: "early", 12: "mid", 24: "after"}[t+1]
            result = grade(world, core, heads, exam, totals, run["heads"] if t == 23 else None)
            check(encode(result) == encode(scores[phase]), phase, "scores")
    check(encode(result) == encode(run["results"]), "journal score")
    cost = [work[k] for k in ("confirmed", "outage", "invalid")]
    check(sum(cost) == 288 and encode(cost) == encode(scores["cost"]), "teacher costs")
    check(encode(work["applied"]) == encode(scores["applied"]), "training cost")
    check(encode([histogram[i] for i in range(3)]) == encode(scores["histogram"]), "passes")
    if choice == "review":
        saved = row["audit"][prefix]
        check(set(saved) == set(ROLES), "diagnostic roles")
        for o in ROLES:
            check(encode(audit[o][:2]) == encode(saved[o][:2]), o, "diagnostic counts")
            for x, y in zip(audit[o][2:], saved[o][2:], strict=True):
                close(x, y, o, "diagnostic difference")
    totals.update(work)
    totals["trajectories"] += 1
    totals["decisions"] += len(exam)*2
    totals["both"] += result[2]
    return steps


def audit(folder, report):
    data = json.loads(report.read_text(encoding="utf-8"))
    groups = data["groups"]
    check(data["protocol"] == VERSION and set(groups) == set(SETTINGS), "protocol")
    check(encode(data["costs"]) == encode(dict(attempts=144, probes=48, audit_per_head=1536)),
          "budget")
    counts = Counter()
    for setting, worlds in groups.items():
        check(set(worlds) == set(WORLDS), setting, "worlds")
        for world, rows in worlds.items():
            check([r["seed"] for r in rows] == list(SEEDS), setting, world, "starts")
    for index, seed in enumerate(SEEDS):
        stamp = None
        for setting in SETTINGS:
            lesson = material(seed, setting, VERSION)
            for world in WORLDS:
                source = folder/f"{seed}-{setting}-{world}.json"
                journal = json.loads(source.read_text(encoding="utf-8"))
                check((journal["seed"], journal["setting"], journal["world"]) ==
                      (seed, setting, world), source, "context")
                base, runs = journal["base"], journal["runs"]
                row = groups[setting][world][index]
                check(stamp is None or stamp == encode(base), source, "changed base")
                stamp = encode(base)
                check(digest(runs) == row["record"] and
                      set(runs) == set(row["results"]) == MODES, source, "journal")
                check(set(row["audit"]) == set(PREFIXES), source, "diagnostics")
                for prefix in PREFIXES:
                    schedule = None
                    for choice in POLICIES:
                        mode = f"{prefix}_{choice}"
                        try:
                            steps = replay(seed, world, prefix, choice, base, runs[mode], lesson,
                                           row, counts, schedule if choice == "matched" else None)
                        except (KeyError, ValueError) as exc:
                            raise ValueError(f"{source}/{mode}: {exc}") from exc
                        if choice == "review":
                            schedule = steps
                            for o in ROLES:
                                stream(f"{VERSION}:match:{seed}:{o}").shuffle(schedule[o])
                check(stamp == encode(base), source, "changed core")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
