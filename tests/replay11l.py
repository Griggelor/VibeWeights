"""Recompute PT11L choices from frozen PT11A models and independent streams.

PYTHONPATH=src python tests/replay11l.py --journal-dir DIR --report FILE

Only the initial model is taken as input from the journal. All learned states,
proposals, answers, recommendations and delayed credit are comparison targets.
"""
import argparse
from collections import Counter
from itertools import combinations
import math
from pathlib import Path

from replay11h import ROLES, digest, draw, encode, starting_pair, stream
from replay_growth11h import loss, validate_head
from replay11i import compare, read
from replay11k import (Evaluation, caches, confirmed, descriptors, key, memory,
                       material as classroom, propose, shared_prefix, target)

VERSION = "pt11l-v1"
ACTIVE = "pt11l5-v1"
INVENT = "pt11l6-v1"
SCALE = "pt11l7-v1"
SETTINGS = ("stable", "temporary", "lasting", "turn")
MODES = ("trust", "flat", "forget", "off", "only", "accepted", "lock", "instant", "direct")
TRIALS = {
    VERSION: (range(1501, 1517), SETTINGS, MODES),
    ACTIVE: (range(1521, 1537), SETTINGS, ("active", "random", "none", "quiet")),
    INVENT: (range(1541, 1557), SETTINGS, ("invent", "latest", "fixed", "alone")),
    SCALE: (range(1561, 1577), SETTINGS, ("scale", "bounded", "trust", "direct")),
}


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11L replay mismatch: {where}")


class Contrasts:
    """Each pair contributes one row to ridge regression on preference gaps."""

    def __init__(self, width):
        self.augmented = [[float(i == j) for j in range(width)]+[float(i == 0)]
                          for i in range(width)]

    def learn(self, vectors, outcomes):
        if not outcomes:
            return
        for a, b in combinations(vectors, 2):
            diff = [u-v for u, v in zip(vectors[a], vectors[b], strict=True)]
            rhs = diff+[outcomes[a]-outcomes[b]]
            for d, row in zip(diff, self.augmented, strict=True):
                for i, val in enumerate(rhs):
                    row[i] += d*val

    def solve(self):
        # Gauss-Jordan with partial pivoting on the accumulated system.
        rows = [r[:] for r in self.augmented]
        for j in range(len(rows)):
            pivot = max(range(j, len(rows)), key=lambda i: abs(rows[i][j]))
            rows[j], rows[pivot] = rows[pivot], rows[j]
            rows[j] = [value / rows[j][j] for value in rows[j]]
            for i, row in enumerate(rows):
                if i != j:
                    rows[i] = [x-row[j]*v for x, v in zip(row, rows[j], strict=True)]
        return tuple(row[-1] for row in rows)


def calibration(context, past, names):
    evidence = []
    for n, (prior, errors) in enumerate(past):
        d = math.fsum((x-y)**2 for x, y in zip(prior, context, strict=True))
        w = .95**(len(past)-1-n)/(1+16*d)
        evidence.append((w, errors))

    def correction(name):
        used = [(w, row[name]) for w, row in evidence if name in row]
        return math.fsum(w*v for w, v in used)/(2+math.fsum(w for w, _ in used))
    return {name: correction(name) for name in names}


def disagreement(states, x, predict):
    # Var = sum of all unordered squared pairwise differences / population².
    forecasts = [predict(s, x) for s in states]
    return math.fsum((u-v)**2 for u, v in combinations(forecasts, 2))/len(forecasts)**2


def material(version, seed, setting):
    rounds, exam = classroom(version, seed, setting)
    rng = stream(f"{version}:extra:{seed}")
    seen = set(exam)
    for group in rounds:
        for o in ROLES:
            teach, probe, held, _ = group[o]
            optional = [draw(rng) for _ in range(12)] if version == ACTIVE else []
            for x in teach+probe+held+optional:
                check(x not in seen, seed, setting, "repeated scene")
                seen.add(x)
            group[o] = teach, probe, held, optional
    return rounds, exam


def questions(mode, pool, options, predict):
    if mode == "random":
        return [0, 1]
    if mode not in ("active", "quiet"):
        return []
    ranking = [round(disagreement(options.values(), x, predict), 12) for x in pool]
    return sorted(range(len(pool)), key=ranking.__getitem__, reverse=mode == "active")[:2]


def project(vector):
    whole, latest, surprise, phase, frequency, keep, recall = vector
    return whole, latest, surprise*whole, phase*latest, frequency, keep, recall


def multiplier(mode, context, log, history):
    if mode == "direct":
        return 0.
    if mode not in ("scale", "bounded"):
        return 1.
    # An error only teaches the slope against the correction that was available
    # at source time. Neither today's correction nor today's answer enters it.
    xy, xx = [], [.01]
    for age, (prior, errors) in enumerate(reversed(history)):
        predicted = log[len(history)-1-age]["adjust"]
        distance = math.fsum((x-y)**2 for x, y in zip(context, prior, strict=True))
        weight = .95**age/(1+16*distance)
        for name in errors:
            if name != "raw":
                gap = predicted[name]-predicted["raw"]
                xy.append(weight*gap*(errors[name]-errors["raw"]))
                xx.append(weight*gap*gap)
    slope = math.fsum(xy)/math.fsum(xx)
    return min(1., max(0., slope)) if mode == "bounded" else slope


def select(mode, advice, losses, adjust, banned, weights, slope):
    available = list(advice)
    if mode == "only":
        available = ["judge"]
    elif mode == "alone":
        available = [next(reversed(weights), "raw")]
    elif mode == "lock":
        available = [name for name in available if name not in banned]
    elif mode in ("fixed", "latest"):
        available = [name for name in available if name not in weights]
        if mode == "latest" and weights:
            available.append(next(reversed(weights)))
    elif mode in ("direct", "off"):
        available.remove("judge")

    def rank(name):
        delta = adjust["raw" if mode == "flat" and name == "memory" else name]
        return round(losses[advice[name]] + slope*delta, 12)
    return min(available, key=rank)


def path(version, seed, setting, mode, o, core, initial, rounds, predict, withdraw=None):
    counts, log, panel = Counter(), [], []
    seen_errors = {}
    states = [key((initial, ()))]
    phase, start = 0, 1
    corrector = Evaluation()
    ridge = Contrasts(7)
    weights, history, panels, frozen = {}, [], [], []
    banned = set()
    delay = 1 if mode == "instant" else 3
    for n, group in enumerate(rounds, 1):
        pool, fresh, later, optional = group[o]
        remove = withdraw if n == 25 else None

        def reveal(points, kind):
            return [None if kind == remove and j == 0 else target(setting, n, o, x)
                    for j, x in enumerate(points)]

        labels = reveal(pool, "exercise")
        batch = confirmed(pool, labels)
        surprise = loss(core, states[-1], batch)
        proposals = propose(version, seed, n, o, mode, core, states[-1], batch)
        options = {k: key(state) for k, state in proposals.items()}
        query = questions(mode, optional, options, predict)
        requested = [optional[i] for i in query]
        probe, extra = reveal(fresh, "probe"), reveal(requested, "extra")
        block = confirmed(fresh+requested, probe+extra)
        if n > 8:
            new = memory(core, states[8], block, phase)
            if new != phase:
                phase, start = new, n
                panel.clear()
                seen_errors.clear()
        panel.extend(block)

        def brier(model):
            # One timeline per immutable model within the current section.
            errors = seen_errors.setdefault(model, [])
            errors.extend((predict(model, x)-y)**2 for x, y in panel[len(errors):])
            return math.fsum(errors)/len(panel)

        source = None
        if n > 1 and mode != "forget":
            source = min(range(n-1), key=lambda i: round(brier(states[i]), 12))
            options["recall"] = states[source]
        losses = {name: brier(model) for name, model in options.items()}
        vectors = descriptors(mode, losses, block, surprise, phase, counts, n, options, predict)
        scores = {k: corrector.score(v) for k, v in vectors.items()}
        context = (surprise, float(phase), losses["keep"], vectors["keep"][1])
        advice = {"raw": min(proposals, key=lambda k: round(losses[k], 12))}
        if "recall" in options:
            advice["memory"] = "recall"
        advice["judge"] = min(scores, key=lambda k: round(scores[k], 12))
        for name, coeff in weights.items():
            advice[name] = min(vectors, key=lambda k: round(math.fsum(
                x*y for x, y in zip(project(vectors[k]), coeff, strict=True)), 12))
        adjust = calibration(context, history, advice)
        slope = multiplier(mode, context, log, history)
        advisor = select(mode, advice, losses, adjust, banned, weights, slope)
        pick = advice[advisor]
        counts[pick] += 1
        states.append(options[pick])

        # Independent check pairs are opened only after the current choice is made.
        answers = [None, None] if remove == "check" else [target(setting, n, o, x) for x in later]
        panels.append(confirmed(later, answers))
        frozen.append(options)

        def evaluate(models, cases):
            if not all(cases):
                return {}
            joined = [example for subset in cases for example in subset]
            return {k: math.fsum((predict(model, x)-y)**2 for x, y in joined)/len(joined)
                    for k, model in models.items()}

        test = evaluate(options, panels[-1:])
        event = dict(labels=labels, probe=probe, query=query, extra=extra, check=answers,
                     surprise=surprise, phase=phase, start=start, source=source, loss=losses,
                     features=vectors, scores=scores, advice=advice, context=context, adjust=adjust,
                     advisor=advisor, pick=pick, test=test, outcome={}, errors={}, version=[])
        if version == SCALE:
            event["scale"] = slope
        log.append(event)
        if n >= delay:
            prior = log[-delay]
            measured = evaluate(frozen[-delay], panels[-delay:])
            errors = {}
            if measured:
                for name, k in prior["advice"].items():
                    if mode != "accepted" or name == prior["advisor"]:
                        errors[name] = measured[k]-prior["loss"][k]
                for k, vector in prior["features"].items():
                    corrector.observe(vector, measured[k])
                if version == INVENT:
                    ridge.learn({k: project(v) for k, v in prior["features"].items()}, measured)
                    event["version"] = ridge.solve()
                    weights[f"v{len(weights)+1}"] = event["version"]
            history.append((prior["context"], errors))
            event.update(outcome=measured, errors=errors)
            if mode == "lock" and len(history) >= 3:
                # Infer exclusions from the last three matured rounds afresh.
                recent = list(zip(log[n-delay-2:n-delay+1], log[-3:], strict=True))
                for name in prior["advice"]:
                    if all(e["outcome"] and name in src["advice"] and
                           round(e["outcome"][src["advice"][name]] -
                                 e["outcome"][src["advice"]["raw"]], 12) > 0
                           for src, e in recent):
                        banned.add(name)
        event["centers"] = len(corrector.centers)
    return log, states


def report(logs, states, setting, assess):
    flat = logs["a"]+logs["b"]
    advisors = Counter("new" if e["advisor"].startswith("v") else e["advisor"] for e in flat)
    result = dict(advisors=dict(advisors), picks=dict(Counter(e["pick"] for e in flat)),
                  asked=sum(len(e["query"]) for e in flat),
                  matured=sum(bool(e["outcome"]) for e in flat),
                  versions=[sum(bool(e["version"]) for e in logs[o]) for o in ROLES],
                  now=math.fsum(e["test"][e["pick"]] for e in flat)/len(flat))
    if "scale" in flat[0]:
        result["outside"] = [sum(e["scale"] < 0 for e in flat), sum(e["scale"] > 1 for e in flat)]
    for phase, n in (("early", 16), ("mid", 24), ("first", 25), ("later", 28), ("after", 32)):
        a, b = [assess(states[o][n], setting, n, o) for o in ROLES]
        result[phase] = [len(a[1]), len(b[1]), len(a[1] & b[1])]
    result["brier"] = [a[2], b[2]]
    return result


def revise(version, seed, setting, mode, core, initial, rounds, predict, assess, original, baseline, stats):
    revised = {}
    cases = ["exercise", "probe", "check"]
    if version == ACTIVE:
        cases.append("extra")
    for case in cases:
        log, states = path(version, seed, setting, mode, "a", core, initial, rounds, predict, case)
        check(log[:24] == original[:24], case, "changed earlier rounds")
        if case == "check":
            for k in ("pick", "advisor", "advice", "scores", "adjust"):
                check(original[24][k] == log[24][k], case, k, "feedback leak")
        if case in ("probe", "extra"):
            check(original[24]["query"] == log[24]["query"], case, "future question")
        updated = assess(states[-1], setting, 32, "a")[0]
        pairs = list(zip(original, log, strict=True))
        revised[case] = dict(exact=True, choice=sum(a["pick"] != b["pick"] for a, b in pairs),
                             advice=sum(a["advisor"] != b["advisor"] for a, b in pairs),
                             changed=sum(u != v for u, v in zip(updated, baseline, strict=True)))
        stats[case+"_changes"] += revised[case]["changed"]
        stats["withdrawals"] += 1
    return revised


def replay(version, seed, setting, mode, base, run, row, rounds, predict, assess, stats):
    check(set(run) == {"events", "states"} and len(run["states"]) == 33, mode, "run shape")
    check(all(set(frame) == set(ROLES) for frame in run["states"]), mode, "roles")
    core, initial = base["shared"], starting_pair(base, seed)
    logs, states = {}, {}
    for o in ROLES[::-1]:
        logs[o], states[o] = path(version, seed, setting, mode, o, core, initial[o], rounds, predict)
        for t, state in enumerate(states[o]):
            saved = run["states"][t][o]
            check(saved[0] == o, o, t, "wrong private owner")
            validate_head(state, saved[1:], stats)
            stats["snapshots"] += 1
        flags = assess(states[o][-1], setting, 32, o)[0]
        check(flags == assess(key(saved[1:]), setting, 32, o)[0], o, "individual decisions")
    events = [{o: logs[o][i] for o in ROLES} for i in range(32)]
    compare(events, run["events"], mode, "events")
    result = report(logs, states, setting, assess)
    compare(result, row["results"][mode], mode, "scores")
    if mode == TRIALS[version][2][0]:
        baseline = assess(states["a"][-1], setting, 32, "a")[0]
        revised = revise(version, seed, setting, mode, core, initial["a"], rounds,
                         predict, assess, logs["a"], baseline, stats)
        compare(revised, row["withdrawal"], mode, "withdrawals")
    stats["trajectories"] += 1
    stats["choices"] += len(events)*len(ROLES)
    stats["decisions"] += len(ROLES)*len(flags)
    stats["asked"] += result["asked"]
    stats["matured"] += result["matured"]
    stats["versions"] += sum(result["versions"])


def audit(folder, source):
    data = read(source)
    check(set(data) == {"protocol", "parent", "groups", "decision"}, source, "report fields")
    version, groups = data["protocol"], data["groups"]
    check(version in TRIALS, "protocol")
    stats = Counter()
    seeds, settings, modes = TRIALS[version]
    check(set(groups) == set(settings), "settings")
    for setting, rows in groups.items():
        compare(list(seeds), [row["seed"] for row in rows], setting, "starts")
    for i, seed in enumerate(seeds):
        stamp = None
        for setting in settings:
            row = groups[setting][i]
            file = folder/f"{seed}-{setting}.json"
            check(set(row) == {"seed", "base", "record", "results", "withdrawal"}, file, "result fields")
            journal = read(file)
            check(set(journal) == {"seed", "setting", "base", "runs"}, file, "journal fields")
            compare([seed, setting], [journal["seed"], journal["setting"]], file, "context")
            base, runs = journal["base"], journal["runs"]
            rounds, exam = material(version, seed, setting)
            if stamp is None:
                stamp = digest(base)
                predict, assess = caches(base["shared"], exam)
            check(stamp == row["base"] == digest(base), file, "PT11A base")
            check(set(runs) == set(row["results"]) == set(modes) and digest(runs) == row["record"],
                  file, "journal binding")
            if setting == "temporary":
                common = shared_prefix(runs)
            if setting == "lasting":
                check(common == shared_prefix(runs), file, "future leak or cross-head change")
            for mode in modes:
                try:
                    replay(version, seed, setting, mode, base, runs[mode], row,
                           rounds, predict, assess, stats)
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
