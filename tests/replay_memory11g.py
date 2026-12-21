"""Recompute PT11G5 without consulting the learner or its choice history.

The two heads get separate probe banks. The fresh evaluation panels, report
and saved journals are never used to decide a source or update a head.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11g import (ROLES, SETTINGS, SOURCES, WORLDS, brier, check, choose,
                       close, demand, diagnose, digest, draw, encode, grade, label,
                       learn, offer, policy, predict, starting_pair, stream)

VERSION = "pt11g5-v1"
SEEDS = range(1021, 1037)
MEMORY = ("memory", "opposite", "shuffled", "local")
MODES = ("cycle", "make", "progress") + MEMORY


def material(seed, setting, version=VERSION):
    def generate(key):
        return stream(f"{version}:{key}:{seed}")

    axes = {"shared": (2, 2), "split": (2, 1), "switch": (2, 1)}[setting]
    menus, tests, outages = map(generate, ("menu", "probe", "outage"))
    audit, exam = map(generate, ("audit", "exam"))
    order, seen, reserved = {}, set(), set()
    for owner in ROLES:
        order[owner] = list(SOURCES)
        stream(f"{version}:order:{seed}:{owner}").shuffle(order[owner])
    lessons = []
    for n in range(1, 25):
        if setting == "switch" and n == 13:
            axes = axes[::-1]
        pool = {o: [draw(menus, j) for _ in range(32)] for o, j in zip(ROLES, axes)}
        fresh = {o: [draw(tests), draw(tests)] for o in ROLES}
        blocked = {o: outages.randrange(6) for o in ROLES}
        panel = {o: [draw(audit) for _ in range(64)] for o in ROLES}
        for o in ROLES:
            seen.update(pool[o])
            reserved.update(fresh[o] + panel[o])
        lessons.append((pool, fresh, blocked, panel))
    held = [draw(exam) for _ in range(512)]
    reserved.update(held)
    check(len(seen) == 24*64 and len(reserved) == 48*66+512 and seen.isdisjoint(reserved),
          seed, setting, "overlap")
    return order, lessons, held, reserved


def select(mode, order, log):
    if mode == "local":
        order = [s for s in order if s in ("own", "make")]
        turn = len(log)+1
        if turn <= 2:
            return order[turn-1]
        if turn % 5 == 0:
            return order[(turn//5-1) % 2]
        return max(order, key=lambda source: round(predict(source, log), 12))
    return policy("reverse" if mode == "opposite" else mode, order, log)


def reward(core, before, after, paid, bank, mode):
    if mode in MEMORY:
        answers = [y for _, y in paid]
        if mode == "shuffled":
            answers.reverse()
        bank.extend((x, y) for (x, _), y in zip(paid, answers, strict=True))
        factor = len(bank)/(len(bank)+16)
        return factor*(brier(core, before, bank) - brier(core, after, bank))
    return brier(core, before, paid) - brier(core, after, paid)


def replay(seed, world, mode, base, run, lesson, row, totals):
    orders, rounds, exam, reserved = lesson
    core = base["shared"]
    heads = starting_pair(base, seed)
    past = {o: [] for o in ROLES}
    bank = {o: [] for o in ROLES}
    audit = {o: [0]*7 for o in ROLES}
    controls = {o: [0., 0.] for o in ROLES}
    usage, cost = Counter(), Counter()
    scores = row["results"][mode]
    check(set(run["heads"]) == set(ROLES) and len(run["events"]) == 24, "course size")
    for n, (pool, fresh, blocked, panel) in enumerate(rounds, start=1):
        wanted = {o: demand(pool[o]) for o in ROLES}
        offered = {o: offer(pool[o], wanted[p]) for o, p in zip(ROLES, ROLES[::-1])}
        future = {}
        event = run["events"][n-1]
        check(set(event) == set(ROLES), n, "roles")
        for o, p in zip(ROLES[::-1], ROLES):
            source = select(mode, orders[o], past[o])
            forecast = predict(source, past[o])
            incoming = [pool[p][i] for i in offered[p]]
            points = choose(core, heads[o], source, pool[o], incoming, wanted[o])
            check(len(set(points)) == 6 and reserved.isdisjoint(points), n, o, "reuse")
            labels, updates = [], []
            for i, x in enumerate(points):
                if math.fsum(x[:3]) > .3:
                    cost["invalid"] += 1
                    labels.append(None)
                elif blocked[o] == i:
                    cost["outage"] += 1
                    labels.append(None)
                else:
                    cost["updates"] += 1
                    labels.append(label(world, o, x))
                    updates.append((x, labels[-1]))
            future[o] = learn(core, heads[o], updates)
            paid = [(x, label(world, o, x)) for x in fresh[o]]
            delta = reward(core, heads[o], future[o], paid, bank[o], mode)
            if mode in ("progress", "memory"):
                diagnose(core, heads[o], future[o], world, o, panel[o], past[o], delta,
                         forecast, audit[o])
                totals["audit_questions"] += len(panel[o])
            if mode == "memory":
                # Hold the trajectory fixed. Only the progress estimator changes.
                def change(sample):
                    return brier(core, heads[o], sample) - brier(core, future[o], sample)
                target = change([(x, label(world, o, x)) for x in panel[o]])
                controls[o][0] += (change(paid) - target)**2
                controls[o][1] += (change(bank[o]) - target)**2
            past[o].append((source, delta))
            usage[source] += 1
            totals["probes"] += 2
            expected = dict(axis=wanted[o], offer=offered[o], source=source, points=points,
                            labels=labels, probe=[y for _, y in paid])
            for k, v in expected.items():
                check(encode(v) == encode(event[o][k]), n, o, k)
            close(forecast, event[o]["estimate"], n, o, "forecast")
            close(delta, event[o]["gain"], n, o, "measured gain")

        heads = future
        if n in (8, 12, 24):
            phase = {8: "early", 12: "mid", 24: "after"}[n]
            result = grade(world, core, heads, exam, totals, run["heads"] if n == 24 else None)
            check(encode(result) == encode(scores[phase]), phase, "scores")
    check(encode(result) == encode(run["results"]), "journal score")
    check(encode([usage[s] for s in SOURCES]) == encode(scores["usage"]), "source counts")
    check(sum(cost.values()) == 288 and
          encode([cost[k] for k in ("updates", "outage", "invalid")]) == encode(scores["cost"]),
          "cost")
    if mode in ("progress", "memory"):
        recorded = row["diagnosis"][mode]
        check(set(recorded) == set(ROLES), "diagnostic roles")
        for o in ROLES:
            check(encode(audit[o][:2]) == encode(recorded[o][:2]), o, "progress sign")
            for x, y in zip(audit[o][2:], recorded[o][2:], strict=True):
                close(x, y, o, "progress SSE")
    if mode == "memory":
        check(set(row["same_path"]) == set(ROLES), "same-path roles")
        for o in ROLES:
            for x, y in zip(controls[o], row["same_path"][o], strict=True):
                close(x, y, o, "same-path SSE")
    totals.update(cost)
    totals["trajectories"] += 1
    totals["decisions"] += len(exam)*2
    totals["both"] += result[2]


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
            lesson = material(seed, setting)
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
                      set(runs) == set(row["results"]) == set(MODES), source, "journal")
                check(set(row["diagnosis"]) == {"progress", "memory"}, source, "diagnostics")
                for mode in MODES:
                    try:
                        replay(seed, world, mode, base, runs[mode], lesson, row, counts)
                    except (KeyError, ValueError) as exc:
                        raise ValueError(f"{source}/{mode}: {exc}") from exc
                check(stamp == encode(base), source, "changed core")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
