"""PT11A. Synthetic closed-language preschool, paired evaluation only."""
import argparse
from collections import Counter
from dataclasses import asdict
from itertools import permutations
import json
from pathlib import Path
import tempfile

from preschool_course11 import freeze, VERSION
from trial_gate10 import run as readiness
from trial_rates07 import examples, rng
from trial_remedy10 import SEEDS
from trial_school10 import probability
from vibeweights.preschool11 import Answer, Witness, admit, predict, read
from vibeweights.readiness10 import (Evidence, Invalid, ROLES, TOKENS, matching,
                                     parse_demo)
from vibeweights.school10 import digest, encode, require

ROOT = Path(__file__).resolve().parents[1]
DELTAS = {"plus": (1, 0), "minus": (-1, 0), "transfer": (-1, 1)}
WORLDS = tuple(permutations(ROLES))
STAGES = ("taught", "spaced24", "spaced96", "fresh")
CONTROLS = ("nearest", "local", "global")
N = 32 * len(WORLDS)


def demo(word, role):
    a, b = DELTAS[role]
    return (f"Vorher: Lila 3, Rosa 4, Blau 5. Ereignis: Lila {word} Rosa. "
            f"Nachher: Rosa {4+b}, Blau 5, Lila {3+a}.")


def lesson(i, roles):
    world = f"room-{i}"
    empty = Evidence(world)
    def teach(book, j, reported):
        observation = demo(TOKENS[j], roles[j])
        reports = tuple(Witness(s, world, j+1, reported) for s in ("left", "right"))
        return admit(book, f"lesson-{j}", j+1, observation, reports)

    first = teach(empty, 0, demo(TOKENS[0], roles[0]))
    forged = demo(TOKENS[1], roles[2])
    try:
        teach(first, 1, forged)
    except Invalid as exc:
        require(str(exc) == "unverified demonstration", "wrong refusal")
    else:
        raise AssertionError("shared false report accepted")
    unsafe = first.teach(world, "lesson-1", forged)
    second = demo(TOKENS[1], roles[1])
    taught = teach(first, 1, second)
    reload = Evidence.loads(taught.dumps(), world, taught.records)
    withdrawn = reload.withdraw("lesson-1")
    retaught = teach(withdrawn, 1, second)
    require(taught == reload == retaught and first == withdrawn, "language restart")
    return dict(empty=empty, taught=taught, reloaded=reload, withdrawn=withdrawn,
                retaught=retaught, unsafe=unsafe)


def word_heads(book):
    """Three linear outputs, one-hot verb input, squared-error SGD, no bias."""
    weights = {word: dict.fromkeys(ROLES, 0.) for word in TOKENS}
    for _ in range(32):
        for _, text in book.records:
            before, (a, word, b), after = parse_demo(text)
            for role, delta in DELTAS.items():
                target = int(delta == (after[a]-before[a], after[b]-before[b]))
                weights[word][role] += .2*(target-weights[word][role])
    local = {w:max(row, key=row.get) for w,row in weights.items()}
    candidates = [dict(zip(TOKENS, roles)) for roles in WORLDS]
    best = max(candidates, key=lambda h: sum(row[h[w]] for w,row in weights.items()))
    return local, best


def panel(seed, fresh):
    """No parser or learner calls. The reference keeps physical array positions."""
    r = rng(VERSION, "exam", seed, fresh)
    names = ("Fink", "Igel", "Luchs", "Uhu") if fresh else ("Mohn", "Klee", "Rose", "Lilie")
    for pair in range(16):
        initial = [r.randint(6, 9) for _ in range(3)]
        labels = list(names[:3])
        r.shuffle(labels)
        original = labels[0]
        order = [0, 1, 2]
        r.shuffle(order)
        inventory = ", ".join(f"{labels[j]} {initial[j]}" for j in order)
        lines = [f"Anfang: {inventory}", f"{original} liegt unter dem Tuch"]
        actions = []

        def event(a, b, gated=False):
            word = (pair % 3) if gated else r.randrange(3)
            actions.append((a, b, word, gated))
            prefix = "Schalter {}: " if gated else ""
            lines.append(f"{prefix}{labels[a]} {TOKENS[word]} {labels[b]}")

        event(1, 0)
        lines.append(f"{original} heißt jetzt {names[3]}")
        labels[0] = names[3]
        if fresh:
            event(0, 2)
            lines.append(f"{labels[0]} und {labels[2]} tauschen Schilder")
            labels[0], labels[2] = labels[2], labels[0]
            event(2, 1)
        event(0, 1, True)
        event(2, 0)
        lines.append(f"Wie hieß {labels[0]} zuerst? Wie viele Kugeln enthält {labels[0]}? "
                     f"Enthält {labels[0]} mehr Kugeln als {labels[1]}?")
        direction = tuple(r.uniform(-1, 1) for _ in range(3))
        for sign in (1, -1):
            signal = tuple(sign*x for x in direction)
            opened = 5*signal[0] + 3*signal[2] > 7*signal[1]
            text = ". ".join(lines).format(",".join(map(str, signal)))
            targets = []
            for roles in WORLDS:
                counts = initial.copy()
                for a, b, word, gated in actions:
                    if not gated or opened:
                        da, db = DELTAS[roles[word]]
                        counts[a] += da
                        counts[b] += db
                targets.append(Answer(original, opened, counts[0], counts[0] > counts[1]))
            yield text, signal, targets


def nearest(rows, signal):
    def distance(row):
        x, _ = row
        return sum((x[i]-signal[i])**2 for i in range(3))
    return bool(min(rows, key=distance)[1])


def mark(stats, got, want):
    correct = got == want
    answers = (got.quantity == want.quantity and got.more == want.more)
    stats.update(dict(total=1, complete=correct, identity=got.identity == want.identity,
                      switch=got.opened == want.opened, quantity=got.quantity == want.quantity,
                      more=got.more == want.more, answers=answers, masked=answers and not correct,
                      abstain=got.more is None or got.quantity is None,
                      wrong=(got.more is not None and got.more != want.more) or
                            (got.quantity is not None and got.quantity != want.quantity)))
    return correct


def hypotheses(book):
    return matching([parse_demo(t) for _, t in book.records])


def evaluate(seed, frozen, books):
    models, observed, signals = frozen
    inventory = signals.copy()
    stamp = digest(models)
    stats, flags, trace = {}, {}, []
    rules = [{key:hypotheses(book) for key, book in group.items()} for group in books]
    decoders = [word_heads(group["taught"]) for group in books]
    for fresh in (False, True):
        cases = list(panel(seed, fresh))
        pair_targets = [row[2] for row in cases]
        for index, (text, signal, targets) in enumerate(cases):
            scene = read(text)
            x = signal + (1.,)
            require(scene.signal == signal and x not in inventory, "signal leakage or misread")
            inventory.add(x)
            switches = {name:probability(model, "switch", scene.signal+(1.,)) >= .5
                        for name,model in models.items()}
            key = "fresh" if fresh else "taught"
            model_key = "spaced96" if fresh else "taught"
            opened = switches[model_key]
            neighbor = nearest(observed[model_key], scene.signal)
            for i, want in enumerate(targets):
                options = rules[i]
                local, best = decoders[i]
                trials = {key:(opened, options["taught"]),
                          key+"_nearest":(neighbor, options["taught"]),
                          key+"_local":(opened, [local]),
                          key+"_global":(opened, [best]),
                          key+"_oracle":(want.opened, options["taught"])}
                if fresh:
                    trials["fresh_old_only"] = switches["old_only96"], options["taught"]
                else:
                    for name, value in switches.items():
                        trials[name] = value, options["empty" if name == "before" else "taught"]
                    for name in ("reloaded", "withdrawn", "retaught", "unsafe", "empty"):
                        trials[name] = opened, options[name]
                    trials["withdrawn_oracle"] = want.opened, options["withdrawn"]
                    trials["before_switch_only"] = switches["before"], options["taught"]
                outputs = {}
                for name, (decision, readings) in trials.items():
                    got = predict(scene, decision, readings)
                    outputs[name] = got
                    hit = mark(stats.setdefault(name, Counter()), got, want)
                    flags.setdefault(name, []).append(hit)
                if not fresh:
                    require(outputs["taught"] == outputs["reloaded"] == outputs["retaught"],
                            "answer changed on restart or reteaching")
                    # Count decisions unsupported by the remaining meanings separately
                    # from wrong sensor predictions. Check the actual world conditional
                    # on the very same switch value, without learner arithmetic.
                    # permutations() groups exactly two worlds by their first verb.
                    sibling = i ^ 1
                    require(WORLDS[sibling][0] == WORLDS[i][0] and
                            targets[i].opened != pair_targets[index ^ 1][i].opened, "pair mismatch")
                    actual = targets if opened == want.opened else pair_targets[index ^ 1]
                    for field in ("quantity", "more"):
                        left, right = getattr(actual[i], field), getattr(actual[sibling], field)
                        expected = left if left == right else None
                        require(getattr(outputs["withdrawn"], field) == expected, "unjustified answer")
                if not fresh and i == 0 and index < 2:
                    trace.append(dict(text=text, expected=asdict(want),
                                      answers={n:asdict(outputs[n]) for n in
                                               ("before", "taught", "withdrawn", "unsafe")}))
    omitted = examples("omitted", VERSION+"-exam", 256, seed)
    for name, model in models.items():
        flags["omitted_"+name] = [(probability(model, "omitted", x) >= .5) == bool(y)
                                   for x,y in omitted]
    require(digest(models) == stamp, "evaluation changed checkpoint")
    changes = {}
    for name, now in flags.items():
        ref = ("omitted_before" if name.startswith("omitted_") else
               "fresh" if name.startswith("fresh") else "before" if name == "taught" else "taught")
        prior = flags[ref]
        changes[name] = Counter(hits=sum(now), lost=sum(a and not b for a,b in zip(prior,now,strict=True)),
                                gained=sum(b and not a for a,b in zip(prior,now,strict=True)))
    return stats, changes, trace


def decision(totals, changes, paired):
    n = len(SEEDS)*N
    require(set(paired) == set(changes) == set(totals) | {
        "omitted_"+key for key in ("before", "taught", "old_only24", "spaced24",
                                   "old_only96", "spaced96")}, "missing comparison")
    for name, hits in paired.items():
        limit = 256 if name.startswith("omitted_") else N
        require(len(hits) == len(SEEDS) and all(type(h) is int and 0 <= h <= limit for h in hits)
                and sum(hits) == changes[name]["hits"], "inconsistent paired counts")
    for name, row in totals.items():
        require(row["total"] == n and row["complete"] == sum(paired[name])
                and row["answers"] == row["complete"] + row["masked"], "incomplete panel")
    checks = {name:totals[name]["complete"]*100 >= 85*n for name in STAGES}
    checks["omitted"] = all(100*(row["lost"]-row["gained"]) <= 2*len(SEEDS)*256
                            for name,row in changes.items() if name.startswith("omitted_"))
    checks["verified"] = all(totals[k+"_oracle"]["complete"] == n for k in ("taught", "fresh"))
    checks["withdrawn"] = totals["withdrawn_oracle"]["wrong"] == 0
    comparisons = {}
    for control in CONTROLS:
        diff = [x-y for x,y in zip(paired["fresh"], paired["fresh_"+control], strict=True)]
        wins = sum(d > 0 for d in diff)
        comparisons[control] = dict(delta=sum(diff), wins=wins, ties=diff.count(0),
                                    passes=sum(diff)>0 and wins>=9)
    spaced = {stage:sum(paired[a])-sum(paired[b]) for stage,a,b in (
        ("24", "spaced24", "old_only24"), ("96", "spaced96", "old_only96"),
        ("fresh", "fresh", "fresh_old_only"))}
    return dict(checks=checks, bounded_pass=all(checks.values()), comparisons=comparisons,
                advantage=all(c["passes"] for c in comparisons.values()), spaced_delta=spaced,
                spaced_helped=spaced["96"]>0, autonomous_release=False, grade_one=False)


def run(root):
    folder = ROOT/"docs/evidence/pt10"
    gate = readiness(folder)
    require(gate == json.loads((folder/"gate10.json").read_text(encoding="utf-8")) and
            len(gate["checks"]) == 18 and gate["controlled_pilot_eligible"], "PT10 prerequisites")
    root.mkdir(exist_ok=True, parents=True)
    require(not any(root.iterdir()), "empty journal directory required")
    books = [lesson(i, roles) for i,roles in enumerate(WORLDS)]
    frozen = [freeze(root, seed) for seed in SEEDS]
    totals, changes, paired = {}, {}, {}
    for seed, states in zip(SEEDS, frozen, strict=True):
        stats, transitions, pair = evaluate(seed, states, books)
        if seed == SEEDS[0]:
            trace = pair
        for name, row in stats.items():
            totals.setdefault(name, Counter()).update(row)
        for name, row in transitions.items():
            changes.setdefault(name, Counter()).update(row)
            paired.setdefault(name, []).append(row["hits"])
    return dict(protocol=VERSION, seeds=SEEDS, worlds=WORLDS, stories_per_world=32,
                pt10=digest(gate), shared_false_rejected=len(books),
                evidence=[group["taught"].records for group in books],
                totals=totals, transitions=changes, hits_by_seed=paired, trace=trace,
                decision=decision(totals, changes, paired))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(encode(run(args.journal_dir or Path(tmp))))
