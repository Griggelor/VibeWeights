"""Reproduce private width choices with independent scalar head and radial math."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

from replay11h import (ROLES, change, check, close, compare_weights, digest, draw, encode,
                       infer, learn, starting_pair, stream)


VERSION = "pt11h6-v1"
SEEDS = range(1141, 1157)
SETTINGS = ("linear", "xor", "turn")
MODES = ("plain", "limited", "open", "forced")


def material(seed):
    menu, tests, slots, final = (stream(f"{VERSION}:{key}:{seed}")
                                 for key in ("menu", "probe", "outage", "exam"))
    rounds, seen = [], set()
    for _ in range(40):
        group = {}
        for o in ROLES:
            xs = [draw(menu) for _ in range(5)]
            probes = [draw(tests), draw(tests)]
            seen.update(xs+probes)
            group[o] = xs, probes, slots.randrange(5)
        rounds.append(group)
    exam = [draw(final) for _ in range(512)]
    seen.update(exam)
    check(len(seen) == 40*2*7+512, seed, "repeated scene")
    return rounds, exam


def target(setting, n, o, x):
    a, b, c, _ = x
    if setting == "xor" or (setting == "turn" and n > 16):
        return int((a if o == "a" else c)*b > 0)
    return int(5*a+3*c > 7*b if o == "a" else a+b > c)


def features(units, x):
    # Direct squared differences, avoiding the production distance routine.
    return [math.exp(-sum((u-v)**2 for u, v in zip(center, x, strict=True))/(2*radius**2))
            for center, radius, _ in units]


def forecast(core, state, x):
    pair, units = state
    hidden, p = infer(core, pair, x)
    if not units:
        return p
    base = math.fsum(u*v for u, v in zip(hidden+[1.], pair[0], strict=True))
    delta = math.fsum(unit[2]*v for unit, v in zip(units, features(units, x), strict=True))
    return .5+.5*math.tanh((base+delta)/2.)


def add_and_fit(core, state, batch, radius=None):
    pair, units = state
    if radius is not None:
        occupied = {c for c, _, _ in units}

        def surprise(item):
            x, y = item
            return round(abs(forecast(core, state, x)-y), 12)

        candidates = [item for item in batch if item[0] not in occupied]
        center, _ = max(candidates, key=surprise)
        units = units+((center, radius, 0.),)
    for x, y in batch:
        vec = features(units, x)
        scale = max(1., math.fsum(v*v for v in vec))
        diff = (y-forecast(core, (pair, units), x))/(2*scale)
        units = tuple((c, r, w+diff*v) for (c, r, w), v in zip(units, vec, strict=True))
    return pair, units


def choices(core, state, batch, mode):
    pair, units = state
    options = {}
    if mode != "forced":
        options[0] = state
        options[1] = (learn(core, pair, batch), units)
        options[2] = (learn(core, pair, batch*2), units)
    if mode in ("limited", "open"):
        options[3] = add_and_fit(core, state, batch)
    if mode in ("forced", "open") or (mode == "limited" and len(units) < 4):
        for k, radius in enumerate((.35, .8), 4):
            options[k] = add_and_fit(core, state, batch, radius)
    return options


def loss(core, state, panel):
    return math.fsum((forecast(core, state, x)-y)**2 for x, y in panel)/len(panel)


def path(setting, o, mode, core, initial, rounds, withdraw=False):
    bank, errors, log = [], [], []
    states = [(initial, ())]
    start = 0
    for n, group in enumerate(rounds, 1):
        pool, fresh, slot = group[o]
        labels = [target(setting, n, o, x) if j != slot else None for j, x in enumerate(pool)]
        if withdraw and n == 18:
            labels[1 if slot == 0 else 0] = None
        batch = [(x, y) for x, y in zip(pool, labels, strict=True) if y is not None]
        probes = [(x, target(setting, n, o, x)) for x in fresh]
        bank.extend(probes)
        errors.append(loss(core, states[-1], probes))
        start = change(errors, start)
        options = choices(core, states[-1], batch, mode)
        active = bank[2*start:]
        ranks = {k: round(loss(core, h, active), 12) for k, h in options.items()}
        picked = min((k for k in (1, 0, 2, 3, 4, 5) if k in options), key=ranks.get)
        states.append(options[picked])
        log.append(dict(labels=labels, probe=[y for _, y in probes], pick=picked,
                        start=start, width=len(states[-1][1]), error=errors[-1]))
    return log, states


def assess(core, states, setting, n, panel, recorded=None):
    hits, flags, brier = {}, {}, []
    for o in ROLES:
        pred = [forecast(core, states[o][n], x) for x in panel]
        truth = [target(setting, n, o, x) for x in panel]
        brier.append(math.fsum((v-y)**2 for v, y in zip(pred, truth, strict=True))/len(panel))
        flags[o] = [p >= .5 for p in pred]
        if recorded is not None:
            saved = [forecast(core, recorded[o], x) >= .5 for x in panel]
            check(saved == flags[o], o, "individual decisions")
        hits[o] = {i for i, y in enumerate(truth) if y == flags[o][i]}
    scores = [len(hits["a"]), len(hits["b"]), len(hits["a"] & hits["b"])]
    return scores, brier, flags


def validate_head(reference, saved, stats):
    pair, units = reference
    old, recorded = saved
    compare_weights(pair, old, stats)
    for (center, width, w), (c, r, value) in zip(units, recorded, strict=True):
        check(encode([center, width]) == encode([c, r]), "radial center or radius")
        close(w, value, "radial coefficient")
        stats["max_radial_error"] = max(stats["max_radial_error"], abs(w-value))


def replay(seed, setting, mode, base, run, row, lesson, stats):
    core = base["shared"]
    origin = starting_pair(base, seed)
    rounds, exam = lesson
    results = row["results"][mode]
    check(len(run["events"]) == len(rounds) and set(run["heads"]) == set(ROLES), "incomplete run")
    states, logs = {}, {}
    histogram = [0]*6
    for o in ROLES[::-1]:
        log, states[o] = path(setting, o, mode, core, origin[o], rounds)
        logs[o] = log
        for n, (expected, event) in enumerate(zip(log, run["events"], strict=True), 1):
            check(set(event) == set(ROLES), n, "roles")
            for key, value in expected.items():
                if key == "error":
                    close(value, event[o][key], n, o, key)
                else:
                    check(encode(value) == encode(event[o][key]), n, o, key)
            histogram[expected["pick"]] += 1
            stats[f"pick_{expected['pick']}"] += 1
        validate_head(states[o][-1], run["heads"][o], stats)
    check(encode(histogram) == encode(results["picks"]), "choice histogram")
    widths = [len(states[o][-1][1]) for o in ROLES]
    check(encode(widths) == encode(results["widths"]), "final widths")
    for phase, n in (("early", 16), ("mid", 24), ("after", 40)):
        recorded = run["heads"] if n == 40 else None
        scores, losses, flags = assess(core, states, setting, n, exam, recorded)
        check(encode(scores) == encode(results[phase]), phase, "scores")
    check(encode(scores) == encode(run["results"]), "journal scores")
    for x, y in zip(losses, results["brier"], strict=True):
        close(x, y, "final Brier")
    if mode == "open":
        silent = {o: {40: (states[o][-1][0], ())} for o in ROLES}
        scores, _, muted = assess(core, silent, setting, 40, exam)
        flips = [sum(a != b for a,b in zip(muted[o], flags[o], strict=True)) for o in ROLES]
        check(encode(dict(after=scores, changed=flips)) == encode(row["ablated"]), "ablation")
        stats["ablated_flips"] += sum(flips)
        amended, revised = path(setting, "a", mode, core, origin["a"], rounds, withdraw=True)
        changed = sum((forecast(core, revised[-1], x) >= .5) != flag
                      for x, flag in zip(exam, flags["a"], strict=True))
        choice = sum(e["pick"] != r["pick"] for e,r in zip(logs["a"], amended, strict=True))
        units = states["a"][-1][1]
        summary = dict(changed=changed, choice=choice, exact=True, different_units=units != revised[-1][1],
                       refusals=2+int(units != states["b"][-1][1]))
        check(encode(summary) == encode(row["withdrawal"]), "withdrawal")
        stats["withdrawals"] += 1
        stats["changed"] += changed
    stats["trajectories"] += 1
    stats["decisions"] += len(ROLES)*len(exam)
    stats["both"] += scores[2]


def audit(folder, report):
    data = json.loads(report.read_text(encoding="utf-8"))
    groups = data["groups"]
    check(data["protocol"] == VERSION and set(groups) == set(SETTINGS), "protocol")
    check(encode(data["costs"]) == encode(dict(attempts=200, probes=80, rechecks=0)), "budget")
    stats = Counter()
    for setting, rows in groups.items():
        check([r["seed"] for r in rows] == list(SEEDS), setting, "starts")
    for i, seed in enumerate(SEEDS):
        stamp = None
        lesson = material(seed)
        for setting in SETTINGS:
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
