"""Reproducible, synthetic PT06N social experiment. No production release."""
from collections import Counter, defaultdict
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import require, pin
from vibeweights.induction06l import tokens
from vibeweights.link_chat import UNKNOWN
from vibeweights.link_de import parse
from vibeweights.link_weights import Links
from vibeweights.network06n import episode, pair_seeds, population, rehearse
from vibeweights.peer06m import ClassroomPeer
from vibeweights.perception06n import Sensor
from vibeweights.variants06v import VariantApprentice

DATA = ROOT / "docs/evidence/pt06n/courses06n.json"
ROLES = {"sign": (0, 0), "color": (1, 1), "food": (0, 1), "toy": (1, 0)}


def supervision(row):
    # This closure is the only holder of the expected answer at evaluation.
    target = parse(row["fact"]).value

    def judge(texts):
        values = [t for t in texts if t != UNKNOWN and not t.endswith("?")]
        ok = values == [target]
        return ok, float(ok)
    return row["text"], judge


def corpus():
    tasks = json.loads(DATA.read_bytes())
    require(len(tasks) == 4 and {f["kind"] for f in tasks} == set(ROLES), "topic coverage")
    for f in tasks:
        require([len(f[k]) for k in ("teach", "practice", "held")] == [2,2,4], "counts")
        require(all(parse(r["fact"]).kind == f["kind"] for s in ("teach", "practice", "held")
                    for r in f[s]), "relation mismatch")
    for split in ("teach", "practice", "held"):
        for i in range(len(tasks[0][split])):
            bags = Counter(tuple(sorted(tokens(f[split][i]["text"]))) for f in tasks)
            require(sorted(bags.values()) == [2,2], "expected two order contrasts")
    def names(splits):
        return {v for f in tasks for split in splits for r in f[split]
                for q in [parse(r["fact"])] for v in (q.key, q.world, q.value)}
    require(not names(("teach","practice")) & names(("held",)), "name leakage")
    return tasks


def tutor(courses):
    model = Links()
    for f in courses:
        for row in f["teach"]:
            model = model.revise(parse(row["fact"]))
    chat = VariantApprentice(model)
    for f in courses:
        for row in f["teach"]:
            # Teacher supplies the answer of the demonstrated question only.
            chat.reply("Beobachtung mit Antwort " + parse(row["fact"]).value + ": " + row["text"])
        require(chat.reply("Ja") == "Gelernt.", "missing paired lesson")
    return chat.dumps()


def make_profiles(tasks, swapped):
    snapshots = {}
    for i in range(2):
        lang = [f for f in tasks if ROLES[f["kind"]][0] == i]
        snapshots[f"reader-{i}"] = tutor(lang)
        model = Links()
        for f in tasks:
            if ROLES[f["kind"]][1] ^ int(swapped) == i:
                for row in f["practice"] + f["held"]:
                    model = model.revise(parse(row["fact"]))
        snapshots[f"table-{i}"] = VariantApprentice(model).dumps()
    return snapshots


@contextmanager
def laboratory(path, snapshots, sensor, extra=()):
    store = Cooperation(str(path))
    try:
        peers = [ClassroomPeer(owner, raw) for owner, raw in snapshots.items()] + list(extra)
        yield population(store, peers, sensor)
        for peer in peers:
            peer.assert_live()
    finally:
        store.close()


def heads(pop):
    return pin([pop.db.execute("SELECT * FROM " + table +
                " ORDER BY session,owner,revision,episode").fetchall()
                for table in ("social_heads_v1", "social_reception_heads_v1")])


def measure(pop, sensor, tasks):
    rows = []
    groups = defaultdict(list)
    seeds = pair_seeds(pop.cores)
    frozen = heads(pop)
    for f in tasks:
        for i, row in enumerate(f["held"]):
            text, judge = supervision(row)
            uid = f"q-{len(rows)}"
            group = tuple(sorted(tokens(text)))
            other = next(g["held"][i] for g in tasks if g is not f and
                         tuple(sorted(tokens(g["held"][i]["text"]))) == group)
            def call(key, *, session="plastic", question=text, **options):
                return episode(pop, sensor, session, uid+"-"+key, question, judge, **options)
            r = call("live")
            controls = dict(no_invitation=call("alone", recall=False),
                            no_exchange=call("silent", exchange=False),
                            frozen=call("frozen", session="control"),
                            permuted=call("other", control_impulse=sensor.impulse(other["text"])),
                            negation=call("negative", question=text.replace(" ", " nicht ", 1)),
                            unseen=call("unseen", question="Ganz anders gefragt, " + text))
            for j, member in enumerate(r["members"]):
                controls[f"removed-{j}"] = call(f"remove-{j}", selection_intervention=(member,"exclude"))
            pairs = {}
            for j, seed in enumerate(seeds):
                draw = call(f"pair-{j}", session="control", shots=2, seed=seed, recall=False)
                require(draw["core_calls"] == 6 and len(draw["members"]) == 2, "pair cost")
                pairs["+".join(draw["members"])] = int(draw["verified"])
            require(len(pairs) == 6, "incomplete matched controls")
            groups[group].append(pairs)
            def answered(result):
                return any(t != UNKNOWN and not t.endswith("?") for t in result["candidate"])
            rows.append(dict(kind=f["kind"], i=i, correct=r["verified"], values=r["candidate"],
                             wrong=answered(r) and not r["verified"], calls=r["core_calls"],
                             active=r["self_activated"], members=r["members"], scores=r["scores"],
                             shots=r["shot_ids"], pairs=pairs, controls={k:dict(
                                 verified=v["verified"], answered=answered(v), members=v["members"])
                                 for k,v in controls.items()}))
    require(heads(pop) == frozen, "head write during held evaluation")
    constant = max(sum(r["pairs"][pair] for r in rows) for pair in rows[0]["pairs"])
    bag = sum(max(sum(p[pair] for p in group) for pair in group[0]) for group in groups.values())
    correct = sum(r["correct"] for r in rows)
    per_topic = {k:sum(r["correct"] for r in rows if r["kind"] == k) for k in ROLES}
    random_hits = sum(sum(r["pairs"].values()) for r in rows)
    clean = all(not v["answered"] for r in rows for v in r["controls"].values())
    valid = all(not r["wrong"] and not r["shots"] and len(r["active"]) == 1
                and len(r["members"]) == 2 and r["calls"] == 6 for r in rows)
    passed = (min(per_topic.values()) >= 3 and correct > max(bag,constant,random_hits/6)
              and valid and clean)
    return dict(passed=passed, correct=correct, per_topic=per_topic, n=len(rows),
                fixed_upper=constant, bag_upper=bag, random_hits=random_hits,
                random_n=len(rows)*6, controls_clean=clean, heads=frozen, rows=rows)


def trial(tasks, swapped, directory, seed):
    snapshots = make_profiles(tasks, swapped)
    inputs = [r["text"] for f in tasks for r in f["teach"]]
    sensor = Sensor.fit(inputs)
    require(sensor.dumps() == Sensor.fit(reversed(inputs)).dumps(), "unstable basis")
    path = directory / f"teams-{int(swapped)}-{seed}.sqlite"
    lessons = [supervision(row) for f in tasks for row in (f["teach"][0], *f["practice"])]
    with laboratory(path, snapshots, sensor) as pop:
        teaching = rehearse(pop, sensor, lessons, session="plastic", control="control", seed=seed)
        prior = heads(pop)
    with laboratory(path, snapshots, Sensor.loads(sensor.dumps())) as pop:
        require(heads(pop) == prior, "changed on reopen")
        result = measure(pop, sensor, tasks)
    result.update(swapped=swapped, seed=seed, basis=sensor.identity, training=teaching,
                  search_calls=sum(t["calls"] for a in teaching for t in a["trials"]),
                  learn_calls=sum(a["update_calls"] for a in teaching))
    return result


def run():
    tasks = corpus()
    with tempfile.TemporaryDirectory() as tmp:
        trials = [trial(tasks, swapped, Path(tmp), seed)
                  for seed in (0, 37, 91) for swapped in (False, True)]
    for left, right in zip(trials[::2], trials[1::2], strict=True):
        require(left["basis"] == right["basis"], "profile-dependent basis")
        left["switches"] = sum(a["members"] != b["members"]
                               for a,b in zip(left["rows"], right["rows"], strict=True))
    return dict(sha256=sha256(DATA.read_bytes()).hexdigest(), trials=trials,
                passed=all(t["passed"] and t.get("switches",16)==16 for t in trials))


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    raise SystemExit(0 if result["passed"] else 1)
