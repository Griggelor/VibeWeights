"""Bounded PT08 probation; one compact JSON object, no production admission."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from trial_birth06n import birth, state
from trial_teams06n import DATA, corpus, heads, laboratory, supervision, tutor
from vibeweights.birth06n import BindingPeer, failure_pair, perturb
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import require
from vibeweights.link_de import parse
from vibeweights.link_chat import UNKNOWN
from vibeweights.network06n import episode, population, rehearse
from vibeweights.perception06n import Sensor
from vibeweights.probation08 import archive, review, unpack
from vibeweights.qwen3_fragments import _hash
from vibeweights.variants06v import VariantApprentice



def held_questions(pop, sensor, rows):
    cases = []
    for i, row in enumerate(rows):
        text, judge = supervision(row)
        def check(label, **options):
            return episode(pop, sensor, "plastic", f"{label}-{i}", text, judge, **options)
        joint = check("joint")
        controls = [check("silent", exchange=False)]
        for owner in ("offspring", "facts"):
            controls.append(check(owner, selection_intervention=(owner, "exclude")))
        def answered(r):
            return any(v != UNKNOWN and not v.endswith("?") for v in r["candidate"])
        cases.append(dict(answer=joint["candidate"], members=joint["members"],
                          correct=joint["verified"], core_calls=joint["core_calls"],
                          wrong=not joint["verified"] and answered(joint),
                          controls=[dict(verified=r["verified"], values=r["candidate"],
                                         answered=answered(r), core_calls=r["core_calls"])
                                    for r in controls]))
    return cases


def run_family(course, known, directory, archive_dir=None):
    kind = course["kind"]
    inherited = tutor([known])
    snapshots = {"parent": inherited, "facts": state(course, False)}
    sensor = Sensor.fit([r["text"] for f in (course, known) for r in f["teach"]])
    training = [supervision(r) for r in course["teach"]]
    practice = [supervision(r) for r in course["practice"]]
    path = directory / (kind + ".sqlite")
    result = {"kind": kind, "status": "unresolved", "release": False}
    with laboratory(path, snapshots, sensor) as pop:
        original = dict(pop.identities)
        child, birth_report = birth(pop, sensor, training, practice)
        result["birth"] = birth_report
        # All representatives and all two-case birth evaluations are counted,
        # including the neutral control and unsuccessful options.
        result["cost"] = {"gap_calls": 12,
            "mutation_search_calls": 12 * len(birth_report["trials"]),
            "validation_calls": 12 if "validation" in birth_report else 0}
        # Reception tables are created lazily by the first native-text episode.
        initial = heads(pop)
        require(not any(pop.db.execute("SELECT 1 FROM " + table + " LIMIT 1").fetchone()
                        for table in ("social_heads_v1", "social_reception_heads_v1"))
                and dict(pop.identities) == original,
                "birth modified existing population")
        if child is None:
            return result
        # Derive search material from the recorded gap, not from the winner.
        shape, evidence, _ = failure_pair(pop, "plastic", pop.cores["parent"],
                                           ("miss-a", "miss-b"))
        before_material = child.dumps()
        grown = pop.extend("plastic", [child], expected_sha=_hash(pop.spec), allow_reference=True)
        require(all(grown.identities[k] == v for k, v in original.items()) and heads(grown) == initial,
                "admission changed original material")
        instruction = rehearse(grown, sensor, practice + [practice[0]],
                               session="plastic", control="control")
        result["cost"].update(probation_search_calls=sum(t["calls"] for a in instruction for t in a["trials"]),
                              probation_learning_calls=sum(a["update_calls"] for a in instruction),
                              frozen_replay_calls=sum(a["update_calls"] for a in instruction))
        result["probation"] = instruction
        learned = heads(grown)
        old, oracle = supervision(known["teach"][0])
        protected = oracle((child.propose_text(old, 192)["text"],))[0]
        require(protected, "protected inherited ability lost before archive")
        require(child.dumps() == before_material, "offspring material changed")
        live_outputs = [child.propose_text(row["text"], 192)["text"] for row in course["held"]]
        raw, digest = archive(child, sensor, grown.db)
        result["archive"] = {"child_identity": child.artifact_sha256, "protected_before": protected}
    if archive_dir is not None:
        # Exclusive creation prevents accidentally replacing an earlier trial.
        with (archive_dir / (kind + ".pt08.json")).open("xb") as output:
            output.write(raw)
        raw = (archive_dir / (kind + ".pt08.json")).read_bytes()
    restored, restored_sensor_raw, image = unpack(raw, digest)
    restored_sensor = Sensor.loads(restored_sensor_raw)
    restored_path = directory / (kind + "-restore.sqlite")
    restored_path.write_bytes(image)
    with laboratory(restored_path, snapshots, restored_sensor, [restored]) as pop:
        require(heads(pop) == learned and pop.identities["offspring"] == child.artifact_sha256,
                "learning state not restored")
        protected_after = oracle((restored.propose_text(old, 192)["text"],))[0]
        require(protected_after, "protected inherited ability lost after restore")
        restored_outputs = [restored.propose_text(row["text"], 192)["text"] for row in course["held"]]
        require(restored_outputs == live_outputs, "restored offspring behavior changed")
        cases = held_questions(pop, restored_sensor, course["held"])
        require(heads(pop) == learned, "held evaluation changed learning")
    # Exhaustive channel enumeration has the same number of representatives,
    # cases and six-call budget as the mutation search. It is an independent
    # rerun of search, never scored on held questions before selection.
    candidates = []
    for trial in birth_report["trials"]:
        option = BindingPeer("enumerated", inherited, "parent", shape,
                             evidence, trial["seed"], perturb(trial["seed"]))
        store = Cooperation()
        try:
            from vibeweights.peer06m import ClassroomPeer
            facts = ClassroomPeer("facts", snapshots["facts"])
            group = population(store, [option, facts], sensor)
            checks = [episode(group, sensor, "enum", f"q-{i}", text, judge, all_active=True)
                      for i, (text, judge) in enumerate(training)]
            require(all(r["core_calls"] == 6 for r in checks), "unequal enumeration budget")
            if all(r["verified"] for r in checks):
                candidates.append(trial["seed"])
        finally:
            store.close()
    enum_validation = []
    enum_held = []
    if len(candidates) == 1 and candidates[0] is not None:
        option = BindingPeer("enumerated", inherited, "parent", shape,
                             evidence, candidates[0], perturb(candidates[0]))
        with laboratory(directory / (kind + "-enum-winner.sqlite"),
                        {"facts": snapshots["facts"]}, sensor, [option]) as pop:
            enum_validation = [episode(pop, sensor, "enum", f"validate-{i}", text, judge,
                                       all_active=True) for i, (text, judge) in enumerate(practice)]
            if all(r["verified"] for r in enum_validation):
                enum_held = [episode(pop, sensor, "enum", f"held-{i}", *supervision(row),
                                     all_active=True) for i, row in enumerate(course["held"])]
    # The unchanged neutral offspring is a matched two-member frozen control.
    null = BindingPeer("copy", inherited, "parent", shape, evidence,
                       None, perturb(None))
    with laboratory(directory / (kind + "-null.sqlite"), {"facts": snapshots["facts"]}, sensor, [null]) as pop:
        clone = [episode(pop, sensor, "clone", f"q-{i}", *supervision(row), all_active=True)
                 for i, row in enumerate(course["held"])]
    # Existing cooperation with the unchanged parent and the same facts.
    with laboratory(directory / (kind + "-parent.sqlite"), snapshots, sensor) as pop:
        parent_held = [episode(pop, sensor, "parent", f"q-{i}", *supervision(row), all_active=True)
                       for i, row in enumerate(course["held"])]
    # Direct teaching has the same two labelled observations and local facts.
    direct = VariantApprentice.loads(snapshots["facts"])
    for row in course["teach"]:
        q = parse(row["fact"])
        direct.reply(f"Beobachtung mit Antwort {q.value}: " + row["text"])
    direct.reply("Ja")
    direct_hits = [direct.reply(r["text"]) == parse(r["fact"]).value for r in course["held"]]
    result.update(status="archived", held=cases, null=[r["verified"] for r in clone],
                  direct=direct_hits, existing_cooperation=[r["verified"] for r in parent_held],
                  enumeration={"eligible_seeds": candidates,
                    "validation": [r["verified"] for r in enum_validation],
                    "held": [r["verified"] for r in enum_held]},
                  archive={**result["archive"], "restored_heads_equal": True,
                    "protected_after": protected_after, "restored_behavior_equal": True},
                  correct=sum(r["correct"] for r in cases),
                  wrong=sum(r["wrong"] for r in cases))
    result["cost"].update(held_calls=sum(r["core_calls"] for r in cases),
                          held_control_calls=sum(c["core_calls"] for r in cases for c in r["controls"]),
                          null_calls=sum(r["core_calls"] for r in clone),
                          existing_cooperation_calls=sum(r["core_calls"] for r in parent_held),
                          enumeration_search_calls=12 * len(birth_report["trials"]),
                          enumeration_validation_calls=sum(r["core_calls"] for r in enum_validation),
                          enumeration_held_calls=sum(r["core_calls"] for r in enum_held),
                          direct_demonstrations=2)
    return result


def run(archive_dir=None):
    courses = corpus()
    with tempfile.TemporaryDirectory() as tmp:
        results = [run_family(f, courses[(i + 1) % len(courses)], Path(tmp), archive_dir)
                   for i, f in enumerate(courses)]
    # No measured production use. Simulate an idle review with equal practice
    # budgets; deployment and its usage history are outside this experiment.
    required = frozenset(f["kind"] for f in courses)
    cohort = {r["kind"]: dict(exposures=len(r["probation"]),
                              calls=r["cost"]["probation_learning_calls"], uses=0,
                              restored=r["archive"]["restored_heads_equal"] and
                                       r["archive"]["restored_behavior_equal"],
                              verified=frozenset([r["kind"]]) if r["correct"] == 4 and
                                       not r["wrong"] else frozenset())
              for r in results if r["status"] == "archived"}
    decision = review(cohort, required=required, opportunities=3, call_budget=18) if cohort else None
    return {"idle_simulation": decision, "experiment": "PT08", "release": False, "data_sha256": sha256(DATA.read_bytes()).hexdigest(),
            "families": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="existing directory for new archive files")
    args = parser.parse_args()
    if args.archive_dir is not None and not args.archive_dir.is_dir():
        parser.error("--archive-dir must be an existing directory")
    print(json.dumps(run(args.archive_dir), sort_keys=True, ensure_ascii=False, separators=(",", ":")))
