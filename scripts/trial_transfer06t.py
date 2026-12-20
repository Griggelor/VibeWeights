"""PT06T. Paired, mirrored courses with no evaluation labels in the adapter."""
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
import json
import tempfile

from trial_scope06s import (LIVE, PARTS, ROOT, ROLES, Sensor, clone, heads, laboratory,
                           pair, parse, protected, require, setup, start, tokens)
from vibeweights.network06n import EXCHANGE
from vibeweights.transfer06t import Classroom, Dialog, Refused, grounding

DATA = ROOT / "docs/evidence/pt06t/course.json"


def text(f, row, variant):
    if variant is None:
        return row["text"]
    q = parse(row["fact"])
    return f["forms"][variant].format(world=q.world, key=q.key)


def corpus(data=DATA):
    tasks = json.loads(data.read_bytes())
    require(len(tasks) == 4 and {f["kind"] for f in tasks} == set(ROLES), "coverage")
    seen = set()
    for part, size in PARTS.items():
        names = set()
        for f in tasks:
            require(len(f[part]) == size and len(f["forms"]) == 2, "wrong partition")
            within = set()
            for row in f[part]:
                a, b = parse(row["fact"]), parse(row["decoy"])
                require(a.kind == b.kind == f["kind"] and a.value != b.value and
                        (a.world, a.key) == (b.world, b.key), "address")
                within.update((a.world, a.key, a.value, b.value))
                for i in (0, 1):
                    form = f["forms"][i]
                    require(form.count("{key}") == form.count("{world}") == 1 and
                            tokens(text(f, row, i))[-1] == "?", "two slots")
            require(len(within) == 4*size, "name reuse")
            names.update(within)
        require(not seen & names, "name leakage")
        seen.update(names)
        for i in range(size):
            groups = Counter(tuple(sorted(tokens(f[part][i]["text"]))) for f in tasks)
            require(sorted(groups.values()) == [2, 2], "word order contrast")
    return tasks


def refused(engine, question):
    try:
        engine.identify(question)
    except ValueError:
        return True
    return False


def teach(engine, tasks, direct):
    dialog = Dialog(engine)
    counts, ids = Counter(), {}
    old = heads(engine.pop)
    for f in tasks:
        turns = []
        for i, row in enumerate(f["teach"] + f["practice"]):
            line = text(f, row, i % 2)
            require(refused(engine, line), "already recognized")
            turns.append(f"Beobachtung mit Antwort {pair(row)[1]}: {line}")
        groups = [turns[::2], turns[1::2]] if direct else [turns]
        for group in groups:
            version = engine.version()
            replies = [dialog.reply(turn) for turn in group]
            require("Ja/Nein" in replies[-1] and engine.version() == version,
                    f"no safe proposal for {f['kind']}: {replies}")
            counts["observations"] += len(group)
            counts["followups"] += sum("erste Form" in r or "zweite Form" in r for r in replies)
            counts["confirmations"] += 1
            reply = dialog.reply("Ja")
            require("bestätigt." in reply, reply)
        for i in (0, 1):
            ids[f["kind"], i], = [j for j in range(1, len(engine.describe_active()) + 1)
                                  if any(row[0] == turns[i] for row in engine._target(j)["support"])]
    require(heads(engine.pop) == old and counts["observations"] == 16 and
            counts["followups"] == (0 if direct else 8), "wrong intervention")
    return counts, ids


def snapshot(pop):
    result = dict(activation={}, invitation={}, reception={})
    for a in sorted(pop.cores):
        for b in [""] + sorted(set(pop.cores) - {a}):
            table = result["invitation" if b else "activation"]
            for i, value in enumerate(pop._head(LIVE, a, b)[0].tolist()):
                table[f"{a}>{b}@{i}"] = value
    for a, raw in pop.db.execute("SELECT owner,weights FROM social_reception_heads_v1 "
                                 "WHERE session=? ORDER BY owner,revision", (LIVE,)):
        result["reception"][a] = json.loads(raw)
    require("adaptive_depth" not in EXCHANGE, "continuation changed")
    return result


def changes(initial, current):
    result = {"continuation": "not enabled in EXCHANGE"}
    for kind, values in initial.items():
        require(values.keys() == current[kind].keys(), "changed inventory")
        result[kind] = {k: [v, current[kind][k]] for k, v in values.items() if v != current[kind][k]}
    require(not result["activation"] and not result["reception"], "unrelated learning")
    return result


def score(engine, tasks, shifted, removed=None):
    before = engine.version()
    scores = {}
    controls = calls = abstentions = absent = 0
    for f in tasks:
        kind = f["kind"]
        scores[kind] = [0, 0]
        for row in f["held"]:
            base, value = pair(row, kind in shifted)
            address = engine.identify(base)
            q = parse(row["fact"])
            require((address[1].world, address[1].key, address[1].kind) ==
                    (q.world, q.key, kind), "base reading")
            for v in (None, 0, 1):
                line = text(f, row, v)
                if removed == (kind, v):
                    require(refused(engine, line), "withdrawn form revived")
                    absent += 1
                    continue
                if v is not None and refused(engine, line):
                    abstentions += 1
                    continue
                require(engine.identify(line) == address, "false activation")
                r = engine.diagnose(line, value)
                require(r["source"] == "social" and r["released"] is None and
                        len(r["members"]) == 2 and r["calls"] == 6 and
                        r["answers"] == [value] and r["correct"], "incorrect social answer")
                calls += r["calls"]
                if v is None:
                    controls += 1
                else:
                    scores[kind][v] += 1
    total = sum(map(sum, scores.values()))
    require(engine.version() == before and controls == 16 and
            total + abstentions + absent == 32, "coverage")
    if removed is None:
        require(total >= 24 and min(map(sum, scores.values())) >= 6, "language gate")
    return dict(per_form=scores, correct=total, base=controls, calls=calls,
                abstentions=abstentions, revoked=absent, wrong=0)


def locals_ok(engine, tasks, active, shifted, removed=None):
    count = 0
    for f in tasks:
        kind = f["kind"]
        for i, row in enumerate(f["local"]):
            key = kind, i
            expected = active[key][1] if key in active else pair(row, kind in shifted)[1]
            for v in (None, 0, 1):
                line = text(f, row, v)
                if removed == (kind, v):
                    require(refused(engine, line), "retracted alias still active")
                    continue
                r = engine.diagnose(line, expected)
                require(r["correct"] and r["answers"] == [expected] and r["released"] is None
                        and r["source"] == ("local" if key in active else "social"), "wrong scope")
                count += 1
    return count


def run_arm(path, profiles, sensor, tasks, flipped, direct):
    shifted = {"color", "food"} if flipped else {"sign", "toy"}
    checks = [pair(row, f["kind"] in shifted) for f in tasks for row in f["check"]]
    report = dict(flipped=flipped, direct=direct, sensor=sensor.identity)
    bank = grounding(tasks)

    @contextmanager
    def open_session():
        with laboratory(path, profiles, Sensor.loads(sensor.dumps())) as pop:
            yield Classroom(pop, sensor, LIVE, bank, checks)

    active, topics = {}, {}
    with open_session() as e:
        before = snapshot(e.pop)
        fixed = protected(e.pop)
        report["language"], forms = teach(e, tasks, direct)
        report["negative_controls"] = 0
        for f in tasks:
            for i, row in enumerate(f["local"]):
                line = text(f, row, i)
                words = tokens(line)
                for bad in (line.replace(" ", " nicht ", 1), " ".join((*reversed(words[:-1]), "?"))):
                    require(refused(e, bad), "negative control activated")
                    report["negative_controls"] += 1
                value = "Lokal" + chr(97 + len(active))
                active[f["kind"], i] = e.local(line, value, e.version()), value
        report["language_and_facts"] = changes(before, snapshot(e.pop))
        require(not report["language_and_facts"]["invitation"], "changed invitations")
    with open_session() as e:
        report["before_change"] = score(e, tasks, set())
        report["local_before"] = locals_ok(e, tasks, active, set())
        report["switch"] = {}
        for f in tasks:
            kind = f["kind"]
            hints = [(text(f, row, i), pair(row, True)[1]) for i, row in enumerate(f["change"])]
            version = e.version()
            try:
                topics[kind] = e.topic(hints, version)
            except Refused as exc:
                require("Gegenprobe bestätigt" in str(exc) and e.version() == version, "refusal")
            accepted = kind in topics
            require(accepted == (kind in shifted) and e.last["calls"] == (72 if accepted else 6),
                    "switch or cost")
            report["switch"][kind] = dict(accepted=accepted, **e.last)
        after = snapshot(e.pop)
        report["heads"] = changes(before, after)
        expected = Counter(str(sensor.impulse(f["teach"][0]["text"]).index(1.))
                           for f in tasks if f["kind"] in shifted for _ in range(2))
        require(Counter(k.split("@")[1] for k in report["heads"]["invitation"]) == expected,
                "changed another topic")
    with open_session() as e:
        report["primary"] = score(e, tasks, shifted)
        report["local_after"] = locals_ok(e, tasks, active, shifted)
        key = sorted(shifted)[0], 0
        e.withdraw(forms[key], e.version())
    with open_session() as e:
        report["without_form"] = score(e, tasks, shifted, key)
        report["local_without_form"] = locals_ok(e, tasks, active, shifted, key)
        e.withdraw(active.pop(key)[0], e.version())
    with open_session() as e:
        require(snapshot(e.pop) == after, "route lost")
        report["without_local"] = locals_ok(e, tasks, active, shifted, key)
        e.withdraw(topics.pop(key[0]), e.version())
    with open_session() as e:
        report["without_switch"] = score(e, tasks, set(topics), key)
        report["remaining_local"] = locals_ok(e, tasks, active, set(topics), key)
        remaining = changes(before, snapshot(e.pop))
        require(len(remaining["invitation"]) == 2 and protected(e.pop) == fixed, "wrong restore")
        report["remaining"] = remaining
        report["active"] = len(e.describe_active())
    return report


def run(data=DATA):
    tasks = corpus(data)
    results = []
    for flipped in (False, True):
        profiles, sensor = setup(tasks, flipped)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with laboratory(root/"origin.db", profiles, sensor) as pop:
                start(pop, sensor, tasks, 91 if flipped else 0)
                for arm in ("direct", "inquiry"):
                    clone(pop.db, root/(arm+".db"))
            for arm in ("direct", "inquiry"):
                results.append(run_arm(root/(arm+".db"), profiles, sensor, tasks, flipped,
                                       arm == "direct"))
    return dict(course=sha256(data.read_bytes()).hexdigest(), arms=results)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, ensure_ascii=False))
