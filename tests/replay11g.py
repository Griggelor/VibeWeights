"""Reconstruct the PT11G courses from PT11A bases and fresh random streams.

PYTHONPATH=src python tests/replay11g.py --journal-dir DIR --report FILE

Recorded decisions, labels, gains and final states are comparison targets only.
All updates use the separate scalar recurrence from the PT11D audit.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11d import digest, encode, starting_pair, stream
from replay11f import label, margins, ROLES, WORLDS
from test_exchange_audit11d import infer, learn

VERSION = "pt11g-v1"
SEEDS = range(1001, 1017)
SETTINGS = ("shared", "split", "switch")
SOURCES = ("own", "peer", "mix", "make")
MODES = SOURCES + ("cycle", "progress", "reverse")


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11G replay mismatch: {where}")


def close(x, y, *where):
    check(type(y) in (float, int) and math.isfinite(y) and abs(x-y) < 1.e-10,
          *where, x, y)


def draw(r, axis=None):
    while True:
        point = tuple(r.uniform(-1, 1)*(.1 if i == axis else 1.) for i in range(3))
        if math.fsum(point) <= .3:
            return point + (1.,)


def demand(pool):
    thin = [j for j in range(3) if math.fsum(x[j]**2 for x in pool) < 32*.12]
    return thin[0] if len(thin) == 1 else None


def offer(pool, axis):
    if axis is None:
        return list(range(8))
    return sorted(sorted(range(32), key=lambda i: -round(abs(pool[i][axis]), 12))[:8])


def construct(source, own, incoming, axis):
    if source == "peer":
        return incoming
    if axis is None:
        return own[:8]
    out = []
    for i, x in enumerate(own[:8]):
        if source == "make":
            cost = sum(x[j] for j in range(3) if j != axis)
            value = max(-1., min(1., .3-cost-1.e-10)) if i % 2 else -1.
        else:
            value = incoming[i][axis]
        out.append(x[:axis] + (value,) + x[axis+1:])
    return out


def choose(core, head, source, own, incoming, axis):
    def rank(points):
        order = margins(core, head, points)
        return sorted(range(len(points)), key=order.__getitem__)
    here = rank(own)
    if source == "own":
        return [own[i] for i in sorted(here[:6])]
    other = construct(source, own, incoming, axis)
    chosen = {own[i] for i in here[:3]}
    there = []
    for i in rank(other):
        if other[i] not in chosen:
            there.append(i)
            chosen.add(other[i])
            if len(there) == 3:
                break
    extras = [other[i] for i in sorted(there)]
    local = [i for i in here if own[i] not in extras][:6-len(extras)]
    return [own[i] for i in sorted(local)] + extras


def predict(source, history):
    recent = [g for s, g in history if s == source][-8:]
    return math.fsum(recent)/(len(recent)+1)


def policy(mode, order, history):
    if mode in SOURCES:
        return mode
    t = len(history) + 1
    if mode == "cycle" or t <= 4:
        return order[(t-1) % 4]
    if t % 5 == 0:
        return order[t//5-1]
    pick = min if mode == "reverse" else max
    return pick(order, key=lambda source: round(predict(source, history), 12))


def brier(core, head, batch):
    return math.fsum((infer(core, head, x)[1]-y)**2 for x, y in batch)/len(batch)


def weights(reference, recorded, counts):
    for row, saved in zip(reference, recorded, strict=True):
        for v, w in zip(row, saved, strict=True):
            close(v, w, "weight")
            counts["max_abs_error"] = max(counts["max_abs_error"], abs(v-w))


def material(seed, setting):
    def rng(key):
        return stream(f"{VERSION}:{key}:{seed}")

    menus, probes, outages = map(rng, ("menu", "probe", "outage"))
    audits = rng("audit")
    orders = {o: list(SOURCES) for o in ROLES}
    for o in ROLES:
        stream(f"{VERSION}:order:{seed}:{o}").shuffle(orders[o])

    rows = []
    observed, reserved = set(), set()
    for n in range(1, 25):
        axes = {"shared": (2, 2), "split": (2, 1),
                "switch": (2, 1) if n <= 12 else (1, 2)}[setting]
        pool = {o: [draw(menus, axis) for _ in range(32)] for o, axis in zip(ROLES, axes)}
        fresh = {o: [draw(probes), draw(probes)] for o in ROLES}
        blocked = {o: outages.randrange(6) for o in ROLES}
        audit = {o: [draw(audits) for _ in range(64)] for o in ROLES}
        for o in ROLES:
            observed.update(pool[o])
            reserved.update(fresh[o])
            reserved.update(audit[o])
        rows.append((pool, fresh, blocked, audit))

    exam_rng = rng("exam")
    exam = [draw(exam_rng) for _ in range(512)]
    reserved.update(exam)
    check(len(observed) == 24*64 and len(reserved) == 24*2*(2+64) + 512 and
          observed.isdisjoint(reserved), seed, setting, "overlap")
    return rows, orders, reserved, exam


def grade(world, core, heads, exam, stats, recorded=None):
    hits = {}
    for o in ROLES:
        hits[o] = set()
        if recorded is not None:
            weights(heads[o], recorded[o], stats)
        for i, x in enumerate(exam):
            guess = infer(core, heads[o], x)[1] >= .5
            if recorded is not None:
                saved = infer(core, recorded[o], x)[1] >= .5
                check(guess == saved, o, i, "decision")
            if guess == label(world, o, x):
                hits[o].add(i)
    return [len(hits["a"]), len(hits["b"]), len(hits["a"] & hits["b"])]


def diagnose(core, old, new, world, owner, panel, history, delta, prediction, totals):
    """Measure after-the-fact quality. The caller never uses these totals to learn."""
    probes = [(x, label(world, owner, x)) for x in panel]
    actual = brier(core, old, probes) - brier(core, new, probes)
    totals[0] += actual * delta > 0
    totals[1] += actual * delta < 0
    totals[2] += (actual - delta)**2
    totals[3] += actual**2
    if len(history) >= 5:
        past = [g for _, g in history[-8:]]
        pooled = math.fsum(past)/(1+len(past))
        totals[4] += (actual - prediction)**2
        totals[5] += (actual - pooled)**2
        totals[6] += actual**2


def replay(seed, world, mode, base, run, result, lesson, stats, diagnosis):
    rows, orders, reserved, exam = lesson
    core = base["shared"]
    heads = starting_pair(base, seed)
    past = {o: [] for o in ROLES}
    cost = Counter()
    quality = {o: [0]*7 for o in ROLES}
    check((diagnosis is not None) == (mode == "progress"), "missing diagnostic")
    check(len(run["events"]) == 24 and set(run["heads"]) == set(ROLES), "incomplete run")
    for n, (row, event) in enumerate(zip(rows, run["events"], strict=True), start=1):
        pool, fresh, blocked, audit = row
        axes = {o: demand(pool[o]) for o in ROLES}
        sent = {o: offer(pool[o], axes[peer]) for o, peer in zip(ROLES, ROLES[::-1])}
        future = {}
        check(set(event) == set(ROLES), n, "missing owner")
        for o, peer in zip(ROLES[::-1], ROLES):
            source = policy(mode, orders[o], past[o])
            estimate = predict(source, past[o])
            incoming = [pool[peer][i] for i in sent[peer]]
            points = choose(core, heads[o], source, pool[o], incoming, axes[o])
            check(len(set(points)) == 6 and reserved.isdisjoint(points), n, o, "reuse")
            labels, updates = [], []
            for j, x in enumerate(points):
                if math.fsum(x[:3]) > .3:
                    cost["invalid"] += 1
                    y = None
                elif j == blocked[o]:
                    cost["outage"] += 1
                    y = None
                else:
                    y = label(world, o, x)
                    updates.append((x, y))
                    cost["updates"] += 1
                labels.append(y)
            future[o] = learn(core, heads[o], updates)
            probes = [(x, label(world, o, x)) for x in fresh[o]]
            delta = brier(core, heads[o], probes) - brier(core, future[o], probes)
            if diagnosis is not None:
                diagnose(core, heads[o], future[o], world, o, audit[o], past[o], delta,
                         estimate, quality[o])
                stats["audit_questions"] += len(audit[o])
            past[o].append((source, delta))
            expected = dict(axis=axes[o], offer=sent[o], source=source, points=points,
                            labels=labels, probe=[y for _, y in probes])
            for key, value in expected.items():
                check(encode(value) == encode(event[o][key]), n, o, key)
            close(estimate, event[o]["estimate"], n, o, "estimated progress")
            close(delta, event[o]["gain"], n, o, "realized progress")
            stats["source_" + source] += 1
            stats["probes"] += 2
        heads = future
        if n in (8, 12, 24):
            phase = {8: "early", 12: "mid", 24: "after"}[n]
            scores = grade(world, core, heads, exam, stats, run["heads"] if n == 24 else None)
            check(encode(scores) == encode(result[phase]), phase, "reported scores")
    check(encode(scores) == encode(run["results"]), "journal scores")
    check(sum(cost.values()) == 288 and
          encode([cost[k] for k in ("updates", "outage", "invalid")]) == encode(result["cost"]),
          "cost")
    if diagnosis is not None:
        check(set(diagnosis) == set(ROLES), "diagnostic roles")
        for o in ROLES:
            check(encode(quality[o][:2]) == encode(diagnosis[o][:2]), o, "progress sign")
            for x, y in zip(quality[o][2:], diagnosis[o][2:], strict=True):
                close(x, y, o, "progress SSE")
    usage = Counter(source for log in past.values() for source, _ in log)
    check(encode([usage[s] for s in SOURCES]) == encode(result["usage"]), "source counts")
    stats.update(cost)
    stats["trajectories"] += 1
    stats["decisions"] += len(exam)*2
    stats["both"] += scores[2]


def audit(folder, report):
    data = json.loads(report.read_text(encoding="utf-8"))
    groups = data["groups"]
    check(data["protocol"] == VERSION and set(groups) == set(SETTINGS), "protocol")
    check(encode(data["costs"]) == encode(dict(attempts=144, probes=48, audit_per_head=1536)),
          "budget")
    stats = Counter()
    origins = {}
    for setting in SETTINGS:
        check(set(groups[setting]) == set(WORLDS), setting, "worlds")
        for world in WORLDS:
            rows = groups[setting][world]
            check([r["seed"] for r in rows] == list(SEEDS), setting, world, "starts")
        for i, seed in enumerate(SEEDS):
            lesson = material(seed, setting)
            for world in WORLDS:
                source = folder/f"{seed}-{setting}-{world}.json"
                journal = json.loads(source.read_text(encoding="utf-8"))
                check((journal["seed"], journal["setting"], journal["world"]) ==
                      (seed, setting, world), source, "context")
                base, runs = journal["base"], journal["runs"]
                row = groups[setting][world][i]
                stamp = origins.setdefault(seed, encode(base))
                check(stamp == encode(base) and digest(runs) == row["record"], source, "origin")
                check(set(runs) == set(row["results"]) == set(MODES), source, "methods")
                for mode in MODES:
                    try:
                        replay(seed, world, mode, base, runs[mode], row["results"][mode],
                               lesson, stats, row["diagnosis"] if mode == "progress" else None)
                    except (ValueError, KeyError) as exc:
                        raise ValueError(f"{source}/{mode}: {exc}") from exc
                check(stamp == encode(base), source, "changed core")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
