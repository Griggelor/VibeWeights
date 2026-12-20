"""Archive must preserve actual learned state and reject damaged payloads."""
from hashlib import sha256
import json
import sqlite3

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
    with sqlite3.connect(path) as restored_db:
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
