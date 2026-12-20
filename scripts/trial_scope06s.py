"""PT06S. Two advisory labels, a separately committed check and frozen evaluation."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from trial_relearn06r import (LIVE, ROOT, ROLES, Links, Sensor, VariantApprentice, clone,
                             episode, heads, laboratory, observe, parse, protected, rehearse,
                             require, supervision, tokens, tutor, weights)
from vibeweights.dialog06s import Refused
from vibeweights.scope06s import Classroom, assess

DATA = ROOT / "docs/evidence/pt06s/courses06s.json"
PARTS = dict(teach=2, practice=2, local=2, change=2, check=2, held=4)


def corpus():
    tasks = json.loads(DATA.read_bytes())
    require(len(tasks) == 4 and {f["kind"] for f in tasks} == set(ROLES), "coverage")
    seen = set()
    for part,size in PARTS.items():
        names = set()
        for f in tasks:
            require(len(f[part]) == size, "partition size")
            within = set()
            for row in f[part]:
                a, b = parse(row["fact"]), parse(row["decoy"])
                require(a.kind == b.kind == f["kind"] and (a.world,a.key) == (b.world,b.key),
                        "conflicting address")
                within.update((a.world, a.key, a.value, b.value))
            require(len(within) == 4*size, "name reuse")
            names.update(within)
        require(not seen.intersection(names), "overlap across splits")
        seen.update(names)
        for i in range(size):
            groups = Counter(tuple(sorted(tokens(f[part][i]["text"]))) for f in tasks)
            require(sorted(groups.values()) == [2,2], "word order contrast")
    return tasks


def pair(row, other=False):
    return row["text"], parse(row["decoy" if other else "fact"]).value


def setup(tasks, flipped):
    """The two tables disagree outside their initial teaching domain."""
    snapshots = {}
    banks = [Links(), Links()]
    for i in (0, 1):
        snapshots[f"reader-{i}"] = tutor([f for f in tasks if ROLES[f["kind"]][0] == i])
    for f in tasks:
        original = ROLES[f["kind"]][1] ^ int(flipped)
        for part in ("practice", "local", "change", "check", "held"):
            for row in f[part]:
                banks[original] = banks[original].revise(parse(row["fact"]))
                if part != "practice":
                    banks[1-original] = banks[1-original].revise(parse(row["decoy"]))
    for i, bank in enumerate(banks):
        snapshots[f"table-{i}"] = VariantApprentice(bank).dumps()
    sensor = Sensor.fit([r["text"] for f in tasks for r in f["teach"]])
    require(sensor.width == 5, "invalid basis")
    return snapshots, sensor


def start(pop, sensor, tasks, seed):
    examples = [supervision(r) for f in tasks for r in (f["teach"][0], *f["practice"])]
    rehearse(pop, sensor, examples, session=LIVE, control="control", seed=seed)


def held(engine, tasks, shift):
    answers = []
    before = engine.version()
    for f in tasks:
        for i,row in enumerate(f["held"]):
            question, target = pair(row, f["kind"] in shift)
            r = engine.diagnose(question, target)
            require(r["source"] == "social" and r["released"] is None
                    and r["calls"] == 6 and len(r["members"]) == 2, "held conditions")
            answers.append(dict(kind=f["kind"], i=i, target=target, **r))
    require(before == engine.version(), "evaluation changed learning")
    exact = {k:sum(r["answers"] == [r["target"]] and r["correct"]
                   for r in answers if r["kind"] == k) for k in ROLES}
    return dict(correct=sum(exact.values()), per_topic=exact, rows=answers)


def exceptions(engine, tasks, active, shift):
    results = []
    for f in tasks:
        for i, row in enumerate(f["local"]):
            key = f["kind"], i
            local = key in active
            text, target = pair(row, local or f["kind"] in shift)
            r = engine.diagnose(text, target)
            require(r["answers"] == [target] and r["correct"] and r["released"] is None
                    and r["source"] == ("local" if local else "social"), "wrong exception")
            results.append(dict(kind=f["kind"], i=i, target=target, **r))
    return results


def earlier(pop, sensor, tasks, shift, third):
    """PT06R sees the same first two examples and optionally the same third label."""
    costs = {}
    for f in tasks:
        kind = f["kind"]
        advice = [pair(r,True) for r in f["change"]]
        if third:
            advice.append(pair(f["check"][0],kind in shift))
        reports = [observe(pop, sensor, LIVE, f"earlier-{kind}-{i}", text, assess(value))
                   for i,(text,value) in enumerate(advice)]
        costs[kind] = dict(calls=sum(r["calls"] for r in reports),
                           decisions=[r["decision"] for r in reports])
    # Use the same frozen evaluation harness with no exceptions in the reference arm.
    return dict(scores=held(Classroom(pop,sensor,LIVE), tasks, shift), costs=costs)


def trial(tasks, directory, flipped):
    seed = 91 if flipped else 0
    shift = {"color","food"} if flipped else {"sign","toy"}
    schedules = [pair(f["check"][0], f["kind"] in shift) for f in tasks]
    snapshots, sensor = setup(tasks, flipped)
    path = directory / "live.db"
    with laboratory(path, snapshots, sensor) as pop:
        start(pop, sensor, tasks, seed)
        base = weights(pop, sensor, tasks)
        invariant = protected(pop)
        for arm in ("two","three","misled"):
            clone(pop.db, directory / (arm + ".db"))
        engine = Classroom(pop, sensor, LIVE, schedules)
        initial = held(engine, tasks, set())
        before = heads(pop)
        ids = {}
        for f in tasks:
            for i, row in enumerate(f["local"]):
                ids[(f["kind"],i)] = engine.local(*pair(row,True), engine.version())
        require(before == heads(pop), "nonlocal effect of an exception")

    with laboratory(path, snapshots, Sensor.loads(sensor.dumps())) as pop:
        engine = Classroom(pop,sensor,LIVE,schedules)
        local = exceptions(engine, tasks, ids, set())
        isolated = held(engine, tasks, set())
        require(initial == isolated, "local lesson changed another case")
        key = (tasks[0]["kind"],0)
        engine.withdraw(ids.pop(key), engine.version())
        single = exceptions(engine,tasks,ids,set())
        changes, approvals = {}, {}
        for f in tasks:
            kind = f["kind"]
            hints = [pair(r, True) for r in f["change"]]
            version = engine.version()
            try:
                approvals[kind] = engine.topic(hints,version)
            except Refused as exc:
                require("Gegenprobe bestätigt" in str(exc) and engine.version() == version,
                        "unexpected refusal or write")
            changes[kind] = dict(accepted=kind in approvals, **engine.last)
        require(set(approvals) == shift and all(s["calls"] <= 54 for s in changes.values()),
                "incorrect scope decision or excessive cost")

    with laboratory(path, snapshots, sensor) as pop:
        engine = Classroom(pop,sensor,LIVE,schedules)
        current = held(engine, tasks, shift)
        after = weights(pop,sensor,tasks)
        local_after = exceptions(engine,tasks,ids,shift)
        for k in ROLES:
            changed = [edge for edge in base[k] if after[k][edge] != base[k][edge]]
            require(len(changed) == (2 if k in shift else 0), "unrelated invitation")
        # Undo an earlier decision while later topic and fact changes remain active.
        ids[key] = engine.local(*pair(tasks[0]["local"][0],True),engine.version())
        revoked = next(iter(approvals))
        engine.withdraw(approvals.pop(revoked),engine.version())

    with laboratory(path, snapshots, sensor) as pop:
        engine = Classroom(pop,sensor,LIVE,schedules)
        one_less = held(engine,tasks,set(approvals))
        partial = weights(pop,sensor,tasks)
        for k in ROLES:
            require(partial[k] == (after[k] if k in approvals else base[k]), "selective undo")
        carried = exceptions(engine,tasks,ids,set(approvals))
        for number in [*ids.values(), *approvals.values()]:
            engine.withdraw(number,engine.version())
    with laboratory(path,snapshots,sensor) as pop:
        engine = Classroom(pop,sensor,LIVE,schedules)
        final = held(engine,tasks,set())
        require(final == initial and weights(pop,sensor,tasks) == base
                and protected(pop) == invariant, "incomplete restoration")
        cleared = exceptions(engine,tasks,{},set())

    controls = {}
    for arm in ("two","three"):
        with laboratory(directory/(arm+".db"),snapshots,sensor) as pop:
            controls[arm] = earlier(pop,sensor,tasks,shift,arm=="three")
    # Independent negative control: the authority is just as wrong as the teacher.
    f = tasks[0]
    with laboratory(directory/"misled.db",snapshots,sensor) as pop:
        e = Classroom(pop,sensor,LIVE,[pair(f["check"][1],True)])
        event = e.topic([pair(r,True) for r in f["change"]], e.version())
        false = [e.diagnose(*pair(r)) for r in f["held"]]
        e.withdraw(event,e.version())
        repaired = [e.diagnose(*pair(r)) for r in f["held"]]
        require(all(r["correct"] for r in repaired), "failed to undo bad control")

    passed = (min(current["per_topic"].values()) >= 3 and
              all(s["correct"] == 16 for s in (initial, isolated, current, one_less, final)) and
              all(current["correct"] > arm["scores"]["correct"] for arm in controls.values()))
    return dict(passed=passed, flipped=flipped, seed=seed, shift=sorted(shift), initial=initial,
                local=local, isolated=isolated, single=single, decisions=changes, current=current,
                local_after=local_after, revoked=revoked, partial=one_less, carried=carried,
                final=final, cleared=cleared, controls=controls, false_control=false, repaired=repaired,
                weights=dict(original=base, changed=after, partial=partial))


def run():
    tasks = corpus()
    trials = []
    for flipped in (False, True):
        with tempfile.TemporaryDirectory() as tmp:
            trials.append(trial(tasks,Path(tmp),flipped))
    return dict(sha256=sha256(DATA.read_bytes()).hexdigest(),
                passed=all(t["passed"] for t in trials), trials=trials)


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    raise SystemExit(0 if result["passed"] else 1)
