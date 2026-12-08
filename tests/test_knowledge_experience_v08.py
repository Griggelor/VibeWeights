from dataclasses import replace
import sqlite3

import pytest

from vibeweights.abi import ContractError
from vibeweights.knowledge import Access, KnowledgeLedger
from vibeweights.knowledge_experience import ExperienceEvent


def record(ledger, access, key, *, scope="global", status="VERIFIED", expected=None):
    return ledger.store(access, scope=scope, key=key, topic="knowledge",
                        values=(1,), source="source", status=status, expected=expected)


def event(revision, **kwargs):
    return replace(ExperienceEvent("event1", revision, "ep1", "expert",
                                   "material1", "retrieved", "formal"), **kwargs)


def test_cold_projection_and_evidence_dedup(tmp_path):
    path = tmp_path / "ledger.sqlite"
    access = Access("alice")
    with KnowledgeLedger(path) as ledger:
        target = record(ledger, access, "target")
        proof = record(ledger, access, "proof")
        e = event(target.id)
        assert ledger.experience.append(access, e)
        assert not ledger.experience.append(access, e)
        with pytest.raises(ContractError, match="idempotency"):
            ledger.experience.append(access, replace(e, kind="used"))
        e2 = replace(e, event_id="e2", kind="confirmation", evidence_revision=proof.id,
                     evidence_group="shared", verifier="checker")
        assert ledger.experience.append(access, e2)
        assert ledger.experience.append(access, replace(e2, event_id="e3", expert="peer"))
        assert ledger.experience.append(access, replace(e, event_id="e4", kind="relevance", relevance="core"))
        p = ledger.experience.projection(access, target.id)
        assert p["event_counts"]["retrieved"] == 1
        assert p["event_counts"]["verified_success"] == 0
        assert p["event_counts"]["confirmation"] == 2
        assert p["declared_evidence_group_counts"]["confirmation"] == 1
        assert p["distinct_evidence_revision_counts"]["confirmation"] == 1
        assert p["live_verified_evidence_group_counts"]["confirmation"] == 1
        assert p["calibrated_confidence"] is None
        assert p["relevance_tags"] == ["core"]
        assert ledger.current_verified(target.id, access) == target
        with pytest.raises(ContractError, match="budget"):
            ledger.experience.projection(access, target.id, max_events=1)
    with KnowledgeLedger(path) as ledger:
        assert ledger.experience.projection(access, target.id) == p
        record(ledger, access, "proof", status="INVALIDATED", expected=proof.id)
        assert not ledger.experience.append(access, e2)
        q = ledger.experience.projection(access, target.id)
        assert q["event_counts"]["confirmation"] == 2
        assert q["live_verified_evidence_group_counts"]["confirmation"] == 0
        with pytest.raises(ContractError, match="current verified"):
            ledger.experience.append(access, replace(e2, event_id="stale"))


def test_scope_and_evidence_negative_controls(tmp_path):
    a, b = Access("alice"), Access("bob")
    with KnowledgeLedger(tmp_path / "ledger.sqlite") as ledger:
        target = record(ledger, a, "target")
        private = record(ledger, a, "private", scope="private:alice")
        unverified = record(ledger, a, "hyp", status="HYPOTHESIS")
        with pytest.raises(ContractError):
            ledger.experience.append(a, event(target.id, kind="verified_success"))
        with pytest.raises(ContractError):
            ledger.experience.append(a, event(target.id, kind="confidence", assessment="0.99"))
        for proof in (private, unverified, target):
            with pytest.raises(ContractError):
                ledger.experience.append(a, event(target.id, kind="confirmation",
                    evidence_revision=proof.id, evidence_group="g", verifier="v"))
        assert ledger.experience.append(a, event(private.id))
        with pytest.raises(ContractError):
            ledger.experience.projection(b, private.id)
        with pytest.raises(ContractError):
            ledger.experience.append(b, event(private.id))
        assert not any(ledger.experience.projection(a, target.id)["event_counts"].values())


def test_shared_transaction_rollback_and_immutable_rows(tmp_path):
    db = sqlite3.connect(tmp_path / "shared.sqlite")
    a = Access("alice")
    try:
        ledger = KnowledgeLedger.on_connection(db)
        target = record(ledger, a, "target")
        db.execute("BEGIN IMMEDIATE")
        ledger.experience._append_locked(a, event(target.id))
        with pytest.raises(ContractError, match="nested"):
            ledger.experience.append(a, event(target.id))
        db.rollback()
        assert ledger.experience.projection(a, target.id)["event_counts"]["retrieved"] == 0
        ledger.experience.append(a, event(target.id))
        with pytest.raises(sqlite3.IntegrityError, match="immutable"):
            db.execute("DELETE FROM knowledge_experience_v1")
        db.rollback()
        assert ledger.experience.projection(a, target.id)["event_counts"]["retrieved"] == 1
        ledger.close()
        assert db.execute("PRAGMA quick_check").fetchone() == ("ok",)
    finally:
        db.close()


def test_domain_expert_material_projection_is_exact_and_cold(tmp_path):
    path=tmp_path/'filtered.sqlite';a=Access('alice')
    with KnowledgeLedger(path) as l:
        target=record(l,a,'target');proof=record(l,a,'proof')
        base=event(target.id,kind='causal',evidence_revision=proof.id,evidence_group='one',verifier='checker')
        for e in (base,replace(base,event_id='e2',domain='neural'),
                  replace(base,event_id='e3',expert='peer'),
                  replace(base,event_id='e4',material='material2'),
                  event(target.id,event_id='e5',kind='retrieved')):
            l.experience.append(a,e)
        p=l.experience.projection(a,target.id,domain='formal',expert='expert',material='material1')
        assert p['filters']=={'domain':'formal','expert':'expert','material':'material1'}
        assert p['event_counts']['causal']==p['event_counts']['retrieved']==1
        assert p['live_verified_evidence_group_counts']['causal']==1
        assert l.experience.projection(a,target.id,domain='neural')['event_counts']['causal']==1
        assert l.experience.projection(a,target.id,domain='unknown')['event_counts']['causal']==0
        assert l.experience.projection(a,target.id)['event_counts']['causal']==4
        assert 'filters' not in l.experience.projection(a,target.id)
        with pytest.raises(ContractError,match='budget'):
            l.experience.projection(a,target.id,domain='unknown',max_events=1)
        with pytest.raises(ContractError):l.experience.projection(a,target.id,domain='')
    with KnowledgeLedger(path) as l:
        assert l.experience.projection(a,target.id,**p['filters'])==p
        record(l,a,'proof',status='INVALIDATED',expected=proof.id)
        q=l.experience.projection(a,target.id,**p['filters'])
        assert q['event_counts']['causal']==1
        assert q['live_verified_evidence_group_counts']['causal']==0
        assert q['calibrated_confidence'] is None
