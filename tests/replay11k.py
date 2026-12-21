"""Rebuild PT11K from PT11A bases and independent streams and scalar recurrences.

PYTHONPATH=src python tests/replay11k.py --journal-dir DIR --report FILE

The journal is only a comparison target after reading its initial frozen base.
"""
import argparse
from collections import Counter
from functools import lru_cache
import math
from pathlib import Path

from replay11h import ROLES, digest, draw, encode, learn, starting_pair, stream
from replay_growth11h import add_and_fit, forecast, loss, validate_head
from replay11i import compare, read

VERSION = "pt11k-v1"
LEARNED = "pt11k6-v1"
OPEN = "pt11k7-v1"
SETTINGS = ("stable", "temporary", "lasting", "turn", "noise")
MODES = ("adaptive", "one", "four", "eight", "plain", "bold", "blind", "forced", "forget")
TRIALS = {
    VERSION: (range(1401, 1417), SETTINGS, MODES),
    LEARNED: (range(1421, 1437), SETTINGS[:-1], ("learned", "raw", "instant", "lag4", "lag8", "scalar")),
    OPEN: (range(1441, 1457), SETTINGS[:-1], ("open", "priced", "capped", "eight", "all")),
}
DELAYS = (1, 4, 8)
SIZES = (1, 2, 4, 8)
BONUSES = (0., .025, .1)


def check(ok, *where):
    if not ok:
        raise ValueError(f"PT11K replay mismatch: {where}")


def material(version, seed, setting):
    train, probe, held, noise, final = (stream(f"{version}:{key}:{seed}")
                                        for key in ("teach", "probe", "check", "noise", "exam"))
    rounds, seen = [], set()
    for n in range(1, 33):
        group = {}
        for o in ROLES:
            blocks = [[draw(r) for _ in range(k)] for r, k in ((train, 4), (probe, 4), (held, 2))]
            for block in blocks:
                seen.update(block)
            flip = noise.randrange(4) if setting == "noise" and 13 <= n <= 22 else None
            group[o] = (*blocks, flip)
        rounds.append(group)
    exam = [draw(final) for _ in range(512)]
    seen.update(exam)
    check(len(seen) == 32*2*10+512, seed, setting, "repeated scene")
    return rounds, exam


def target(setting, n, o, x):
    a, b, c, _ = x
    if o == "b":
        return int(a+b > c)
    if setting == "turn" and n > 16:
        return int(a*b > 0)
    reverse = n > 16 and (setting == "lasting" or setting == "temporary" and n <= 24)
    return int(5*a+3*c > 7*b) ^ reverse


def propose(version, seed, n, o, mode, core, state, batch):
    pair, units = state
    choices = {} if mode == "forced" else {"keep": state}
    choices["learn"] = (learn(core, pair, batch*2), units)
    choices["grow"] = add_and_fit(core, state, batch, .35)
    random = stream(f"{version}:new:{seed}:{n}:{o}")
    restart = ([random.uniform(-.3, .3) for _ in range(4)]+[0.], [0.]*4)
    choices["restart"] = (learn(core, restart, batch*2), ())
    return choices


def winner(scores, counts, bonus):
    return min(scores, key=lambda k: round(scores[k]-bonus/math.sqrt(counts[k]+1), 12))


def plan(sizes, bonuses, surprise, history, price=.001):
    weighted = [(.9**(len(history)-1-i)/(1+16*(surprise-s)**2), checks)
                for i, (s, checks) in enumerate(history)]

    def ranking(key):
        weights = math.fsum(w for w, row in weighted if key in row)
        value = math.fsum(w*row[key] for w, row in weighted if key in row)
        return round((.5+value)/(2+weights) + price*key[0], 12)

    return min(((length, bonus) for length in sizes for bonus in bonuses), key=ranking)


def expanding_plan(mode, n, surprise, history):
    sizes = {"capped": range(1, min(n, 8)+1), "eight": (min(n, 8),), "all": (n,)}
    allowed = sizes.get(mode, range(1, n+1))
    # At earlier date j every longer review could only have used all j rounds.
    expanded = [(s, {(h, b): row[min(h, j), b] for h in allowed for b in BONUSES} if row else {})
                for j, (s, row) in enumerate(history, 1)]
    return plan(allowed, BONUSES, surprise, expanded, .001 if mode == "priced" else 0.)


def suffix_losses(models, blocks, predict):
    """Score all available windows in one pass backwards over each proposal."""
    totals = {}
    for model in models:
        if model in totals:
            continue
        errors, values = [], []
        for block in reversed(blocks):
            errors.extend((predict(model, x)-y)**2 for x, y in block)
            values.append(math.fsum(errors)/len(errors))
        totals[model] = values
    return totals


def marks(core, state, setting, n, o, panel):
    guesses = [forecast(core, state, x) for x in panel]
    truth = [target(setting, n, o, x) for x in panel]
    classes = [p >= .5 for p in guesses]
    indices = {i for i, expected in enumerate(truth) if classes[i] == expected}
    score = math.fsum((p-y)**2 for p, y in zip(guesses, truth, strict=True))/len(panel)
    return classes, indices, score


def key(state):
    (head, offset), neurons = state
    return ((tuple(head), tuple(offset)), tuple((tuple(c), r, w) for c, r, w in neurons))


def caches(core, panel):
    # Cache only pure predictions at exact parameter values, never winners or labels.
    @lru_cache(maxsize=16384)
    def predict(model, x):
        return forecast(core, model, x)

    @lru_cache(maxsize=1024)
    def assess(model, setting, n, o):
        return marks(core, model, setting, n, o, panel)
    return predict, assess


def confirmed(points, answers):
    return [(x, y) for x, y in zip(points, answers, strict=True) if y is not None]


def memory(core, reference, probes, phase):
    wrong = sum((forecast(core, reference, x) >= .5) != y for x, y in probes)
    if 4*wrong >= 3*len(probes):
        return 1
    if 4*wrong <= len(probes):
        return 0
    return phase


class Evaluation:
    """Independent growing radial readout. Learn only after selection."""
    def __init__(self):
        self.centers, self.weights = [], []

    def basis(self, x):
        return [math.exp(-sum((u-v)**2 for u, v in zip(center, x, strict=True))/(2*.35**2))
                for center in self.centers]

    def score(self, x):
        return x[0] + math.fsum(w*a for w, a in zip(self.weights, self.basis(x), strict=True))

    def observe(self, x, y):
        gap = y-self.score(x)
        if round(gap, 12) and x not in self.centers:
            self.centers.append(x)
            self.weights.append(0.)
        phi = self.basis(x)
        step = gap/(2*max(1., math.fsum(v*v for v in phi)))
        self.weights = [w+step*v for w, v in zip(self.weights, phi, strict=True)]


def feedback(n, evidence, panels, predict, corrector):
    """Reconstruct expired observations by date, deriving each audit from scratch."""
    trained, audit = 0, {}
    for i in range(max(0, n-9), n):
        duration, proposals, vectors = evidence[i]

        def check_loss(k, panel):
            return math.fsum((predict(proposals[k], x)-y)**2 for x, y in panel)/len(panel)

        if i+duration == n and all(panels[i:n]):
            for k, x in vectors.items():
                target_loss = math.fsum(check_loss(k, p) for p in panels[i:n])/duration
                corrector.observe(x, target_loss)
                trained += 1
        if i+9 == n and all(panels[i:n]):
            for d in DELAYS:
                means = {k: math.fsum(check_loss(k, p) for p in panels[i:i+d])/d for k in proposals}
                best = min(proposals, key=lambda k: round(means[k], 12))
                audit[d, 0.] = check_loss(best, panels[n-1])
    return trained, audit


def descriptors(mode, scores, panel, surprise, phase, counts, n, choices, predict):
    if mode == "scalar":
        return {k: (s,) for k, s in scores.items()}

    def fresh(model):
        return math.fsum((predict(model, x)-y)**2 for x, y in panel)/len(panel)

    return {k: (s, fresh(choices[k]), surprise, float(phase), counts[k]/n,
                float(k == "keep"), float(k == "recall")) for k, s in scores.items()}


def path(version, seed, setting, mode, o, core, initial, rounds, predict, withdraw=None):
    counts, log, history, bank = Counter(), [], [], []
    states = [key((initial, ()))]
    only = {"one": 1, "four": 4, "eight": 8}
    sizes = (only[mode],) if mode in only else SIZES
    bonuses = {"plain": (0.,), "bold": (.1,)}.get(mode, BONUSES)
    corrector = Evaluation()
    maturity, evidence, panels = [], [], []
    fixed = {"raw": 1, "instant": 1, "lag4": 4, "lag8": 8}
    phase, start = 0, 1
    for n, group in enumerate(rounds, 1):
        pool, fresh, later, flip = group[o]
        remove = withdraw if n == 25 else None
        labels = [target(setting, n, o, x) ^ (j == flip) for j, x in enumerate(pool)]
        if remove == "exercise":
            labels[0] = None
        batch = confirmed(pool, labels)
        surprise = loss(core, states[-1], batch)
        grid = range(1, n+1) if version == OPEN else SIZES
        h, bonus = (expanding_plan(mode, n, surprise, history) if version == OPEN
                    else plan(sizes, bonuses, surprise, history))
        delay, features, scores = 1, {}, {}
        if version == LEARNED:
            delay = fixed[mode] if mode in fixed else plan(DELAYS, (0.,), surprise, maturity, 0.)[0]
        outputs = propose(version, seed, n, o, mode, core, states[-1], batch)
        options = {k: key(state) for k, state in outputs.items()}
        # Neither the plan nor the fresh proposals have access to probe answers.
        probe = [target(setting, n, o, x) for x in fresh]
        if remove == "probe":
            probe[0] = None
        bank.append(confirmed(fresh, probe))
        if n > 8:
            new = memory(core, states[8], bank[-1], phase)
            if new != phase:
                phase, start = new, n
        selected, losses, sources = {}, {}, {}
        if version == OPEN:
            suffixes = suffix_losses([*states, *options.values()], bank[start-1:], predict)
        picks = []
        for length in grid:
            begin = max(n-length, 0 if mode == "blind" else start-1)
            if version == OPEN and length > n-start+1:
                used = n-start+1
                selected[length] = selected[used]
                sources[length] = sources[used]
                losses[length] = losses[used]
                picks.extend(picks[-len(BONUSES):])
                continue
            panel = [example for block in bank[begin:] for example in block]

            def brier(state):
                if version == OPEN:
                    return suffixes[state][length-1]
                return math.fsum((predict(state, x)-y)**2 for x, y in panel)/len(panel)

            choices = options.copy()
            source = None
            if len(states) > 1 and mode != "forget":
                source = min(range(len(states)-1), key=lambda i: round(brier(states[i]), 12))
                choices["recall"] = states[source]
            selected[length] = choices
            sources[length] = source
            losses[length] = {k: brier(s) for k, s in choices.items()}
            scores[length] = losses[length]
            if version == LEARNED and mode != "raw":
                features[length] = descriptors(mode, losses[length], bank[-1], surprise,
                                               phase, counts, n, choices, predict)
                scores[length] = {k: corrector.score(v) for k, v in features[length].items()}
            for rate in BONUSES:
                picks.append(winner(scores[length], counts, rate))
        pick = picks[grid.index(h)*len(BONUSES)+BONUSES.index(bonus)]
        states.append(selected[h][pick])
        counts[pick] += 1

        # No independent check is available before the private update is committed.
        answers = [None, None] if remove == "check" else [target(setting, n, o, x) for x in later]
        held = confirmed(later, answers)
        test, reviews = {}, {}
        if held:
            def independent(state):
                return math.fsum((predict(state, x)-y)**2 for x, y in held)/len(held)
            test = {name: independent(state) for name, state in selected[h].items()}
            pairs = [(size, rate) for size in grid for rate in BONUSES]
            for pair, name in zip(pairs, picks, strict=True):
                reviews[pair] = independent(selected[pair[0]][name])
        history.append((surprise, reviews))
        log.append(dict(labels=labels, probe=probe, check=answers, surprise=surprise, phase=phase,
                        start=start, h=h, bonus=bonus, pick=pick, source=sources[h], loss=losses[h],
                        test=test, winners=picks, feedback=list(reviews.values())))
        if version == LEARNED:
            trained, audit = 0, {}
            if mode != "raw":
                evidence.append((delay, selected[h], features[h]))
                panels.append(held)
                trained, audit = feedback(n, evidence, panels, predict, corrector)
                if n >= 9:
                    maturity.append((log[n-9]["surprise"], audit))
            log[-1].update(delay=delay, scores=scores[h], centers=len(corrector.centers),
                           trained=trained, audit=list(audit.values()))
    return log, states


def report(mode, logs, states, setting, assess, version=VERSION):
    flat = logs["a"]+logs["b"]
    checked = sum(4*min(e["h"], n if mode == "blind" else n+1-e["start"])
                  for o in ROLES for n, e in enumerate(logs[o], 1))
    sizes = range(1, 33) if version == OPEN else SIZES
    result = dict(sizes=[sum(e["h"] == k for e in flat) for k in sizes],
                  bonuses=[sum(e["bonus"] == k for e in flat) for k in BONUSES],
                  picks=dict(Counter(e["pick"] for e in flat)), checked=checked,
                  now=math.fsum(e["test"][e["pick"]] for e in flat)/len(flat))
    for phase, n in (("early", 16), ("mid", 24), ("first", 25), ("later", 28), ("after", 32)):
        a, b = [assess(states[o][n], setting, n, o) for o in ROLES]
        result[phase] = [len(a[1]), len(b[1]), len(a[1] & b[1])]
    result["brier"] = [a[2], b[2]]
    if version == OPEN:
        result["beyond"] = sum(min(e["h"], n+1-e["start"]) > 8
                               for o in ROLES for n, e in enumerate(logs[o], 1))
    if "delay" in flat[0]:
        changed = 0
        for o in ROLES:
            counts = Counter()
            for row in logs[o]:
                changed += winner(row["loss"], counts, row["bonus"]) != row["pick"]
                counts[row["pick"]] += 1
        result.update(delays=[sum(e["delay"] == d for e in flat) for d in DELAYS],
                      centers=[logs[o][-1]["centers"] for o in ROLES],
                      trained=sum(e["trained"] for e in flat), changed=changed)
    return result


def revise(version, seed, setting, mode, core, initial, rounds, predict, assess, original, baseline, stats):
    revised = {}
    for case in ("exercise", "probe", "check"):
        log, states = path(version, seed, setting, mode, "a", core, initial, rounds, predict, case)
        check(log[:24] == original[:24], case, "changed earlier rounds")
        if case == "check":
            check(original[24]["pick"] == log[24]["pick"], case, "feedback leak")
        updated = assess(states[-1], setting, 32, "a")[0]
        pairs = list(zip(original, log, strict=True))
        revised[case] = dict(exact=True, size=sum(a["h"] != b["h"] for a, b in pairs),
                             bonus=sum(a["bonus"] != b["bonus"] for a, b in pairs),
                             choice=sum(a["pick"] != b["pick"] for a, b in pairs),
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
    result = report(mode, logs, states, setting, assess, version)
    compare(result, row["results"][mode], mode, "scores")
    if mode == TRIALS[version][2][0]:
        baseline = assess(states["a"][-1], setting, 32, "a")[0]
        revised = revise(version, seed, setting, mode, core, initial["a"], rounds,
                         predict, assess, logs["a"], baseline, stats)
        compare(revised, row["withdrawal"], mode, "withdrawals")
    stats["trajectories"] += 1
    stats["choices"] += len(events)*len(ROLES)
    stats["decisions"] += len(ROLES)*len(flags)
    stats["checked"] += result["checked"]


def shared_prefix(runs):
    # Both heads are indistinguishable before round 25. B never changes task.
    return encode({m: (r["events"][:24], r["states"][:25], [e["b"] for e in r["events"][24:]],
                       [s["b"] for s in r["states"][25:]]) for m, r in runs.items()})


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
