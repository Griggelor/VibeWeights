"""PT06R uses only the existing PT06N synthetic courses."""
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from trial_birth06n import state
from trial_teams06n import corpus, laboratory, supervision, tutor
from vibeweights import gap06r
from vibeweights.perception06n import Sensor


def inputs():
    course, known, *_ = corpus()
    sensor = Sensor.fit([row["text"] for f in (course, known) for row in f["teach"]])
    observations = [supervision(row) for row in course["teach"]]
    validation = [supervision(row) for row in course["practice"]]
    return course, known, sensor, observations, validation


def test_real_competition_follows_every_pair(tmp_path):
    course, known, sensor, observations, validation = inputs()
    snapshots = {"parent": tutor([known]), "facts": state(course, False),
                 "extra": state(course, False)}
    with laboratory(tmp_path / "positive.db", snapshots, sensor) as pop:
        child, report = gap06r.propose(pop, sensor, "gap", observations, validation,
                                       parent="parent", partner="facts")
        assert child is not None
        assert report["decision"] == "experimental-candidate"
        assert report["episodes"] == 6 and report["core_calls"] == 36
        assert len({tuple(row["members"]) for row in report["pairs"]}) == 3
        assert all(not row["verified"] for row in report["pairs"])
        assert "offspring" not in pop.cores


def test_third_peer_knows_form_without_mutation(tmp_path, monkeypatch):
    course, known, sensor, observations, validation = inputs()
    snapshots = {"parent": tutor([known]), "facts": state(course, False),
                 "hidden": tutor([course])}
    def forbidden(*args, **kwargs):
        pytest.fail("mutation must not be attempted")
    monkeypatch.setattr(gap06r, "compete", forbidden)
    with laboratory(tmp_path / "known.db", snapshots, sensor) as pop:
        child, report = gap06r.propose(pop, sensor, "gap", observations, validation,
                                       parent="parent", partner="facts")
        assert child is None and report["decision"] == "existing-ability"
        assert report["episodes"] == 6 and any(p["verified"] for p in report["pairs"])


def test_response_from_any_pair_blocks_mutation(tmp_path, monkeypatch):
    course, known, sensor, observations, validation = inputs()
    snapshots = {"parent": tutor([known]), "facts": state(course, False),
                 "extra": state(course, False)}
    real_episode = gap06r.episode
    def response(*args, **kwargs):
        result = real_episode(*args, **kwargs)
        if "extra" in result["members"]:
            result["candidate"] = ["unexpected answer", result["candidate"][1]]
        return result
    monkeypatch.setattr(gap06r, "episode", response)
    monkeypatch.setattr(gap06r, "compete", lambda *a, **k: pytest.fail("mutation attempted"))
    with laboratory(tmp_path / "answer.db", snapshots, sensor) as pop:
        child, report = gap06r.propose(pop, sensor, "gap", observations, validation,
                                       parent="parent", partner="facts")
        assert child is None and report["episodes"] == 6 and report["core_calls"] == 36


def test_limits_are_checked_before_mutation(tmp_path, monkeypatch):
    course, known, sensor, observations, validation = inputs()
    snapshots = {f"peer{i}": state(course, False) for i in range(4)}
    monkeypatch.setattr(gap06r, "compete", lambda *a, **k: pytest.fail("mutation attempted"))
    with laboratory(tmp_path / "limit.db", snapshots, sensor) as pop:
        with pytest.raises(ValueError):
            gap06r.propose(pop, sensor, "gap", observations, validation,
                           parent="peer0", partner="peer1")
