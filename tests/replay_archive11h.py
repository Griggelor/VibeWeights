"""Rebuild local archive and reset choices from unlabelled PT11A bases.

All competing private models are regenerated in order. The archived states
and fresh random readouts do not depend on any recorded choices.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from replay11h import (ROLES, SETTINGS, answers, assess, brier, change, check, close,
                       compare_weights, digest, draw, encode, infer, learn, starting_pair,
                       stream)


VERSION = "pt11h5-v1"
SEEDS = range(1121, 1137)
MODES = ("all", "short", "adaptive", "archive", "reset", "expand")


def material(seed, setting):
    menus, tests, slots, flips, random, final = (
        stream(f"{VERSION}:{key}:{seed}")
        for key in ("menu", "probe", "outage", "noise", "random", "exam"))
    rounds = []
    observed, reserved = set(), set()
    for n in range(1, 33):
        group = {}
        axes = (1, 2) if setting in ("menu", "both") and n >= 17 else (2, 1)
        for o, j in zip(ROLES, axes, strict=True):
            pool = [draw(menus, j) for _ in range(32)]
            extra = [draw(tests), draw(tests)]
            observed.update(pool)
            reserved.update(extra)
            changed = flips.sample(range(6), 2)
            if setting not in ("noise", "both") or not 13 <= n <= 22:
                changed = []
            group[o] = pool, extra, slots.randrange(5), changed, random.randrange(6), None
        rounds.append(group)
    exam = [draw(final) for _ in range(512)]
    reserved.update(exam)
    check(len(observed) == 32*64 and len(reserved) == 32*4+512 and
          observed.isdisjoint(reserved), seed, setting, "repeated scenes")
    return rounds, reserved, exam


def compete(core, states, batch, bank, seed, n, o, mode):
    first = learn(core, states[-1], batch)
    options = [states[-1], first, learn(core, first, batch)]
    if mode in ("archive", "expand"):
        options.extend(states[:-1])
    reset = -1
    if mode in ("reset", "expand"):
        source = stream(f"{VERSION}:new:{seed}:{n}:{o}")
        candidate = ([source.uniform(-.3, .3) for _ in range(4)]+[0.], [0.]*4)
        reset = len(options)
        options.append(learn(core, candidate, batch*2))

    def error(i):
        return round(brier(core, options[i], bank), 12)

    winner = min([1, 0, *range(2, len(options))], key=error)
    if winner == reset:
        kind, passes = "reset", 2
    elif winner > 2:
        kind, passes = "archive", 0
    else:
        kind, passes = "current", winner
    return options[winner], winner, kind, passes*len(batch), len(options)


def path(seed, setting, o, mode, core, initial, lesson, withdraw=False):
    rounds, reserved, _ = lesson
    checks, errors, log = [], [], []
    states = [initial]
    start = steps = 0
    chosen = Counter()
    for n, group in enumerate(rounds, 1):
        revoked = withdraw and n == 18
        event, batch, probes = answers((core, states[-1]), setting, n, o, group[o],
                                       mode, revoked, reserved)
        checks.append(probes)
        errors.append(brier(core, states[-1], probes) if probes else None)
        if mode == "adaptive":
            if probes:
                start = change(errors, start)
        elif mode != "all":
            start = max(n-3, 0)
        bank = [pair for round_pairs in checks[start:] for pair in round_pairs]
        selected, pick, kind, count, size = compete(core, states, batch, bank, seed, n, o, mode)
        steps += count
        chosen[kind] += 1
        chosen["revived"] += kind == "archive" and n >= 25 and pick-3 <= 16
        chosen["evaluated"] += size
        states.append(selected)
        event.update(start=start, pick=pick, error=errors[-1])
        log.append(event)
    return log, states, steps, chosen


def replay(seed, setting, mode, base, run, row, lesson, stats):
    core = base["shared"]
    origin = starting_pair(base, seed)
    results = row["results"][mode]
    check(len(run["events"]) == len(lesson[0]) and set(run["heads"]) == set(ROLES), "incomplete run")
    states, logs = {}, {}
    applied = 0
    for o in ROLES[::-1]:
        log, states[o], steps, chosen = path(seed, setting, o, mode, core, origin[o], lesson)
        logs[o] = log
        for n, (expected, event) in enumerate(zip(log, run["events"], strict=True), 1):
            check(set(event) == set(ROLES), n, "roles")
            for key, value in expected.items():
                if key == "error":
                    close(value, event[o][key], n, o, key)
                else:
                    check(encode(value) == encode(event[o][key]), n, o, key)
            stats["disagreements"] += expected["first"][expected["index"]] != expected["second"]
            stats["rechecks"] += 1
        compare_weights(states[o][32], run["heads"][o], stats)
        applied += steps
        use = [chosen[key] for key in ("archive", "reset", "revived", "evaluated")]
        check(encode(use) == encode(results["use"][o]), o, "archive use")
        stats.update(chosen)
    check(encode(results["applied"]) == encode(applied), "applied updates")
    exam = lesson[2]
    for phase, n in (("early", 16), ("mid", 24), ("after", 32)):
        recorded = run["heads"] if n == 32 else None
        scores, loss, flags = assess(core, states, setting, n, exam, recorded)
        check(encode(scores) == encode(results[phase]), phase, "scores")
    check(encode(scores) == encode(run["results"]), "journal scores")
    for x, y in zip(loss, results["brier"], strict=True):
        close(x, y, "final Brier")
    if mode == "expand":
        altered, revised, _, _ = path(seed, setting, "a", mode, core, origin["a"], lesson, withdraw=True)
        changed = sum((infer(core, revised[32], x)[1] >= .5) != flag
                      for x, flag in zip(exam, flags["a"], strict=True))

        def count(field):
            return sum(x[field] != y[field] for x, y in zip(logs["a"], altered, strict=True))

        removal = dict(changed=changed, exact=True, probe=logs["a"][17]["index"] >= 5,
                       choice=count("pick"))
        check(encode(removal) == encode(row["withdrawal"]), "withdrawal")
        stats["withdrawals"] += 1
        stats["changed"] += changed
    stats["applied"] += applied
    stats["trajectories"] += 1
    stats["decisions"] += len(ROLES)*len(exam)
    stats["both"] += scores[2]


def audit(folder, report):
    data = json.loads(report.read_text(encoding="utf-8"))
    groups = data["groups"]
    check(data["protocol"] == VERSION and set(groups) == set(SETTINGS), "protocol")
    costs = dict(attempts=160, probes=64, rechecks=32)
    check(encode(costs) == encode(data["costs"]), "budget")
    stats = Counter()
    for setting, rows in groups.items():
        check([r["seed"] for r in rows] == list(SEEDS), setting, "starts")
    for i, seed in enumerate(SEEDS):
        stamp = None
        for setting in SETTINGS:
            lesson = material(seed, setting)
            source = folder/f"{seed}-{setting}.json"
            journal = json.loads(source.read_text(encoding="utf-8"))
            check((journal["seed"], journal["setting"]) == (seed, setting), source, "context")
            base, runs = journal["base"], journal["runs"]
            row = groups[setting][i]
            check(stamp is None or stamp == digest(base), source, "changed base")
            stamp = digest(base)
            check(set(runs) == set(row["results"]) == set(MODES) and digest(runs) == row["record"],
                  source, "journal")
            for mode in MODES:
                try:
                    replay(seed, setting, mode, base, runs[mode], row, lesson, stats)
                except (KeyError, ValueError) as exc:
                    raise ValueError(f"{source}/{mode}: {exc}") from exc
            check(stamp == digest(base), source, "changed core")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
