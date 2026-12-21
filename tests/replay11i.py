"""Reconstruct PT11I from frozen PT11A bases and fresh random streams.

PYTHONPATH=src python tests/replay11i.py --journal-dir DIR --report FILE

Recorded proposals, choices, answers and private weights are comparison
targets only. The scalar head and radial recurrences come from D and H.
"""
import argparse
from collections import Counter
from functools import cache
import json
import math
from pathlib import Path

from replay11h import ROLES, digest, draw, encode, learn, starting_pair, stream
from replay_growth11h import add_and_fit, forecast, loss, validate_head


VERSION = "pt11i-v1"
COMPOSE = "pt11i7-v1"
TRIALS = {
    VERSION: (range(1201, 1217), ("stable", "split", "return", "xor", "noise"),
              ("learned", "raw", "local", "discard", "plain", "practice",
               "no_learn", "no_recall", "no_grow", "no_spawn")),
    COMPOSE: (range(1221, 1237), ("stable", "return", "xor"), ("learned", "random", "fixed")),
}


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11I replay mismatch: {where}")


def compare(expected, saved, *where):
    """Use numerical tolerance only for scalar predictions and losses."""
    if isinstance(expected, dict):
        check(isinstance(saved, dict) and expected.keys() == saved.keys(), *where, "keys")
        for key, value in expected.items():
            compare(value, saved[key], *where, key)
    elif isinstance(expected, (list, tuple)):
        check(isinstance(saved, list) and len(expected) == len(saved), *where, "length")
        for j, value in enumerate(expected):
            compare(value, saved[j], *where, j)
    elif isinstance(expected, float):
        check(type(saved) in (float, int) and abs(expected-saved) < 1.e-10, *where, expected, saved)
    else:
        check(type(expected) is type(saved) and expected == saved, *where, expected, saved)


def read(source):
    def unique(items):
        result = dict(items)
        check(len(items) == len(result), source, "duplicate key")
        return result

    return json.loads(source.read_text(encoding="utf-8"), object_pairs_hook=unique)


def rank(current, history, strength):
    """Recompute one correction at a time in chronological order."""
    def value(key):
        checks = [(.8**(len(history)-1-i), row[key]) for i, row in enumerate(history)
                  if key in row]
        weight = 4 + math.fsum(w for w, _ in checks)
        gap = math.fsum(w*(held-chosen) for w, (chosen, held) in checks)
        return round(current[key] + strength*(gap/weight), 12)

    return min(current, key=value)


def request(pool):
    exposure = [round(math.fsum(x[j]**2 for x in pool)/len(pool), 12) for j in range(3)]
    return exposure.index(min(exposure)) if min(exposure) < .12 else None


def offer(pool, axis):
    magnitudes = [round(abs(x[axis]), 12) for x in pool]
    return magnitudes.index(max(magnitudes))


def grade(core, heads, setting, n, panel, recorded=None):
    hits, brier, flags = {}, [], {}
    for o in ROLES:
        p = [forecast(core, heads[o][1:], x) for x in panel]
        truth = [target(setting, n, o, x) for x in panel]
        flags[o] = [v >= .5 for v in p]
        if recorded is not None:
            saved = [forecast(core, recorded[o][1:], x) >= .5 for x in panel]
            check(saved == flags[o], o, "individual decisions")
        hits[o] = {i for i, y in enumerate(truth) if y == flags[o][i]}
        brier.append(math.fsum((v-y)**2 for v, y in zip(p, truth, strict=True))/len(panel))
    scores = [len(hits["a"]), len(hits["b"]), len(hits["a"] & hits["b"])]
    return scores, brier, flags


def differences(xs, ys):
    return sum(a != b for a, b in zip(xs, ys, strict=True))


def material(version, seed, setting):
    menu, early, later, flips, final = (stream(f"{version}:{key}:{seed}")
                                        for key in ("menu", "probe", "later", "noise", "exam"))
    rounds, seen = [], set()
    for n in range(1, 33):
        group = {}
        for o in ROLES:
            axis = {"a": 2, "b": 1}[o] if setting == "split" else None
            pool = [draw(menu, axis) for _ in range(16)]
            tests = [draw(early), draw(early)]
            held = [draw(later), draw(later)]
            noise = flips.randrange(5) if setting == "noise" and 13 <= n <= 22 else None
            group[o] = pool, tests, held, noise
            seen.update(pool+tests+held)
        rounds.append(group)
    panel = [draw(final) for _ in range(512)]
    seen.update(panel)
    check(len(seen) == 32*2*20+512, seed, setting, "repeated scene")
    return rounds, panel


def target(setting, n, o, x):
    a, b, c, _ = x
    if setting == "xor":
        return int((a if o == "a" else c)*b > 0)
    if o == "b":
        return int(a+b > c)
    return int(5*a+3*c > 7*b) ^ (setting == "return" and 17 <= n <= 24)


def program(feedback, random):
    """Expand a prefix by one known operation, rebuilding its gains from checks."""
    gains = {}
    for row in feedback:
        if not row:
            continue
        steps = [("L", "learn"), ("G", "grow"), ("W", "wide")]
        steps.extend((k[6:], k) for k in row if k.startswith("combo:"))
        for code, key in steps:
            gains.setdefault(code, []).append(row["wait"][1]-row[key][1])
    if not gains:
        return None
    candidates = [(prefix, op) for prefix in gains if len(prefix) < 4 for op in "LGW"]
    if random is not None:
        return "".join(random.choice(candidates))
    averages = {code: math.fsum(xs)/(2+len(xs)) for code, xs in gains.items()}

    def merit(pair):
        prefix, op = pair
        times = len(gains.get(prefix+op, ()))
        return round(.5*(averages[prefix]+averages[op]) + .05/(times+1), 12)

    return "".join(max(candidates, key=merit))


def execute(core, state, batch, code):
    name, pair, units = state
    for op in code:
        if op == "L":
            pair = learn(core, pair, batch*2)
        else:
            width = {"G": .35, "W": .8}[op]
            # After a withdrawal there may be fewer distinct points than growth steps.
            occupied = {c for c, _, _ in units}
            if all(x in occupied for x, _ in batch):
                width = None
            pair, units = add_and_fit(core, (pair, units), batch, width)
    return name, pair, units


def options(version, seed, n, o, mode, core, states, batch, extra, bank, archived_error, feedback):
    name, pair, units = states[-1]
    pool = {}
    source = radius = None
    if mode != "no_learn":
        pool["learn"] = (name, learn(core, pair, batch*2), units)
    if mode == "practice":
        return pool, source, radius

    full = mode != "plain"
    if full and mode != "no_recall" and len(states) > 1:
        def score(k):
            return round(math.fsum(archived_error(k, x, y) for x, y in bank)/len(bank), 12)

        source = min(range(len(states)-1), key=score)
        pool["recall"] = states[source]

    if version == COMPOSE:
        pool["grow"] = execute(core, states[-1], batch, "G")
        pool["wide"] = execute(core, states[-1], batch, "W")
    elif mode != "no_grow":
        variants = [add_and_fit(core, (pair, units), batch, r) for r in (.35, .8)]
        errors = [round(loss(core, state, bank), 12) for state in variants]
        radius = 4+errors.index(min(errors))
        pool["grow"] = (name, *variants[radius-4])

    if full:
        if mode != "no_spawn":
            fresh = stream(f"{version}:new:{seed}:{n}:{o}")
            candidate = ([fresh.uniform(-.3, .3) for _ in range(4)]+[0.], [0.]*4)
            pool["spawn"] = (f"{o}{n}", learn(core, candidate, batch*2), ())
        key, additional = extra
        pool[key] = (name, learn(core, pair, (batch+[additional])*2), units)

    pool["wait"] = states[-1]
    if version == COMPOSE and mode != "fixed":
        rng = stream(f"{version}:random:{seed}:{n}:{o}") if mode == "random" else None
        code = program(feedback, rng)
        if code:
            pool["combo:"+code] = execute(core, states[-1], batch, code)
    return pool, source, radius


def path(version, seed, setting, o, mode, core, initial, rounds, withdraw=None):
    states = [(o+"0", initial, ())]
    peer = "a" if o == "b" else "b"
    probes, feedback, log, queue = [], [], [], []
    switches = changed = 0

    @cache
    def archived_error(i, x, y):
        return (forecast(core, states[i][1:], x)-y)**2

    for n, group in enumerate(rounds, 1):
        pool, fresh, later, flip = group[o]
        axis = None if mode == "local" else request(pool)
        other = group[peer][0]
        x5 = pool[4] if axis is None else other[offer(other, axis)]
        questions = pool[:4]+[x5]
        labels = [target(setting, n, o, x) ^ (j == flip) for j, x in enumerate(questions)]
        if n == 18 and withdraw == "exercise":
            labels[0] = None
        batch = queue+[(x, y) for x, y in zip(questions[:4], labels[:4], strict=True)
                       if y is not None]
        extra = ("extra" if axis is None else "peer", (x5, labels[-1]))
        probe = [target(setting, n, o, x) for x in fresh]
        probes.extend(zip(fresh, probe, strict=True))
        bank = probes[-8:]
        choices, source, radius = options(version, seed, n, o, mode, core, states, batch, extra,
                                          bank, archived_error, feedback)
        losses = {key: loss(core, head[1:], bank) for key, head in choices.items()}
        picked = rank(losses, feedback, int(mode != "raw"))
        changed += picked != min(losses, key=lambda k: round(losses[k], 12))

        # Keep the new checks out of both the selection bank and the current ranking.
        if n == 18 and withdraw == "feedback":
            answers, held = [None, None], {}
        else:
            answers = [target(setting, n, o, x) for x in later]
            tests = list(zip(later, answers, strict=True))
            held = {key: loss(core, head[1:], tests) for key, head in choices.items()}
        feedback.append({k: (losses[k], held[k]) for k in held})
        log.append(dict(labels=labels, probe=probe, later=answers, axis=axis, pick=picked,
                        order=list(choices), loss=losses, check=held, queued=len(queue),
                        source=source, radius=radius))
        if picked == "wait" and mode != "discard":
            queue = batch
        elif picked == "recall":
            switches += states[-1][0] != choices[picked][0]
        else:
            queue = []
        states.append(choices[picked])

    archived_error.cache_clear()
    return log, states, switches, changed


def costs(logs, states):
    """Count one operation at a time, including the unselected variants."""
    totals = Counter(peer_requests=0, selected_training_examples=0)
    for o in ROLES:
        for _, _, units in states[o]:
            totals["archive_parameters"] += 9 + 6*len(units)
        for n, event in enumerate(logs[o], 1):
            totals["peer_requests"] += event["axis"] is not None
            totals["teacher_answers"] += 9
            size = event["queued"] + 4
            training = dict(learn=2*size, spawn=2*size, grow=size, wide=size,
                            extra=2*size+2, peer=2*size+2, recall=0, wait=0)
            raw = 0
            for key in event["order"]:
                if key.startswith("combo:"):
                    code = key[6:]
                    training[key] = size*(len(code) + code.count("L"))
                copies = 1
                if key == "recall":
                    copies = n-1
                elif key == "grow" and "wide" not in event["order"]:
                    copies = 2
                raw += copies
                totals["tested_training_examples"] += copies*training[key]
            totals["selected_training_examples"] += training[event["pick"]]
            totals["raw_candidates"] += raw
            totals["discarded_candidates"] += raw-1
            totals["choice_predictions"] += raw*min(8, 2*n)
            totals["check_predictions"] += 2*len(event["order"])
    return dict(totals)


def replay(version, seed, setting, mode, base, run, row, lesson, stats):
    core = base["shared"]
    origin = starting_pair(base, seed)
    rounds, exam = lesson
    check(set(run) == {"events", "heads", "results"} and set(run["heads"]) == set(ROLES),
          "journal fields")
    check(len(run["events"]) == len(rounds) and all(set(e) == set(ROLES) for e in run["events"]),
          "paired rounds")
    states, logs, flags = {}, {}, {}
    switches = changed = 0
    for o in ROLES[::-1]:
        logs[o], states[o], count, diff = path(version, seed, setting, o, mode, core, origin[o], rounds)
        switches += count
        changed += diff
        for n, (expected, saved) in enumerate(zip(logs[o], run["events"], strict=True), 1):
            compare(expected, saved[o], o, n)
        head = run["heads"][o]
        compare(states[o][-1][0], head[0], o, "specialist")
        validate_head(states[o][-1][1:], head[1:], stats)
    flat = logs["a"]+logs["b"]
    results = dict(counts=dict(Counter(e["pick"] for e in flat)),
                   asked=sum(e["axis"] is not None for e in flat),
                   used=sum(e["queued"] for e in flat if e["pick"] not in ("wait", "recall")),
                   switches=switches, widths=[len(states[o][-1][2]) for o in ROLES],
                   changed=changed, costs=costs(logs, states))
    if version == COMPOSE:
        results["programmes"] = dict(Counter(key[6:] for e in flat for key in e["order"]
                                             if key.startswith("combo:")))
    for phase, n in (("early", 16), ("mid", 24), ("after", 32)):
        recorded = run["heads"] if n == 32 else None
        heads = {o: states[o][n] for o in ROLES}
        results[phase], results["brier"], flags = grade(core, heads, setting, n, exam, recorded)
    compare(results["after"], run["results"], "journal scores")
    compare(results, row["results"][mode], "report")
    if mode == "learned":
        revised = {}
        for case in ("exercise", "feedback"):
            log, history, _, _ = path(version, seed, setting, "a", mode, core, origin["a"], rounds, case)
            check(log[:17] == logs["a"][:17], case, "withdrawal affected earlier choices")
            if case == "feedback":
                check(log[17]["pick"] == logs["a"][17]["pick"], case, "future feedback leaked")
            amended = [forecast(core, history[-1][1:], x) >= .5 for x in exam]
            revised[case] = dict(exact=True, changed=differences(amended, flags["a"]),
                                 choice=differences([e["pick"] for e in log],
                                                    [e["pick"] for e in logs["a"]]))
            stats[f"{case}_changes"] += revised[case]["changed"]
            stats["withdrawals"] += 1
        compare(revised, row["withdrawal"], "withdrawal")
    stats["trajectories"] += 1
    stats["decisions"] += len(ROLES)*len(exam)
    stats["both"] += results["after"][2]
    stats["choices"] += len(flat)
    stats["candidate_checks"] += sum(len(e["check"]) for e in flat)
    stats.update(results["costs"])


def audit(folder, report):
    data = read(report)
    groups = data["groups"]
    version = data["protocol"]
    check(version in TRIALS, "protocol")
    seeds, settings, modes = TRIALS[version]
    check(set(groups) == set(settings), "settings")
    stats = Counter()
    for setting, rows in groups.items():
        compare(list(seeds), [r["seed"] for r in rows], setting, "starts")
    for i, seed in enumerate(seeds):
        stamp = None
        for setting in settings:
            lesson = material(version, seed, setting)
            source = folder/f"{seed}-{setting}.json"
            journal = read(source)
            check(set(journal) == {"seed", "setting", "base", "runs"}, source, "journal keys")
            compare([seed, setting], [journal["seed"], journal["setting"]], source, "context")
            base, runs = journal["base"], journal["runs"]
            row = groups[setting][i]
            check(stamp is None or stamp == digest(base), source, "changed base")
            stamp = digest(base)
            check(stamp == row["base"], source, "frozen PT11A model")
            check(set(runs) == set(row["results"]) == set(modes) and digest(runs) == row["record"],
                  source, "journal")
            for mode in modes:
                try:
                    replay(version, seed, setting, mode, base, runs[mode], row, lesson, stats)
                except (KeyError, ValueError, IndexError, TypeError) as exc:
                    raise ValueError(f"{source}/{mode}: {exc}") from exc
            check(stamp == digest(base), source, "changed core")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
