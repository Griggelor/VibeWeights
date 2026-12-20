"""Exercise local admission guards without using any held populations."""
from hashlib import sha256
import json

import pytest

from vibeweights.abi import ContractError
from vibeweights.birth06n import BindingPeer, failure_pair, perturb
from vibeweights.coalition import Cooperation
from vibeweights.link_chat import UNKNOWN
from vibeweights.network06n import episode, pair_seeds, population, rehearse
from vibeweights.peer06m import ClassroomPeer
from vibeweights.perception06n import Sensor
from vibeweights.variants06v import VariantApprentice


A = "Wofür steht die Markierung der Sendung Mara im Gebiet Tal?"
B = "Wofür steht die Markierung der Sendung Hans im Gebiet Berg?"


def test_shape_only_clone_and_changed_material_are_not_answers():
    snapshot = VariantApprentice().dumps()
    shape = Sensor.fit([A,B]).patterns[0]
    evidence = ("a"*64, "b"*64)
    clone = BindingPeer("copy", snapshot, "parent", shape, evidence, None, perturb(None))
    assert clone.propose_text(A,192)["text"] == UNKNOWN
    seed = next(i for i in range(128) if max(perturb(i)) > 0)
    child = BindingPeer("child", snapshot, "parent", shape, evidence, seed, perturb(seed))
    raw = child.dumps()
    restored = BindingPeer.loads(raw, child.artifact_sha256)
    assert restored.propose_text(A,192)["text"].endswith("?")
    assert restored.propose_text(A.replace("steht", "steht nicht"),192)["text"] == UNKNOWN
    assert restored.propose_text(A.replace("Tal", "Mara"),192)["text"] == UNKNOWN
    with pytest.raises(ContractError):
        BindingPeer.loads(raw, clone.artifact_sha256)
    forged = json.loads(raw)
    forged["weights"][0] += 1
    bad = json.dumps(forged).encode()
    with pytest.raises(ContractError):
        BindingPeer.loads(bad, sha256(bad).hexdigest())
    assert clone.dumps() != raw and VariantApprentice().dumps() == snapshot


def test_committed_gap_sensor_identity_and_unsupported_rehearsal():
    before = VariantApprentice().dumps()
    peers = [ClassroomPeer(owner,before) for owner in ("original","partner")]
    sensor = Sensor.fit([A,B])
    store = Cooperation()
    try:
        pop = population(store,peers,sensor)
        def no_answer(texts):
            return False, 0.
        assert len(pair_seeds(pop.cores)) == 1
        assert len(pair_seeds("abcd")) == 6
        episode(pop,sensor,"demo","gap-a",A,no_answer,shots=2)
        with pytest.raises(ContractError):
            failure_pair(pop,"demo",peers[0],("gap-a","gap-a"))
        with pytest.raises(ContractError):
            failure_pair(pop,"demo",peers[0],("gap-a","gap-b"))
        episode(pop,sensor,"demo","gap-b",B,no_answer,shots=2)
        assert failure_pair(pop,"demo",peers[0],("gap-a","gap-b"))[0] == sensor.patterns[0]
        other = Sensor.fit([s.replace("Sendung","Kiste") for s in (A,B)])
        with pytest.raises(ContractError):
            episode(pop,other,"demo","other",A,no_answer,shots=2)
        with pytest.raises(ContractError):
            rehearse(pop,sensor,[("Wie geht es?",no_answer)],session="demo",control="base")
        with pytest.raises(ContractError):
            episode(pop,sensor,"demo","illegal",A,no_answer,learn=True,control_impulse=[1.,0.])
        assert not store.db.execute("SELECT COUNT(*) FROM social_heads_v1").fetchone()[0]
    finally:
        store.close()
