"""Archive must preserve actual learned state and reject damaged payloads."""
from hashlib import sha256
import json
import sqlite3
from contextlib import closing

import pytest

from vibeweights.birth06n import BindingPeer, perturb
from vibeweights.perception06n import Sensor
from vibeweights.probation08 import archive, unpack
from vibeweights.variants06v import VariantApprentice


A = "Wofür steht die Markierung der Sendung Mara im Gebiet Tal?"
B = "Wofür steht die Markierung der Sendung Hans im Gebiet Berg?"


def test_roundtrip_learning_and_integrity(tmp_path):
    sensor = Sensor.fit([A, B])
    seed = next(i for i in range(128) if max(perturb(i)) > 0)
    child = BindingPeer("child", VariantApprentice().dumps(), "parent", sensor.patterns[0],
                        ("a" * 64, "b" * 64), seed, perturb(seed))
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE learning (owner TEXT, weight REAL)")
    db.execute("INSERT INTO learning VALUES (?, ?)", ("child", .37))
    db.commit()
    raw, identity = archive(child, sensor, db)
    restored, basis, image = unpack(raw, identity)
    assert restored.dumps() == child.dumps()
    assert Sensor.loads(basis).dumps() == sensor.dumps()
    path = tmp_path / "restored.db"
    path.write_bytes(image)
    with closing(sqlite3.connect(path)) as restored_db:
        assert restored_db.execute("SELECT * FROM learning").fetchall() == [("child", .37)]
    with pytest.raises(ValueError):
        unpack(raw + b" ", identity)
    payload = json.loads(raw)
    payload["database"]["sha256"] = "0" * 64
    changed = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    with pytest.raises(ValueError):
        unpack(changed, sha256(changed).hexdigest())
    db.execute("INSERT INTO learning VALUES ('child', .8)")
    with pytest.raises(ValueError):
        archive(child, sensor, db)
    db.close()


def test_probation_protects_rare_skill_under_simultaneous_retirement():
    from vibeweights.probation08 import review
    def row(*skills, uses=0, exposures=3, calls=18, restored=True):
        return dict(exposures=exposures, calls=calls, uses=uses, restored=restored,
                    verified=frozenset(skills))
    cohort = {"a": row("rare"), "b": row("rare"), "used": row("common", uses=2),
              "c": row("common", restored=False), "young": row("rare", exposures=2),
              "expensive": row("rare", calls=19)}
    def decide(records, *skills):
        return review(records, required=frozenset(skills), opportunities=3, call_budget=18)
    expected = decide(cohort, "common", "rare")
    assert expected == decide(dict(reversed(list(cohort.items()))), "rare", "common")
    assert expected["decisions"] == {"a": "archive", "b": "last-provider", "used": "used",
                                     "c": "restore-required", "young": "unmatched",
                                     "expensive": "unmatched"}
    assert expected["remaining"]["rare"] == ["b"]
    missing = decide(cohort, "rare", "common", "novel")
    assert missing["missing"] == ["novel"] and "archive" not in missing["decisions"].values()
    with pytest.raises(ValueError):
        decide({"bad": row("rare", uses=True)}, "rare")
