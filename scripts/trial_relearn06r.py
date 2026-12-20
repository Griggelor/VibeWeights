"""Two partner switches, one live SQLite journal, immutable peer material."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import sqlite3
import tempfile

from trial_teams06n import (ROOT, ROLES, Sensor, Links, VariantApprentice, episode, heads, laboratory,
                            parse, pin, rehearse, require, supervision, tokens, tutor)
from vibeweights.link_chat import UNKNOWN
from vibeweights.relearn06r import observe
from vibeweights.social_revisions import history

DATA = ROOT / "docs/evidence/pt06r/courses06r.json"
PARTS = dict(teach=2, practice=2, before=4, change=2, after=4, **{"return": 2}, last=4)
CHANGED = {"sign", "toy"}
LIVE = "live"


def corpus():
    tasks = json.loads(DATA.read_bytes())
    require(len(tasks) == 4 and {f["kind"] for f in tasks} == set(ROLES), "coverage")
    seen = set()
    for part, size in PARTS.items():
        require(all(len(f[part]) == size for f in tasks), "partition size")
        names = set()
        for i in range(size):
            bags = Counter()
            for f in tasks:
                row = f[part][i]
                fact, decoy = parse(row["fact"]), parse(row["decoy"])
                require(fact.kind == decoy.kind == f["kind"] and fact.value != decoy.value
                        and (fact.world, fact.key) == (decoy.world, decoy.key), "invalid alternative")
                names.update((fact.world, fact.key, fact.value, decoy.value))
                bags[tuple(sorted(tokens(row["text"])))] += 1
            require(sorted(bags.values()) == [2, 2], "word order control")
        require(not seen.intersection(names), "repeated names across partitions")
        seen.update(names)
    return tasks


def profiles(tasks, flipped):
    """The shift is a change in which source is reliable on incoming cases."""
    result = {}
    local = Links()
    banks = [Links(), Links()]
    for i in range(2):
        result[f"reader-{i}"] = tutor([f for f in tasks if ROLES[f["kind"]][0] == i])
    for f in tasks:
        kind = f["kind"]
        for part in PARTS:
            if part == "teach":
                continue
            shift = kind in CHANGED and part in ("change", "after")
            owner = ROLES[kind][1] ^ int(shift) ^ int(flipped)
            for row in f[part]:
                q = parse(row["fact"])
                local = local.revise(q)
                banks[owner] = banks[owner].revise(q)
                if kind == "sign":
                    banks[1-owner] = banks[1-owner].revise(parse(row["decoy"]))
    for i, bank in enumerate(banks):
        result[f"table-{i}"] = VariantApprentice(bank).dumps()
    grammar = VariantApprentice.loads(tutor(tasks)).grammar
    return result, VariantApprentice(local, grammar, frozen=True)


def summarize(r):
    answers = [v for v in r["candidate"] if v != UNKNOWN and not v.endswith("?")]
    return dict(correct=r["verified"], members=r["members"], active=r["self_activated"],
                answers=answers, calls=r["core_calls"], wrong=bool(answers and not r["verified"]))


def clone(db, path):
    with sqlite3.connect(path) as other:
        db.backup(other)
    other.close()


def weights(pop, sensor, tasks):
    rows = {}
    for f in tasks:
        pos = sensor.impulse(f["teach"][0]["text"]).index(1.)
        rows[f["kind"]] = {owner + ">" + peer: float(pop._head(LIVE, owner, peer)[0][pos])
                           for owner in sorted(pop.cores)
                           for peer in [""] + sorted(set(pop.cores) - {owner})}
    return rows


def protected(pop):
    return pin([pop.identities, [pop.db.execute(
        f"SELECT * FROM {table} WHERE session=? {clause} ORDER BY owner, revision", (LIVE,)).fetchall()
        for table, clause in (("social_heads_v1", "AND peer=''"), ("social_reception_heads_v1", ""))]])


def evaluate(pop, sensor, tasks, part, local, *, controls):
    frozen = heads(pop)
    results = []
    for f in tasks:
        for i, row in enumerate(f[part]):
            uid = f"evaluate-{part}-{len(results)}"
            def call(postfix, **kwargs):
                return episode(pop, sensor, LIVE, uid+postfix, *supervision(row), **kwargs)
            r = call("")
            result = summarize(r)
            result.update(kind=f["kind"], i=i)
            if controls:
                require(len(r["self_activated"]) == 1 and len(r["members"]) == 2
                        and r["core_calls"] == 6 and not r["shot_ids"], "unnatural response")
                actor, = r["self_activated"]
                partner, = set(r["members"]) - {actor}
                others = sorted(set(pop.cores) - {actor})
                draws = {}
                for seed in range(512):
                    draws.setdefault(random.Random(seed).sample(others, 1)[0], seed)
                    if len(draws) == len(others):
                        break
                require(len(draws) == 3, "missing draws")
                choices = {}
                for peer, seed in draws.items():
                    choice = call(f"-draw-{seed}", shots=1, seed=seed, recall=False)
                    require(choice["shot_ids"] == [peer] and choice["core_calls"] == 6,
                            "unmatched draw budget")
                    choices[peer] = choice["verified"]
                denied = [call("-alone", recall=False), call("-silent", exchange=False),
                          call("-removed", selection_intervention=(partner, "exclude"))]
                result.update(choices=choices, direct=local.reply(row["text"]) == parse(row["fact"]).value,
                              removed=[summarize(v)["answers"] for v in denied])
            results.append(result)
    require(frozen == heads(pop), "held learning")
    by_kind = {k:sum(r["correct"] for r in results if r["kind"] == k) for k in ROLES}
    return dict(total=sum(by_kind.values()), per_topic=by_kind, wrong=sum(r["wrong"] for r in results),
                rows=results)


def trial(tasks, directory, flipped, seed):
    snapshots, direct = profiles(tasks, flipped)
    sensor = Sensor.fit([r["text"] for f in tasks for r in f["teach"]])
    require(sensor.width == 5, "invalid basis")
    path = directory / "live.db"
    with laboratory(path, snapshots, sensor) as pop:
        lessons = [supervision(r) for f in tasks for r in (f["teach"][0], *f["practice"])]
        teaching = rehearse(pop, sensor, lessons, session=LIVE, control="control", seed=seed)
        first = heads(pop)
        invariants = protected(pop)
        original = weights(pop, sensor, tasks)
    evidence = dict(flipped=flipped, seed=seed, basis=sensor.identity, initial=original,
                    setup_search=sum(p["calls"] for t in teaching for p in t["trials"]),
                    setup_learning=sum(t["update_calls"] for t in teaching), stages=[])
    sign = next(f for f in tasks if f["kind"] == "sign")["before"][0]
    for lesson, test in ((None, "before"), ("change", "after"), ("return", "last")):
        stage = dict(test=test, turns=[])
        if lesson:
            locked, ordinary = (directory / (name + test + ".db") for name in ("locked", "ordinary"))
            with laboratory(path, snapshots, sensor) as pop:
                clone(pop.db, locked)
                clone(pop.db, ordinary)
                prior = weights(pop, sensor, tasks)
            for i in (0, 1):
                # Interleave stable topics. Close the store between the two observations.
                with laboratory(path, snapshots, Sensor.loads(sensor.dumps())) as pop:
                    require(heads(pop) == first, "changed on reopen")
                    for f in tasks:
                        uid = f"{lesson}-{i}-{f['kind']}"
                        turn = observe(pop, sensor, LIVE, uid, *supervision(f[lesson][i]), seed=seed)
                        received = json.loads(pop.db.execute("SELECT receipt FROM social_episodes_v1 "
                            "WHERE session=? AND episode=?", (LIVE, uid)).fetchone()[0])
                        turn.update(kind=f["kind"], response=summarize(received))
                        stage["turns"].append(turn)
                    require(i or heads(pop) == first, "premature update")
                    first = heads(pop)
            # Evaluate the held items only once teaching is finished in each arm.
            with laboratory(locked, snapshots, sensor) as pop:
                stage["locked"] = evaluate(pop, sensor, tasks, test, direct, controls=False)
            with laboratory(ordinary, snapshots, sensor) as pop:
                standard = []
                for i in (0, 1):
                    for f in tasks:
                        if f["kind"] in CHANGED:
                            r = episode(pop, sensor, LIVE, f"ordinary-{test}-{i}-{f['kind']}",
                                        *supervision(f[lesson][i]), learn=True)
                            standard.append(dict(kind=f["kind"], updates=r["updates"], result=summarize(r)))
                stage["ordinary"] = evaluate(pop, sensor, tasks, test, direct, controls=False)
                stage["ordinary_training"] = standard
        with laboratory(path, snapshots, Sensor.loads(sensor.dumps())) as pop:
            require(first == heads(pop) and protected(pop) == invariants
                    and len(history(pop.db, LIVE)) == 1, "affected material or session")
            stage["weights"] = weights(pop, sensor, tasks)
            stage["live"] = evaluate(pop, sensor, tasks, test, direct, controls=True)
            reference = dict(sign, fact=sign["decoy"]) if test == "after" else sign
            stage["repeat"] = summarize(episode(pop, sensor, LIVE, "repeat-" + test, *supervision(reference)))
            require(first == heads(pop), "repeat changed heads")
        rows = stage["live"]["rows"]
        stage["random_correct"] = sum(sum(r["choices"].values()) for r in rows)
        stage["direct"] = sum(r["direct"] for r in rows)
        stage["ok"] = (min(stage["live"]["per_topic"].values()) >= 3 and not stage["live"]["wrong"]
                       and stage["live"]["total"] * 3 > stage["random_correct"]
                       and all(not any(r["removed"]) for r in rows) and stage["repeat"]["correct"])
        if lesson:
            changes = {}
            for kind in ROLES:
                turns = [r for r in stage["turns"] if r["kind"] == kind]
                changed = sorted(k for k in prior[kind] if prior[kind][k] != stage["weights"][kind][k])
                if kind in CHANGED:
                    a, b = turns
                    if a["route"]:
                        actor, old, new = a["route"]
                        edges = sorted([actor + ">" + old, actor + ">" + new])
                    else:
                        edges = None
                    changes[kind] = (a["decision"] == "pending" and b["decision"] == "corrected"
                                     and len(b["updates"]) == 4 and changed == edges
                                     and sum(t["calls"] for t in turns) <= 36
                                     and all(t["probes"] == 2 and not t["natural_correct"]
                                             and t["response"]["wrong"] == (kind == "sign") for t in turns))
                else:
                    changes[kind] = (not changed and all(t["decision"] == "verified" for t in turns)
                                     and stage["live"]["per_topic"][kind] == 4)
            stage["changes"] = changes
            stage["ok"] &= all(changes.values()) and stage["live"]["total"] > stage["locked"]["total"]
        evidence["stages"].append(stage)
    evidence["passed"] = all(s["ok"] for s in evidence["stages"])
    return evidence


def run():
    tasks = corpus()
    results = []
    for flipped, seed in ((False, 0), (True, 91)):
        with tempfile.TemporaryDirectory() as tmp:
            results.append(trial(tasks, Path(tmp), flipped, seed))
    return dict(passed=all(r["passed"] for r in results), trials=results,
                sha256=sha256(DATA.read_bytes()).hexdigest())


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    raise SystemExit(0 if result["passed"] else 1)
