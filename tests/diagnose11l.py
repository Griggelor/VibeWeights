"""Audit PT11L choices on frozen candidates, including the rejected advice.

Immediate checks concern the current pair. The mature outcome for round t
is recorded in round t+2 and includes all three pairs. Neither measurement
stands in for a counterfactual training trajectory.
"""
import argparse
from math import fsum
from pathlib import Path

from diagnose11k import examine, paired
from replay11i import read
from replay11k import confirmed, key, propose, target
from replay11l import ACTIVE, INVENT, SCALE, ROLES, TRIALS, check, digest, encode, material
from replay_growth11h import forecast


def measure(row, name, reference, now, later):
    """Update chosen, different, better/worse now, mature, better/worse mature."""
    gap = round(now[name]-now[reference], 12)
    row[0] += 1
    row[1] += name != reference
    row[2] += gap < 0
    row[3] += gap > 0
    if later:
        gap = round(later[name]-later[reference], 12)
        row[4] += 1
        row[5] += gap < 0
        row[6] += gap > 0


def rejected(row, event, later):
    """Count advice by identity, and decisions with a missed opportunity once."""
    missed = False
    pick = event["pick"]
    for advisor, candidate in event["advice"].items():
        if advisor == event["advisor"]:
            continue
        gap = round(later[candidate]-later[pick], 12)
        row[0] += 1
        row[1] += candidate != pick
        row[2] += gap < 0
        row[3] += gap > 0
        missed |= gap < 0
    row[4] += missed


def override(row, event, later):
    """Assess departures from the direct panel winner on the same frozen state."""
    loss, pick = event["loss"], event["pick"]
    direct = event["advice"]["raw"]
    if "recall" in loss and round(loss["recall"], 12) < round(loss[direct], 12):
        direct = "recall"
    if direct != pick:
        gap = round(later[pick]-later[direct], 12)
        row[0] += 1
        row[1] += gap < 0
        row[2] += gap > 0
        if pick == "recall":
            row[3] += 1
            row[4] += gap < 0
            row[5] += gap > 0


def scale_effect(row, event, later):
    """Keep proposals and prior feedback fixed, varying only the current slope."""
    advice, loss, corrections = event["advice"], event["loss"], event["adjust"]
    names = [name for name in ("raw", "memory", "judge") if name in advice]

    def advisor(slope):
        return min(names, key=lambda m: round(loss[advice[m]]+slope*corrections[m], 12))

    slope = event["scale"]
    check(advisor(slope) == event["advisor"], "wrong scaled rank")
    bounded = advice[advisor(min(1., max(0., slope)))]
    if bounded != event["pick"]:
        row[0] += 1
        if later:
            gap = round(later[event["pick"]]-later[bounded], 12)
            row[1] += 1
            row[2] += gap < 0
            row[3] += gap > 0


def variety(log):
    """Compare versions per head on a common suffix, ignoring unavailable models."""
    weights = [tuple(round(x, 12) for x in e["version"]) for e in log if e["version"]]
    available = [k for k in log[24]["advice"] if k.startswith("v")]
    paths = {tuple(e["advice"][k] for e in log[24:]) for k in available}
    check(len(weights) == 30 and len(available) == 22, "version timing")
    return [len(weights), len(set(weights)), len(available), len(paths)]


def loss_streak(log, t, advisor):
    """Would Lock eliminate this method on the same history before choice t?"""
    if t < 5:
        return False
    for i in range(t-5, t-2):
        advice, scores = log[i]["advice"], log[i+2]["outcome"]
        if advisor not in advice or not scores:
            return False
        if round(scores[advice[advisor]]-scores[advice["raw"]], 12) <= 0:
            return False
    return True


def decisions(events, version):
    selected = {k: [0]*7 for k in ("memory", "judge", "new")}
    declined, returns, recovery, novel, variety_counts = [0]*5, [0]*7, [0]*7, [0]*7, [0]*4
    overrides, scaled = [0]*6, [0]*4
    for o in ROLES:
        log = [group[o] for group in events]
        previous, blocked = {}, set()
        if version == INVENT:
            counts = variety(log)
            variety_counts = [a+b for a, b in zip(variety_counts, counts, strict=True)]
        for t, e in enumerate(log):
            advice, advisor, pick = e["advice"], e["advisor"], e["pick"]
            raw, now = advice["raw"], e["test"]
            check(advice[advisor] == pick and set(advice.values()) <= now.keys(),
                  t, o, "recommendation mismatch")
            later = log[t+2]["outcome"] if t+2 < len(log) else {}
            if t+2 < len(log):
                check(later.keys() == now.keys(), t, o, "wrong source candidates")
                errors = log[t+2]["errors"]
                check(errors.keys() == advice.keys() and
                      all(abs(errors[k]-(later[c]-e["loss"][c])) < 1.e-10
                          for k, c in advice.items()), t, o, "wrong delayed credit")
                rejected(declined, e, later)
                override(overrides, e, later)
            if version == SCALE:
                scale_effect(scaled, e, later)
            blocked.update(k for k in advice if k not in blocked and loss_streak(log, t, k))
            if advisor != "raw":
                group = "new" if advisor.startswith("v") else advisor
                measure(selected[group], pick, raw, now, later)
                if advisor in previous and previous[advisor] < t-1:
                    measure(returns, pick, raw, now, later)
                if advisor in blocked:
                    measure(recovery, pick, raw, now, later)
                if group == "new" and all(pick != advice[k] for k in ("raw", "memory", "judge")):
                    measure(novel, pick, raw, now, later)
            previous[advisor] = t
    summary = dict(selected=selected, declined=declined, returns=[returns[0], *returns[4:]],
                   recovery=[recovery[0], *recovery[4:]], override=overrides)
    if version == INVENT:
        summary["invention"] = [*variety_counts, novel[0], *novel[4:]]
    if version == SCALE:
        summary["scale_effect"] = scaled
    return summary


def proposals(base, run, version, seed, setting, mode, n, o, teach):
    labels = [target(setting, n, o, x) for x in teach]
    state = key(run["states"][n-1][o][1:])
    return propose(version, seed, n, o, mode, base["shared"], state, confirmed(teach, labels))


def distinct(base, run, seed, setting, rounds):
    """Different candidate names can point to the exact same private model."""
    events, counts = run["events"], [0]*7
    for t, frame in enumerate(events):
        for o, e in frame.items():
            if not e["advisor"].startswith("v"):
                continue
            advice, pick = e["advice"], e["pick"]
            original = {advice[k] for k in ("raw", "memory", "judge")}
            if pick in original:
                continue
            models = proposals(base, run, INVENT, seed, setting, "invent", t+1, o, rounds[t][o][0])
            models["recall"] = run["states"][e["source"]][o][1:]
            if key(models[pick]) not in {key(models[k]) for k in original}:
                later = events[t+2][o]["outcome"] if t+2 < len(events) else {}
                measure(counts, pick, advice["raw"], e["test"], later)
    return [counts[0], *counts[4:]]


def flags(run):
    return [sum(e[o]["phase"] == 1 for e in run["events"][start:start+8])
            for o in ("a", "b") for start in (8, 16, 24)]


def variance(base, run, seed, setting, rounds, mode):
    """Rebuild the four proposals before current probes, paid labels or recall."""
    core = base["shared"]
    pool, paid = [], []
    for n, (group, frame) in enumerate(zip(rounds, run["events"], strict=True), 1):
        for o in ROLES:
            teach, _, _, questions = group[o]
            choices = proposals(base, run, ACTIVE, seed, setting, mode, n, o, teach)
            check(len(choices) == 4 and len(questions) == 12, mode, "question coverage")
            values = []
            for x in questions:
                predictions = [forecast(core, s, x) for s in choices.values()]
                mean = fsum(predictions)/len(predictions)
                values.append(fsum((p-mean)**2 for p in predictions)/len(predictions))
            indices = frame[o]["query"]
            expected = ([0, 1] if mode == "random" else
                        sorted(range(len(values)), key=lambda i: round(values[i], 12),
                               reverse=mode == "active")[:2])
            check(indices == expected and frame[o]["extra"] ==
                  [target(setting, n, o, questions[i]) for i in indices], mode, n, o, "query")
            pool.extend(values)
            paid.extend(values[i] for i in indices)
    return [fsum(pool)/len(pool), fsum(paid)/len(paid)]


def diagnose(source, version, setting, row, modes):
    seed, primary = row["seed"], modes[0]
    journal = read(source)
    base, runs = journal["base"], journal["runs"]
    check((journal["seed"], journal["setting"]) == (seed, setting), source, "context")
    check(digest(base) == row["base"] and digest(runs) == row["record"], source, "binding")
    check(set(runs) == set(row["results"]) == set(modes), source, "missing strategy")
    for mode, run in runs.items():
        check(len(run["events"]) == 32 and len(run["states"]) == 33 and
              all(set(frame) == set(ROLES) for frame in run["events"]+run["states"]),
              source, mode, "missing rounds")
    rounds, panel = material(version, seed, setting)
    flips = examine(base, runs, setting, panel, row["results"], primary)
    item = dict(seed=seed, flips=flips, **decisions(runs[primary]["events"], version))
    counts = row["results"][primary]["advisors"]
    check(all(values[0] == counts.get(k, 0) for k, values in item["selected"].items()),
          source, "advisor totals")
    if version == ACTIVE:
        item["variance"] = {m: variance(base, runs[m], seed, setting, rounds, m)
                            for m in ("active", "random", "quiet")}
        item["flags"] = {m: flags(runs[m]) for m in modes}
    if version == INVENT:
        item["distinct"] = distinct(base, runs[primary], seed, setting, rounds)
    return item, runs


def audit(folder, report):
    data = read(report)
    version = data["protocol"]
    check(version in TRIALS, "protocol")
    seeds, settings, modes = TRIALS[version]
    check(set(data["groups"]) == set(settings), "settings")
    groups = {s: [] for s in settings}
    for rows in data["groups"].values():
        check([r["seed"] for r in rows] == list(seeds), "starts")
    for i, seed in enumerate(seeds):
        stamp = data["groups"]["stable"][i]["base"]
        linked = {}
        for setting in settings:
            row = data["groups"][setting][i]
            check(row["base"] == stamp, seed, "changed base")
            source = folder/f"{seed}-{setting}.json"
            summary, runs = diagnose(source, version, setting, row, modes)
            groups[setting].append(summary)
            if setting in ("temporary", "lasting"):
                linked[setting] = runs
        paired(linked["temporary"], linked["lasting"], seed)
    return dict(protocol=version, groups=groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    print(encode(audit(args.journal_dir, args.report)))
