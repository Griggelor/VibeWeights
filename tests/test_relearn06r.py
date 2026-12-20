"""Intervention tests on old PT06N data, separate from the new courses."""
from contextlib import contextmanager
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from trial_teams06n import corpus, heads, laboratory, supervision, tutor
from vibeweights.abi import ContractError
from vibeweights.link_de import parse
from vibeweights.link_weights import Links
from vibeweights.network06n import episode, rehearse
from vibeweights.perception06n import Sensor
from vibeweights.relearn06r import observe
from vibeweights.variants06v import VariantApprentice


def setup_course(mode="ordinary"):
    course = corpus()[0]
    sensor = Sensor.fit([row["text"] for row in course["teach"]])
    def facts(rows):
        model = Links()
        for row in rows:
            model = model.revise(parse(row["fact"]))
        return VariantApprentice(model).dumps()
    held = course["held"]
    cases = {"ordinary": (held, []), "tie": (held, held), "missing": ([], []),
             "split": (held[:1], held[1:])}
    left, right = cases[mode]
    snapshots = {"speaker": tutor([course]), "first": facts(course["practice"]),
                 "second": facts(left), "third": facts(right)}
    return sensor, snapshots, course


@contextmanager
def trained(path, mode="ordinary"):
    sensor, snapshots, course = setup_course(mode)
    with laboratory(path, snapshots, sensor) as pop:
        lessons = [course["teach"][0], *course["practice"]]
        rehearse(pop, sensor, [supervision(row) for row in lessons], session="learn", control="frozen")
        yield pop, sensor, course


def turn(pop, sensor, uid, row):
    return observe(pop, sensor, "learn", uid, *supervision(row))


@pytest.mark.parametrize("mode", ["tie", "missing", "split"])
def test_ambiguous_evidence_is_inert(tmp_path, mode):
    with trained(tmp_path/"lab", mode) as (pop, sensor, course):
        initial = heads(pop)
        for i, row in enumerate(course["held"][:2]):
            r = turn(pop, sensor, f"obs{i}", row)
            assert r["probes"] == 2 and r["calls"] == 18 and not r["updates"]
            assert r["decision"] == ("pending" if mode == "split" else "no-unique-replacement")
        assert heads(pop) == initial


def test_repetition_interruption_and_unknown(tmp_path):
    with trained(tmp_path/"lab") as (pop, sensor, course):
        initial = heads(pop)
        a,b = course["held"][:2]
        assert turn(pop, sensor, "a", a)["decision"] == "pending"
        with pytest.raises(ContractError):
            turn(pop, sensor, "a", a)
        assert turn(pop, sensor, "again", a)["decision"] == "pending"
        assert turn(pop, sensor, "ok", course["practice"][0])["decision"] == "verified"
        assert turn(pop, sensor, "b", b)["decision"] == "pending"
        unknown = dict(b, text="Ganz anders gefragt, " + b["text"])
        assert turn(pop, sensor, "unknown", unknown)["decision"] == "no-invited-pair"
        assert heads(pop) == initial


def test_only_outgoing_invitation_changes_and_restart(tmp_path):
    path = tmp_path/"lab"
    with trained(path) as (pop, sensor, course):
        held = course["held"]
        initial = heads(pop)
        first = turn(pop, sensor, "first", held[0])
        assert first["decision"] == "pending" and heads(pop) == initial
    sensor, snapshots, _ = setup_course()
    with laboratory(path, snapshots, sensor) as pop:
        r = turn(pop, sensor, "second", held[1])
        assert r["decision"] == "corrected" and r["previous"] == "first"
        assert r["route"] == ["speaker", "first", "second"]
        assert [(u["owner"], u["peer"], u["reward"]) for u in r["updates"]] == [
            ("speaker", "first", -1.), ("speaker", "second", 1.)] * 2
        updated = heads(pop)
    with laboratory(path, snapshots, sensor) as pop:
        answer = episode(pop, sensor, "learn", "held", *supervision(held[2]))
        assert answer["verified"] and answer["members"] == ["second", "speaker"]
        assert not answer["shot_ids"] and heads(pop) == updated != initial


def test_failed_update_rolls_back_both_edges_and_receipt(tmp_path, monkeypatch):
    with trained(tmp_path/"lab") as (pop, sensor, course):
        a,b = course["held"][:2]
        turn(pop, sensor, "a", a)
        initial = heads(pop)
        original = pop._update
        def fail(*args):
            original(*args)
            raise RuntimeError("interrupted write")
        with monkeypatch.context() as m:
            m.setattr(pop, "_update", fail)
            with pytest.raises(RuntimeError, match="interrupted write"):
                turn(pop, sensor, "b", b)
        assert heads(pop) == initial and not pop.db.in_transaction
        assert pop.db.execute("SELECT COUNT(*) FROM social_contrasts06r_v1").fetchone()[0] == 1
        assert turn(pop, sensor, "retry", b)["decision"] == "corrected"


def test_corrupt_pending_probe_cannot_train(tmp_path):
    with trained(tmp_path/"lab") as (pop, sensor, course):
        a,b = course["held"][:2]
        first = turn(pop, sensor, "a", a)
        initial = heads(pop)
        with pop.db:
            pop.db.execute("UPDATE social_episodes_v1 SET receipt_sha=? WHERE session=? AND episode=?",
                           ("0"*64, "learn", first["evidence"][1][0]))
        with pytest.raises(ContractError, match="changed social evidence"):
            turn(pop, sensor, "b", b)
        assert heads(pop) == initial and not pop.db.in_transaction
