"""Rebuild PT11J from the frozen PT11A bases and independent random streams.

PYTHONPATH=src python tests/replay11j.py --journal-dir DIR --report FILE

No training labels, rankings, weights or choices are taken from the journals.
Re-use the PT11D scalar recurrence and PT11H/PT11I reference implementations.
"""
import argparse
from collections import Counter
import math
from pathlib import Path

from replay11h import ROLES, digest, draw, encode, learn, starting_pair, stream
from replay_growth11h import add_and_fit, forecast, loss, validate_head
from replay11i import compare, execute, program, read

VERSION = "pt11j-v1"
SEEDS = range(1301, 1317)
SETTINGS = ("stable", "return", "xor", "turn", "noise")
MODES = ("adaptive", "short", "greedy", "narrow", "middle", "broad", "random", "full")
NAMES = ("once", "twice", "narrow", "wide", "fresh", "chain")
WIDTHS = (2, 3, 6)


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11J replay mismatch: {where}")


def material(seed, setting):
    teach, probe, now, late, noise, final = (stream(f"{VERSION}:{key}:{seed}")
        for key in ("teach", "probe", "now", "late", "noise", "exam"))
    rounds, seen = [], set()
    for n in range(1, 33):
        group = {}
        for o in ROLES:
            blocks = [[draw(r) for _ in range(k)]
                      for r, k in ((teach, 4), (probe, 12), (now, 2), (late, 2))]
            for block in blocks:
                seen.update(block)
            flip = noise.randrange(4) if setting == "noise" and 13 <= n <= 22 else None
            group[o] = (*blocks, flip)
        rounds.append(group)
    exam = [draw(final) for _ in range(512)]
    seen.update(exam)
    check(len(seen) == 32*2*20+512, seed, setting, "repeated scene")
    return rounds, exam


def target(setting, n, o, x):
    a, b, c, _ = x
    if setting == "xor" or setting == "turn" and n >= 17:
        return int((a if o == "a" else c)*b > 0)
    if o == "b":
        return int(a+b > c)
    return int(5*a+3*c > 7*b) ^ (setting == "return" and 17 <= n <= 24)


def continuation(core, initial, previous, batches, code):
    batch = batches[-1]
    four = [item for block in batches[-4:] for item in block]
    return {
        "once": (learn(core, previous["once"][0], batch), ()),
        "twice": (learn(core, previous["twice"][0], batch*2), ()),
        "narrow": add_and_fit(core, previous["narrow"], batch, .35),
        "wide": add_and_fit(core, previous["wide"], batch, .8),
        "fresh": (learn(core, initial, four*2), ()),
        "chain": execute(core, ("chain", *previous["chain"]), batch, code)[1:],
    }


def instruction(now, code):
    """Match the I7 reference search using the single-pass readout as baseline."""
    if not now:
        return {}
    alternatives = dict(wait="once", learn="twice", grow="narrow", wide="wide")
    if len(code) > 1:
        alternatives["combo:"+code] = "chain"
    return {key: (None, now[name]) for key, name in alternatives.items()}


def work(n, states, batches, code):
    """Count basis terms directly from each new training point's visibility."""
    size = len(batches[-1])
    recent = sum(map(len, batches[-4:]))
    totals = {"once": [size, 0, 0, 9], "twice": [2*size, 0, 0, 9],
              "fresh": [2*recent, 0, 0, 9]}
    for name, sequence in (("narrow", "G"), ("wide", "W"), ("chain", code)):
        old = len(states[n-1][name][1])
        new = len(states[n][name][1])
        growth_steps = len(sequence) - sequence.count("L")
        presentations = size * (len(sequence) + sequence.count("L"))
        check(new-old == min(size, growth_steps), name, n, "private growth")
        basis = sum((old+j)*(size-j) + (old+j+1)*size for j in range(new-old))
        # A step after the last centre can still fit the current units.
        basis += (growth_steps - (new-old))*size*new
        totals[name] = [presentations, basis, new-old, 9+6*new]
    return totals


def build(setting, o, core, initial, rounds, withdraw=None):
    """Simulate all six private trajectories, including the never-selected ones."""
    batches, feedback, frames, probes = [], [], [], []
    states = [{k: (initial, ()) for k in NAMES}]
    for n, group in enumerate(rounds, 1):
        pool, fresh, immediate, delayed, flip = group[o]
        remove = withdraw if n == 18 else None
        labels = [target(setting, n, o, x) ^ (i == flip) for i, x in enumerate(pool)]
        if remove == "exercise":
            labels[0] = None
        batches.append([(x, y) for x, y in zip(pool, labels, strict=True) if y is not None])
        code = program(feedback, None) or "L"
        candidates = continuation(core, initial, states[-1], batches, code)
        states.append(candidates)

        def answers(xs):
            return [target(setting, n, o, x) for x in xs]

        def assess(index, xs, ys):
            task = list(zip(xs, ys, strict=True))
            return {k: loss(core, head, task) for k, head in states[index].items()}

        probe = answers(fresh)
        now = [None, None] if remove == "immediate" else answers(immediate)
        late = [None, None] if remove == "delayed" else answers(delayed)
        first = {} if None in now else assess(n, immediate, now)
        later = {} if n <= 4 or None in late else assess(n-4, delayed, late)
        feedback.append(instruction(first, code))
        frames.append(dict(labels=labels, probe=probe, now=now, late=late, program=code,
                           immediate=first, delayed=later, work=work(n, states, batches, code)))
        probes.append({k: [(forecast(core, head, x)-y)**2
                           for x, y in zip(fresh, probe, strict=True)]
                       for k, head in candidates.items()})
    return frames, states, probes


def allocate(seed, o, mode, frames, log):
    """Derive all rankings from completed events, with no mutable delay queue."""
    n = len(log)+1
    errors = {k: [] for k in WIDTHS+NAMES}
    seen = {k: 0 for k in NAMES}
    for t, event in enumerate(log, 1):
        first = frames[t-1]["immediate"]
        late = frames[t+3]["delayed"] if t+4 < n and mode != "short" else {}

        def add(key, name):
            valid = [s[name] for s in (first, late) if name in s]
            if valid:
                errors[key].append((.9**(n-t-1), math.fsum(valid)/len(valid)))

        add(len(event["order"]), event["pick"])
        checked = sorted(event["order"], key=lambda k: round(event["loss"][k], 12))[:2]
        for name in checked:
            seen[name] = t
            add(name, name)

    def estimate(key):
        total = math.fsum(w for w, _ in errors[key])
        rank = (.5+math.fsum(w*y for w, y in errors[key]))/(2+total)
        if mode != "greedy":
            rank -= .06/math.sqrt(1+total)
        return round(rank, 12)

    if mode == "random":
        width = stream(f"{VERSION}:random:{seed}:{n}:{o}").choice(WIDTHS)
    elif mode in ("narrow", "middle", "broad", "full"):
        width = {"narrow": 2, "middle": 3, "broad": 6, "full": 6}[mode]
    else:
        width = min((3, 2, 6), key=estimate)
    ranked = sorted(NAMES, key=estimate)
    order = ranked[:width]
    if mode != "greedy":
        overdue = [k for k in NAMES if k not in order[:-1] and
                   (not seen[k] or n-seen[k] >= len(NAMES))]
        if overdue:
            order[-1] = min(overdue, key=seen.get)
    return order


def decisions(seed, o, mode, frames, probes):
    log = []
    for trial in probes:
        order = allocate(seed, o, mode, frames, log)
        size = 12 if mode == "full" else 24//len(order)
        errors = {k: math.fsum(trial[k][:size])/size for k in order}
        winner = min(order, key=lambda k: round(errors[k], 12))
        log.append(dict(order=order, loss=errors, pick=winner))
    return log


def marks(core, state, setting, n, o, exam):
    probabilities = [forecast(core, state, x) for x in exam]
    predictions = [p >= .5 for p in probabilities]
    answers = [target(setting, n, o, x) for x in exam]
    hits = {i for i, y in enumerate(answers) if predictions[i] == y}
    brier = math.fsum((p-y)**2 for p, y in zip(probabilities, answers, strict=True))/len(exam)
    return predictions, hits, brier


def report(mode, logs, frames, evaluate):
    flat = logs["a"]+logs["b"]
    immediate, delayed = [], []
    for o in ROLES:
        for i, event in enumerate(logs[o]):
            pick = event["pick"]
            immediate.append(frames[o][i]["immediate"][pick])
            if i+4 < len(logs[o]):
                delayed.append(frames[o][i+4]["delayed"][pick])
    counts = Counter(len(e["order"]) for e in flat)
    picked = Counter(e["pick"] for e in flat)
    result = dict(widths=[counts[k] for k in WIDTHS], picks=dict(picked),
                  now=math.fsum(immediate)/len(immediate), late=math.fsum(delayed)/len(delayed),
                  comparisons=sum(counts[k]*k*(12 if mode == "full" else 24//k) for k in WIDTHS))
    for phase, n in (("early", 16), ("mid", 24), ("after", 32)):
        a, b = [evaluate(o, n, logs[o][n-1]["pick"]) for o in ROLES]
        result[phase] = [len(a[1]), len(b[1]), len(a[1] & b[1])]
    result["brier"] = [a[2], b[2]]
    return result


def revise(seed, setting, core, initial, rounds, exam, original, baseline, stats):
    revised = {}
    for case in ("exercise", "immediate", "delayed"):
        frames, states, probes = build(setting, "a", core, initial, rounds, case)
        log = decisions(seed, "a", "adaptive", frames, probes)
        boundary = 17 if case == "exercise" else 18
        check(log[:boundary] == original[:boundary], seed, setting, case, "future feedback")
        current = marks(core, states[-1][log[-1]["pick"]], setting, 32, "a", exam)[0]
        pairs = list(zip(original, log, strict=True))
        revised[case] = dict(exact=True,
                             width=sum(len(a["order"]) != len(b["order"]) for a, b in pairs),
                             choice=sum(a["pick"] != b["pick"] for a, b in pairs),
                             changed=sum(p != q for p, q in zip(current, baseline, strict=True)))
        stats[case+"_changes"] += revised[case]["changed"]
        stats["withdrawals"] += 1
    return revised


def replay(seed, setting, journal, row, stats):
    rounds, exam = material(seed, setting)
    base, saved, events = (journal[k] for k in ("base", "states", "events"))
    core, initial = base["shared"], starting_pair(base, seed)
    check(len(saved) == 33 and set(events) == set(row["results"]) == set(MODES), "run shape")
    check(all(set(frame) == set(ROLES) for frame in saved), "state roles")
    frames, states, probes = {}, {}, {}
    for o in ROLES[::-1]:
        frames[o], states[o], probes[o] = build(setting, o, core, initial[o], rounds)
        for n, names in enumerate(states[o]):
            check(set(saved[n][o]) == set(names), o, n, "trajectory names")
            for key, state in names.items():
                entry = saved[n][o][key]
                check(entry[0] == key, o, n, key, "identity")
                validate_head(state, entry[1:], stats)
                stats["snapshots"] += 1
    compare([{o: frames[o][i] for o in ROLES} for i in range(32)], journal["frames"], "frames")

    cache = {}

    def evaluate(o, n, key):
        if (o, n, key) not in cache:
            scores = marks(core, states[o][n][key], setting, n, o, exam)
            recorded = marks(core, saved[n][o][key][1:], setting, n, o, exam)
            check(scores[0] == recorded[0], o, n, key, "individual decisions")
            cache[o, n, key] = scores
        return cache[o, n, key]

    for mode in MODES:
        logs = {o: decisions(seed, o, mode, frames[o], probes[o]) for o in ROLES}
        compare([{o: logs[o][i] for o in ROLES} for i in range(32)], events[mode], mode)
        result = report(mode, logs, frames, evaluate)
        compare(result, row["results"][mode], mode, "scores")
        stats["comparisons"] += result["comparisons"]
        stats["trajectories"] += 1
        stats["choices"] += 64
        stats["decisions"] += len(ROLES)*len(exam)
        if mode == "adaptive":
            baseline = evaluate("a", 32, logs["a"][-1]["pick"])[0]
            revised = revise(seed, setting, core, initial["a"], rounds, exam, logs["a"], baseline, stats)
            compare(revised, row["withdrawal"], "withdrawals")


def audit(folder, path):
    data = read(path)
    groups = data["groups"]
    check(data["protocol"] == VERSION and set(groups) == set(SETTINGS), "protocol")
    stats = Counter()
    for setting, rows in groups.items():
        compare(list(SEEDS), [row["seed"] for row in rows], setting, "starts")
    for i, seed in enumerate(SEEDS):
        stamp = None
        for setting in SETTINGS:
            row = groups[setting][i]
            source = folder/f"{seed}-{setting}.json"
            journal = read(source)
            check(set(journal) == {"seed", "setting", "base", "frames", "events", "states"},
                  source, "journal fields")
            compare([seed, setting], [journal["seed"], journal["setting"]], source, "context")
            if stamp is None:
                stamp = digest(journal["base"])
            check(stamp == row["base"] == digest(journal["base"]), source, "PT11A base")
            check(row["record"] == digest([journal[k] for k in ("frames", "events", "states")]),
                  source, "journal binding")
            try:
                replay(seed, setting, journal, row, stats)
            except (KeyError, ValueError, TypeError, IndexError) as exc:
                raise ValueError(f"{source}: {exc}") from exc
            check(stamp == digest(journal["base"]), source, "changed core")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
