"""Separate growth experiment. Selection never sees a held question or its score."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from trial_teams06n import DATA, corpus, heads, laboratory, supervision, tutor
from vibeweights.dialogue_learning import require
from vibeweights.link_chat import UNKNOWN
from vibeweights.link_de import parse
from vibeweights.link_weights import Links
from vibeweights.network06n import episode, rehearse
from vibeweights.perception06n import Sensor
from vibeweights.variants06v import VariantApprentice
from vibeweights.birth06n import BindingPeer, compete
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_revisions import history

SESSION = "plastic"
IDS = ("miss-a", "miss-b")


def state(course, ambiguous):
    model = Links()
    other = {"sign":"color", "color":"sign", "food":"toy", "toy":"food"}
    for i, row in enumerate(course["teach"] + course["practice"] + course["held"]):
        q = parse(row["fact"])
        model = model.revise(q)
        # Multiple candidates solve the first case. In the negative
        # control they also solve the second. No confidence tie-break.
        if i == 0 or (ambiguous and i == 1):
            model = model.revise(replace(q, kind=other[q.kind]))
    return VariantApprentice(model).dumps()


def birth(pop, sensor, observations, practice):
    require(len(observations) == 2, "repeat required")
    for uid, (question, judge) in zip(IDS, observations, strict=True):
        failed = episode(pop, sensor, SESSION, uid, question, judge, shots=2)
        require(not failed["verified"] and failed["candidate"] == [UNKNOWN, UNKNOWN],
                "not a repeated gap")
    return compete(pop, sensor, SESSION, pop.cores["parent"], pop.cores["facts"], IDS,
                   [judge for _,judge in observations], practice)


def test_questions(pop, sensor, rows):
    cases = []
    for i, row in enumerate(rows):
        text, judge = supervision(row)
        def check(label, **options):
            return episode(pop, sensor, SESSION, f"{label}-{i}", text, judge, **options)
        joint = check("joint")
        controls = [check("silent", exchange=False)]
        for owner in ("offspring","facts"):
            controls.append(check(owner, selection_intervention=(owner,"exclude")))
        cases.append(dict(answer=joint["candidate"], members=joint["members"],
                          correct=joint["verified"], core_calls=joint["core_calls"],
                          wrong=not joint["verified"] and any(v != UNKNOWN and not v.endswith("?")
                                                             for v in joint["candidate"]),
                          controls=[dict(verified=r["verified"], values=r["candidate"],
                                         answered=any(v != UNKNOWN and not v.endswith("?")
                                                      for v in r["candidate"]))
                                    for r in controls]))
    return cases


def trial(course, known, directory):
    kind = course["kind"]
    path = directory / (kind+".sqlite")
    inherited = tutor([known])
    training = [supervision(row) for row in course["teach"]]
    practice = [supervision(row) for row in course["practice"]]
    sensor = Sensor.fit([row["text"] for f in (course,known) for row in f["teach"]])
    negative = {"parent":inherited, "facts":state(course, True)}
    with laboratory(directory/(kind+"-negative.sqlite"), negative, sensor) as pop:
        declined, conflict = birth(pop, sensor, training, practice)
        require(declined is None and len(history(pop.db, SESSION)) == 1, "competing meanings admitted")
    snapshots = {"parent":inherited, "facts":state(course, False)}
    with laboratory(path, snapshots, sensor) as pop:
        child, report = birth(pop, sensor, training, practice)
        report.update(kind=kind, conflict_candidates=sum(all(t["correct"]) for t in conflict["trials"]))
        if child is None:
            report["passed"] = False
            return report
        require(report["conflict_candidates"] >= 2, "inconclusive conflict control")
        payload = child.dumps()
        child_id = child.artifact_sha256
        original = dict(pop.identities)
        before = heads(pop)
        grown = pop.extend(SESSION, [child], expected_sha=_hash(pop.spec), allow_reference=True)
        require(len(history(grown.db, SESSION)) == 2 and heads(grown) == before
                and all(grown.identities[k] == v for k,v in original.items()), "parent changed")
        # Freeze the candidate before its first positive social feedback.
        # Three verified exposures: two different questions, first repeated.
        report["training"] = rehearse(grown, sensor, practice + [practice[0]],
                                       session=SESSION, control="control")
        learned = heads(grown)
        old, oracle = supervision(known["teach"][0])
        require(oracle((child.propose_text(old,192)["text"],))[0], "old ability lost")
        require(child.dumps() == payload, "material changed")
    restored = BindingPeer.loads(payload, child_id)
    with laboratory(path, snapshots, Sensor.loads(sensor.dumps()), [restored]) as pop:
        require(heads(pop) == learned and pop.identities["offspring"] == child_id, "restart")
        cases = test_questions(pop, sensor, course["held"])
        require(heads(pop) == learned, "held write")
    with laboratory(directory/(kind+"-clone.sqlite"), {"facts":snapshots["facts"]}, sensor, [
            BindingPeer("copy", inherited, "parent", restored.shape, restored.evidence,
                        None, (0.,)*16)]) as pop:
        clone = [episode(pop, sensor, "clone", f"trial-{i}", *supervision(row), all_active=True)
                 for i,row in enumerate(course["held"])]
    # Disclose the easier case with local factual access and labelled demonstrations.
    local = VariantApprentice.loads(snapshots["facts"])
    for row in course["teach"]:
        q = parse(row["fact"])
        local.reply(f"Beobachtung mit Antwort {q.value}: " + row["text"])
    local.reply("Ja")
    direct = [local.reply(r["text"]) == parse(r["fact"]).value for r in course["held"]]
    report.update(held=cases, direct=sum(direct), clone=sum(r["verified"] for r in clone),
                  correct=sum(r["correct"] for r in cases), parent_preserved=True)
    report["passed"] = (report["correct"] >= 3 and not report["clone"]
                        and all(not c["wrong"] and c["members"] == ["facts", "offspring"]
                                and c["core_calls"] == 6 and not any(r["answered"] for r in c["controls"])
                                for c in cases))
    return report


def run():
    courses = corpus()
    with tempfile.TemporaryDirectory() as tmp:
        trials = [trial(f, courses[(i+1) % len(courses)], Path(tmp)) for i,f in enumerate(courses)]
    return dict(sha256=sha256(DATA.read_bytes()).hexdigest(), trials=trials,
                passed=all(t["passed"] for t in trials))


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    raise SystemExit(0 if result["passed"] else 1)
