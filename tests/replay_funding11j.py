"""Reproduce the PT11J6 and PT11J7 funding decisions, snapshots and three withdrawals.

PYTHONPATH=src python tests/replay_funding11j.py --journal-dir DIR --report FILE
"""
import argparse
from collections import Counter
import math
from pathlib import Path

from replay11j import (ROLES, add_and_fit, check, compare, digest, draw, encode, learn,
                       loss, marks, read, starting_pair, stream, target, validate_head)

VERSION = "pt11j6-v1"
SEEDS = range(1321, 1337)
SETTINGS = ("stable", "xor", "turn", "return")
MODES = ("adaptive", "fixed", "random", "flex", "repeat", "grow", "base", "always")
OPEN = "pt11j7-v1"
TRIALS = {VERSION: (SEEDS, MODES, "adaptive"),
          OPEN: (range(1341, 1357), ("open", "cautious", "always", "flex", "base", "adaptive"), "open")}
ACTIONS = ("R", "G", None)


def material(seed, version=VERSION):
    rounds = []
    observed = set()
    teach, first, later, exam = (stream(f"{version}:{key}:{seed}")
                                 for key in ("teach", "now", "late", "exam"))
    for _ in range(32):
        group = {}
        for o in ROLES:
            blocks = [[draw(r) for _ in range(k)] for r, k in
                      ((teach, 4), (first, 2), (later, 2))]
            group[o] = blocks
            for block in blocks:
                observed.update(block)
        rounds.append(group)
    panel = [draw(exam) for _ in range(512)]
    observed.update(panel)
    check(len(observed) == 32*2*8+512, seed, "repeated scenes")
    return rounds, panel


def fund(mode, shuffled, surprise, log):
    n = len(log)+1
    if mode == "random":
        return shuffled[n-1]
    if mode == "base" or mode in ("fixed", "flex", "repeat", "grow") and n%2:
        return None
    if mode == "fixed":
        return "R" if n%4 == 2 else "G"
    if mode in ("repeat", "grow"):
        return "R" if mode == "repeat" else "G"
    check(mode in ("adaptive", "flex", "always", "open", "cautious"), mode, "unknown funding rule")
    if mode == "adaptive":
        remaining = Counter(shuffled)
        remaining.subtract(e["action"] for e in log)
        options = [k for k in ("R", "G") if remaining[k]]
        if not options:
            return None
        # Strictly below the cutoff iff the entire tie group is below it.
        tied_or_lower = 1+sum(e["surprise"] <= surprise for e in log)
        if tied_or_lower*remaining.total() <= n*remaining[None]:
            return None
    else:
        remaining, options = Counter(), ["R", "G"]

    def estimate(key):
        weights, values = [], []
        for i, event in enumerate(log):
            if event["action"] != key:
                continue
            later = log[i+4]["later"] if i+4 < len(log) else None
            gains = [v for v in (event["gain"], later) if v is not None]
            if gains:
                w = .9**(n-i-2)/(1+16*(surprise-event["surprise"])**2)
                weights.append(w)
                values.append(w*math.fsum(gains)/len(gains))
        mass = math.fsum(weights)
        bonus = .01 if mode != "cautious" or not weights else 0.
        return round(math.fsum(values)/(2+mass)+bonus/math.sqrt(1+mass), 12)

    ranks = {k: estimate(k) for k in options}
    winner = max(ranks, key=ranks.get)
    optional = remaining[None] > 0 or mode in ("open", "cautious")
    return None if optional and ranks[winner] <= 0 else winner


def path(seed, o, setting, mode, core, initial, rounds, withdraw=None, at=18):
    shuffled = ["R"]*8 + ["G"]*8 + [None]*16
    if mode == "random":
        stream(f"{VERSION}:schedule:{seed}:{o}").shuffle(shuffled)
    states, baselines, log = [(initial, ())], [(initial, ())], []
    for n, group in enumerate(rounds, 1):
        pool, fresh, later = group[o]
        remove = withdraw if n == at else None
        labels = [target(setting, n, o, x) for x in pool]
        if remove == "exercise":
            labels[0] = None
        batch = [(x, y) for x, y in zip(pool, labels, strict=True) if y is not None]
        surprise = loss(core, states[-1], batch)
        pair, units = states[-1]
        baseline = (learn(core, pair, batch), units)
        action = fund(mode, shuffled, surprise, log)
        if action == "R":
            active = (learn(core, baseline[0], batch), units)
        elif action == "G":
            active = add_and_fit(core, baseline, batch, .8)
        else:
            active = baseline
        baselines.append(baseline)
        states.append(active)

        def score(t, xs, ys):
            task = list(zip(xs, ys, strict=True))
            return loss(core, baselines[t], task)-loss(core, states[t], task)

        now = ([None, None] if remove == "immediate" else
               [target(setting, n, o, x) for x in fresh])
        late = ([None, None] if remove == "delayed" else
                [target(setting, n, o, x) for x in later])
        gain = score(n, fresh, now) if action and None not in now else None
        credit = score(n-4, later, late) if n > 4 and log[n-5]["action"] and None not in late else None
        log.append(dict(labels=labels, now=now, late=late, surprise=surprise, action=action,
                        gain=gain, later=credit))
    if mode in ("adaptive", "random", "fixed"):
        check(Counter(e["action"] for e in log) == Counter(shuffled), o, mode, "budget")
    return log, states, baselines


def work(logs, states):
    examples = basis = 0
    for o in ROLES:
        for i, event in enumerate(logs[o]):
            examples += 4 if event["action"] is None else 8
            if event["action"] == "G":
                basis += 4*(len(states[o][i][1]) + len(states[o][i+1][1]))
    return [examples, basis]


def revise(seed, setting, mode, core, initial, rounds, exam, original, baseline, stats):
    source = next((t for t in [*range(17, 28), 16, 15, 14, 13] if original[t-1]["action"]), 18)
    results = {}
    for case, at in (("exercise", 18), ("immediate", source), ("delayed", source+4)):
        revised, states, _ = path(seed, "a", setting, mode, core, initial, rounds, case, at)
        check(original[:at-1] == revised[:at-1], case, "changed past")
        if case != "exercise":
            check(revised[at-1]["action"] == original[at-1]["action"], case, "feedback leak")
        updated = marks(core, states[-1], setting, 32, "a", exam)[0]
        results[case] = dict(exact=True, round=at, choice=sum(
            a["action"] != b["action"] for a, b in zip(original, revised, strict=True)),
            changed=sum(v != w for v, w in zip(baseline, updated, strict=True)))
        if mode == "open":
            funded = case == "exercise" or original[source-1]["action"] is not None
            results[case]["funded"] = funded
            stats["null_controls"] += not funded
            if not funded:
                check(not results[case]["choice"] and not results[case]["changed"], case, "null effect")
        stats[case+"_changes"] += results[case]["changed"]
        stats["withdrawals"] += 1
    return results


def replay(seed, setting, mode, base, run, row, rounds, exam, stats, main="adaptive"):
    check(set(run) == {"events", "states", "baseline"}, mode, "run fields")
    check(all(len(run[k]) == 33 and all(set(e) == set(ROLES) for e in run[k])
              for k in ("states", "baseline")), mode, "missing private states")
    core = base["shared"]
    initial = starting_pair(base, seed)
    logs, states, baselines = {}, {}, {}
    for o in ROLES[::-1]:
        logs[o], states[o], baselines[o] = path(seed, o, setting, mode, core, initial[o], rounds)
        for key, history in (("states", states[o]), ("baseline", baselines[o])):
            for i, state in enumerate(history):
                saved = run[key][i][o]
                check(saved[0] == o, mode, i, "role")
                validate_head(state, saved[1:], stats)
                stats["snapshots"] += 1
    compare([{o: logs[o][i] for o in ROLES} for i in range(32)], run["events"], mode, "events")
    flat = logs["a"]+logs["b"]
    counts = Counter(e["action"] for e in flat)
    result = dict(counts=[counts[k] for k in ACTIONS], work=work(logs, states),
                  now=math.fsum(e["gain"] or 0. for e in flat)/64,
                  late=math.fsum(e["later"] or 0. for e in flat)/56)
    for phase, n in (("early", 16), ("mid", 24), ("after", 32)):
        a, b = [marks(core, states[o][n], setting, n, o, exam) for o in ROLES]
        result[phase] = [len(a[1]), len(b[1]), len(a[1] & b[1])]
    result["brier"] = [a[2], b[2]]
    for o, expected in zip(ROLES, (a[0], b[0]), strict=True):
        recorded = marks(core, run["states"][-1][o][1:], setting, 32, o, exam)[0]
        check(expected == recorded, mode, o, "individual decisions")
    compare(result, row["results"][mode], mode, "results")
    if mode == main:
        revised = revise(seed, setting, mode, core, initial["a"], rounds, exam, logs["a"], a[0], stats)
        compare(revised, row["withdrawal"], mode, "withdrawals")
    stats["trajectories"] += 1
    stats["choices"] += len(flat)
    stats["decisions"] += len(ROLES)*len(exam)
    stats["training_examples"] += result["work"][0]
    stats["basis"] += result["work"][1]


def audit(folder, source):
    data = read(source)
    groups = data["groups"]
    version = data["protocol"]
    check(version in TRIALS and set(groups) == set(SETTINGS), "protocol")
    seeds, modes, main = TRIALS[version]
    stats = Counter()
    for setting, rows in groups.items():
        compare(list(seeds), [row["seed"] for row in rows], setting, "starts")
    for i, seed in enumerate(seeds):
        stamp = None
        rounds, exam = material(seed, version)
        for setting in SETTINGS:
            row = groups[setting][i]
            file = folder/f"{seed}-{setting}.json"
            journal = read(file)
            check(set(journal) == {"seed", "setting", "base", "runs"}, file, "journal fields")
            compare([seed, setting], [journal["seed"], journal["setting"]], file, "context")
            base, runs = journal["base"], journal["runs"]
            if stamp is None:
                stamp = digest(base)
            check(stamp == row["base"] == digest(base), file, "PT11A base")
            check(set(runs) == set(row["results"]) == set(modes) and digest(runs) == row["record"],
                  file, "journal binding")
            for mode in modes:
                try:
                    replay(seed, setting, mode, base, runs[mode], row, rounds, exam, stats, main)
                except (KeyError, ValueError, TypeError, IndexError) as exc:
                    raise ValueError(f"{file}/{mode}: {exc}") from exc
            check(stamp == digest(base), file, "changed core")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
