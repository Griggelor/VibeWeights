"""Known material, repeated reversals and explicitly erroneous feedback."""
import json
from pathlib import Path
import tempfile

from trial_birth06n import state
from trial_teams06n import corpus as original
from trial_relearn06r import (LIVE, Links, Sensor, VariantApprentice, corpus, episode, heads, history,
                             laboratory, observe, parse, profiles, protected, rehearse, require,
                             supervision, summarize, tutor, weights)
from vibeweights.gap06r import propose


def target(row, opposite):
    return supervision(dict(row, fact=row["decoy"]) if opposite else row)


def endurance(directory):
    tasks = corpus()
    snapshots, _ = profiles(tasks, False)
    sign = next(f for f in tasks if f["kind"] == "sign")
    sensor = Sensor.fit([row["text"] for f in tasks for row in f["teach"]])
    path = directory / "repeat.db"
    with laboratory(path, snapshots, sensor) as pop:
        lessons = [supervision(r) for f in tasks for r in (f["teach"][0], *f["practice"])]
        rehearse(pop, sensor, lessons, session=LIVE, control="control")
        still = protected(pop)
        start = heads(pop)
        a,b = sign["practice"]
        isolated = observe(pop, sensor, LIVE, "isolated", *target(a, True))
        recovery = observe(pop, sensor, LIVE, "recovery", *target(b, False))
        require(isolated["decision"] == "pending" and recovery["decision"] == "verified"
                and heads(pop) == start, "isolated bad label changed learning")
    rows = []
    # The last two rounds deliberately keep the real reference fixed.
    for i in range(1, 27):
        feed_opposite = bool(i % 2)
        truth_opposite = feed_opposite if i <= 24 else False
        with laboratory(path, snapshots, sensor) as pop:
            initial = heads(pop)
            first = observe(pop, sensor, LIVE, f"a-{i}", *target(a, feed_opposite))
            require(first["decision"] == "pending" and heads(pop) == initial, "premature update")
        with laboratory(path, snapshots, sensor) as pop:
            last = observe(pop, sensor, LIVE, f"b-{i}", *target(b, feed_opposite))
            require(last["decision"] == "corrected" and first["calls"] + last["calls"] <= 36,
                    "missed switch")
            current = heads(pop)
        with laboratory(path, snapshots, sensor) as pop:
            tests = {}
            for f in tasks:
                kind = f["kind"]
                r = episode(pop, sensor, LIVE, f"test-{kind}-{i}",
                            *target(f["before"][0], kind == "sign" and truth_opposite))
                tests[kind] = summarize(r)
            actor, left, right = last["route"]
            w = weights(pop, sensor, tasks)["sign"]
            require(heads(pop) == current and protected(pop) == still and len(history(pop.db, LIVE)) == 1,
                    "unstable journal")
            rows.append(dict(cycle=i, feed_opposite=feed_opposite, truth_opposite=truth_opposite,
                             old=w[actor+">"+left], new=w[actor+">"+right],
                             calls=first["calls"]+last["calls"], tests=tests))
    passed = all(all(v["correct"] for v in r["tests"].values()) for r in rows[:24])
    return dict(passed=passed, isolated=[isolated["decision"], recovery["decision"]],
                cycles=rows[:24], false_teacher=rows[24], recovery=rows[25])


def growth_check(directory, hidden):
    course, known, *_ = original()
    sensor = Sensor.fit([r["text"] for f in (course, known) for r in f["teach"]])
    facts = VariantApprentice.loads(state(course, False)).model
    for row in known["practice"] + known["held"]:
        facts = facts.revise(parse(row["fact"]))
    # The third participant may translate but never possesses the answers.
    grammar = VariantApprentice.loads(tutor([course])).grammar if hidden else None
    profiles = {"reader":tutor([known]), "table":VariantApprentice(facts).dumps(),
                "third":VariantApprentice(Links(), grammar).dumps()}
    path = directory / f"growth-{int(hidden)}.db"
    with laboratory(path, profiles, sensor) as pop:
        lessons = [supervision(r) for r in (known["teach"][0], *known["practice"])]
        rehearse(pop, sensor, lessons, session=LIVE, control="control")
        old = episode(pop, sensor, LIVE, "prior", *supervision(known["held"][0]))
        before = heads(pop)
    with laboratory(path, profiles, sensor) as pop:
        child, report = propose(pop, sensor, LIVE, [supervision(r) for r in course["teach"]],
                                [supervision(r) for r in course["practice"]],
                                parent="reader", partner="table")
        again = episode(pop, sensor, LIVE, "later", *supervision(known["held"][1]))
        require(old["verified"] and again["verified"] and before == heads(pop)
                and len(history(pop.db, LIVE)) == 1 and len(pop.cores) == 3, "old ability changed")
        successes = [r for r in report["pairs"] if r["verified"]]
        require(report["core_calls"] == 36 and report["episodes"] == 6, "missing pair")
        if hidden:
            require(child is None and len(successes) == 2 and "competition" not in report
                    and all(set(r["members"]) == {"third","table"} for r in successes),
                    "existing ability overlooked")
        else:
            require(child is not None and not successes and report["decision"] == "experimental-candidate",
                    "growth control failed")
        return dict(hidden=hidden, prior=summarize(old), later=summarize(again), review=report)


def run():
    with tempfile.TemporaryDirectory() as tmp:
        repeat = endurance(Path(tmp))
        growth = [growth_check(Path(tmp), h) for h in (True, False)]
        return dict(endurance=repeat, growth=growth,
                    passed=repeat["passed"] and all(v["correct"] for v in repeat["recovery"]["tests"].values()))


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    raise SystemExit(0 if result["passed"] else 1)
