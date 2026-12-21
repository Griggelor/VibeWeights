"""Reconstruct PT11H from each frozen PT11A model and independent streams.

Recorded actions, answers and learned weights are comparison targets only.
The change detector explicitly evaluates each possible split using slices.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11d import digest, encode, starting_pair, stream
from replay11g import ROLES, brier, choose, demand, draw, infer, learn


VERSION = "pt11h-v1"
SEEDS = range(1101, 1117)
SETTINGS = ("stable", "menu", "rule", "noise", "both", "return")
MODES = ("all", "short", "adaptive", "random", "blind", "once")


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11H replay mismatch: {where}")


def close(x, y, *where):
    check(type(y) in (float, int) and math.isfinite(y) and abs(x-y) < 1.e-10,
          *where, x, y)


def compare_weights(reference, saved, stats):
    for row, other in zip(reference, saved, strict=True):
        for x, y in zip(row, other, strict=True):
            close(x, y, "weight")
            stats["max_abs_error"] = max(stats["max_abs_error"], abs(x-y))


def change(errors, previous):
    """Compare the two sides from scratch after each new observation."""
    samples = [(i, e) for i, e in enumerate(errors) if i >= previous and e is not None]
    values = [e for i, e in samples]
    best, start = .12, previous
    for left in range(2, len(values)-1):
        right = len(values)-left
        rise = math.fsum(values[left:])/right - math.fsum(values[:left])/left
        strength = round(rise**2*left*right/len(values), 12)
        if rise > 0 and strength > best:
            best, start = strength, samples[left][0]
    return start


def label(setting, n, o, x):
    a, b, c, _ = x
    if o == "b":
        return int(a+b > c)
    reverse = ((setting in ("rule", "both") and n >= 17)
               or (setting == "return" and 17 <= n <= 24))
    return int(5*a+3*c > 7*b) ^ reverse


def material(seed, setting):
    menus, tests, slots, flips, random, final, audit = (
        stream(f"{VERSION}:{key}:{seed}")
        for key in ("menu", "probe", "outage", "noise", "random", "exam", "audit"))
    rounds = []
    observed, reserved = set(), set()
    for n in range(1, 33):
        group = {}
        axes = (1, 2) if setting in ("menu", "both") and n >= 17 else (2, 1)
        for o, j in zip(ROLES, axes, strict=True):
            pool = [draw(menus, j) for _ in range(32)]
            extra = [draw(tests), draw(tests)]
            observed.update(pool)
            panel = [draw(audit) for _ in range(64)]
            reserved.update(extra+panel)
            slot = slots.randrange(5)
            changed = flips.sample(range(6), 2)
            if setting not in ("noise", "both") or not 13 <= n <= 22:
                changed = []
            group[o] = pool, extra, slot, changed, random.randrange(6), panel
        rounds.append(group)
    exam = [draw(final) for _ in range(512)]
    reserved.update(exam)
    check(len(observed) == 32*64 and len(reserved) == 32*2*66+512 and
          observed.isdisjoint(reserved), seed, setting, "repeated scenes")
    return rounds, reserved, exam


def answers(model, setting, n, o, row, mode, revoked, reserved):
    """Corrupt only delivered positions. Never restore a disputed first answer."""
    core, head = model
    pool, fresh, slot, flips, random, _ = row
    questions = choose(core, head, "make", pool, [], demand(pool))[:5]
    check(len(set(questions)) == 5 and reserved.isdisjoint(questions) and
          all(math.fsum(x[:3]) <= .3 for x in questions), n, o, "invalid question")
    all_points = questions+fresh
    present = [i for i in range(len(all_points)) if i != slot]
    clean = [label(setting, n, o, x) for x in all_points]
    first = clean.copy()
    first[slot] = None
    for j in flips:
        first[present[j]] ^= 1

    def surprise(i):
        return round(abs(infer(core, head, all_points[i])[1]-first[i]), 12)

    index = present[random] if mode == "random" else max(present, key=surprise)
    second = None if revoked else clean[index]
    evidence = first.copy()
    if mode != "blind":
        evidence[index] = second
    batch = [(x, y) for x, y in zip(questions, evidence[:5], strict=True) if y is not None]
    probes = [] if None in evidence[5:] else list(zip(fresh, evidence[5:], strict=True))
    return dict(points=questions, first=first, index=index, second=second), batch, probes


def path(setting, o, mode, core, initial, lesson, withdraw=False):
    rounds, reserved, _ = lesson
    checks, errors, log = [], [], []
    head = initial
    states = {}
    start = steps = 0
    gain = 0.
    for n, group in enumerate(rounds, 1):
        revoked = withdraw and n == 18
        event, batch, probes = answers((core, head), setting, n, o, group[o], mode, revoked, reserved)
        checks.append(probes)
        errors.append(brier(core, head, probes) if probes else None)
        if mode == "short":
            start = max(n-3, 0)
        elif mode not in ("all", "once") and probes:
            start = change(errors, start)
        one = learn(core, head, batch)
        if mode == "once":
            k, head = 1, one
        else:
            candidates = (head, one, learn(core, one, batch))
            bank = [pair for group in checks[start:] for pair in group]

            def score(i):
                return round(brier(core, candidates[i], bank), 12)

            k = min((1, 0, 2), key=score)
            head = candidates[k]
        if mode == "adaptive" and not withdraw:
            # Offline comparison only. No observation here is used for training.
            panel = [(x, label(setting, n, o, x)) for x in group[o][-1]]
            gain += brier(core, one, panel) - brier(core, head, panel)
        steps += k*len(batch)
        event.update(start=start, passes=k, error=errors[-1])
        log.append(event)
        if n in (16, 24, 32):
            states[n] = head
    return log, states, steps, gain


def assess(core, states, setting, n, exam, record=None):
    hits, loss, flags = {}, {}, {}
    for o in ROLES:
        head = states[o][n]
        p = [infer(core, head, x)[1] for x in exam]
        flags[o] = [v >= .5 for v in p]
        if record is not None:
            saved = [infer(core, record[o], x)[1] >= .5 for x in exam]
            check(saved == flags[o], o, "individual decisions")
        truth = [label(setting, n, o, x) for x in exam]
        loss[o] = math.fsum((v-y)**2 for v, y in zip(p, truth, strict=True))/len(exam)
        hits[o] = {i for i, y in enumerate(truth) if flags[o][i] == y}
    scores = [len(hits["a"]), len(hits["b"]), len(hits["a"] & hits["b"])]
    return scores, [loss[o] for o in ROLES], flags


def replay(seed, setting, mode, base, run, row, lesson, stats):
    core = base["shared"]
    origin = starting_pair(base, seed)
    results = row["results"][mode]
    check(len(run["events"]) == len(lesson[0]) and set(run["heads"]) == set(ROLES), "incomplete run")
    states, logs = {}, {}
    applied = 0
    for o in ROLES[::-1]:
        log, states[o], steps, gain = path(setting, o, mode, core, origin[o], lesson)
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
        if mode == "adaptive":
            close(gain, results["gain"][ROLES.index(o)], o, "audit gain")
            stats["audit_questions"] += 32*64
    disputes = [e for log in logs.values() for e in log if e["first"][e["index"]] != e["second"]]
    cuts = {o:[n for n,(x,y) in enumerate(zip(log,log[1:]),2) if x["start"] != y["start"]]
            for o,log in logs.items()}
    for key,value in dict(applied=applied, detected=len(disputes), cuts=cuts,
                          retained=[len(logs[o])-logs[o][-1]["start"] for o in ROLES],
                          control=sum(e["index"] >= 5 for e in disputes)).items():
        check(encode(value) == encode(results[key]), "summary", key)
    exam = lesson[2]
    for phase, n in (("early", 16), ("mid", 24), ("after", 32)):
        recorded = run["heads"] if n == 32 else None
        scores, loss, flags = assess(core, states, setting, n, exam, recorded)
        check(encode(scores) == encode(results[phase]), phase, "scores")
    check(encode(scores) == encode(run["results"]), "journal scores")
    for x, y in zip(loss, results["brier"], strict=True):
        close(x, y, "final Brier")
    if mode == "adaptive":
        altered, revised, _, _ = path(setting, "a", mode, core, origin["a"], lesson, withdraw=True)
        changed = sum((infer(core, revised[32], x)[1] >= .5) != flag
                      for x, flag in zip(exam, flags["a"], strict=True))
        def count(field):
            return sum(x[field] != y[field] for x,y in zip(logs["a"],altered,strict=True))

        removal = dict(changed=changed, exact=True, probe=logs["a"][17]["index"] >= 5,
                       cut=count("start"), query=count("index"), choice=count("passes"))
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
    costs = dict(attempts=160, probes=64, rechecks=32, audit_per_head=2048)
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
