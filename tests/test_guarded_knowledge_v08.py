from dataclasses import replace
import pytest

from vibeweights.abi import ContractError
from vibeweights.knowledge import Access, KnowledgeLedger


def store(l,a,key,values=(1,),*,source="independent-source",parents=(),scope="global",status="VERIFIED"):
    return l.store(a,scope=scope,key=key,topic="facts",values=values,
                   source=source,parents=parents,status=status)


def propose(l,a,proposal_id,key,values,expected=None):
    return l.guarded.propose(a,proposal_id=proposal_id,scope="global",key=key,
        topic="facts",values=values,source="model-proposal",expected=expected)


def review(l,a,p,proof,disposition="VERIFIED",rid="review1",verifier=None):
    if verifier is None:
        def verifier(candidate,old,evidence,decision):
            return evidence.values==candidate.values and (
                decision=="VERIFIED" or (old is not None and old.values!=candidate.values))
    return l.guarded.review(a,review_id=rid,proposal=p.id,evidence=proof.id,
        evidence_group="source-group",verifier_id="independent-checker",
        verifier=verifier,disposition=disposition)


def test_fast_track_immediate_and_cold_without_use(tmp_path):
    a=Access("alice")
    path=tmp_path/"facts.sqlite"
    with KnowledgeLedger(path) as l:
        proof=store(l,a,"proof",(7,))
        p=propose(l,a,"p","target",(7,))
        assert p.status=="HYPOTHESIS"
        assert p.id not in l.search(a,topic="facts")
        r=review(l,a,p,proof)
        assert r.values==(7,) and l.current_verified(r.id,a)==r
        assert r.id in l.search(a,topic="facts")
        counts=l.experience.projection(a,r.id)["event_counts"]
        assert counts["confirmation"]==1 and counts["retrieved"]==counts["verified_success"]==0
        assert review(l,a,p,proof)==r
        with pytest.raises(ContractError,match="review id"):
            review(l,a,p,proof,disposition="INVALIDATED")
    with KnowledgeLedger(path) as l:
        assert l.current_verified(r.id,a)==r
        assert l.experience.projection(a,r.id)["event_counts"]["confirmation"]==1


def test_repetition_does_not_replace_core_and_refutation_blocks_dependents(tmp_path):
    a=Access("alice")
    with KnowledgeLedger(tmp_path/"facts.sqlite") as l:
        target=store(l,a,"target",(1,))
        dependent=store(l,a,"dependent",(3,),parents=(target.id,))
        bad=store(l,a,"wrong-evidence",(9,),status="HYPOTHESIS")
        for i in range(5):
            p=propose(l,a,"proposal"+str(i),"target",(2,),target.id)
            assert l.current_verified(target.id,a)==target
        with pytest.raises(ContractError):
            review(l,a,p,bad,disposition="INVALIDATED")
        assert l.current_verified(dependent.id,a)==dependent
        proof=store(l,a,"refutation",(2,))
        with pytest.raises(ContractError,match="refused"):
            review(l,a,p,proof,disposition="INVALIDATED",verifier=lambda *_:False)
        assert l.current_verified(target.id,a)==target
        r=review(l,a,p,proof,disposition="INVALIDATED")
        assert r.status=="INVALIDATED" and r.previous==target.id
        assert l.read(target.id,a)==target
        for stale in (target,dependent):
            with pytest.raises(ContractError):
                l.current_verified(stale.id,a)
        assert target.id not in l.search(a,topic="facts")
        assert l.experience.projection(a,target.id)["event_counts"]["refutation"]==1
        with pytest.raises(ContractError,match="stale"):
            review(l,a,p,proof,rid="another")
        p2=propose(l,a,"new","target",(2,),r.id)
        new=review(l,a,p2,proof,rid="fresh")
        assert l.current_verified(new.id,a).values==(2,)
        with pytest.raises(ContractError):
            l.current_verified(dependent.id,a)


def test_proof_dependency_scope_and_rollback(tmp_path):
    a=Access("alice")
    with KnowledgeLedger(tmp_path/"facts.sqlite") as l:
        target=store(l,a,"target")
        p=propose(l,a,"p","target",(2,),target.id)
        circular=store(l,a,"circular",(2,),parents=(target.id,))
        private=store(l,a,"private-proof",(2,),scope="private:alice")
        for proof in (circular,private):
            with pytest.raises(ContractError):
                review(l,a,p,proof)
            assert l.current_verified(target.id,a)==target
            assert l.db.execute("SELECT COUNT(*) FROM knowledge_review_v1").fetchone()==(0,)
        proof=store(l,a,"valid-proof",(2,))
        # Force failure after the canonical head write: whole transaction rolls back.
        l.db.execute("CREATE TRIGGER reject_review BEFORE INSERT ON knowledge_review_v1 "
                     "BEGIN SELECT RAISE(ABORT,'injected review failure'); END;")
        import sqlite3
        with pytest.raises(sqlite3.IntegrityError,match="injected"):
            review(l,a,p,proof)
        assert l.current_verified(target.id,a)==target
        assert l.db.execute("SELECT COUNT(*) FROM knowledge_experience_v1").fetchone()==(0,)
        l.db.execute("DROP TRIGGER reject_review")
        assert review(l,a,p,proof).values==(2,)


def test_internal_guarded_source_parents_are_proof_bound(tmp_path):
    a=Access("alice")
    with KnowledgeLedger(tmp_path/"lineage.sqlite") as l:
        x=store(l,a,"x");y=store(l,a,"y");z=store(l,a,"unrelated")
        p=propose(l,a,"claim","target",(7,))
        proof=store(l,a,"proof",(7,),parents=(x.id,y.id))
        def commit(parents):
            with l.db:
                l.db.execute("BEGIN IMMEDIATE")
                return l.guarded._review_locked(a,review_id="review",proposal=p.id,evidence=proof.id,
                    evidence_group="one-source",verifier_id="checker",verifier=lambda *_:True,
                    disposition="VERIFIED",source_parents=parents)
        for parents in ((x.id,z.id),(y.id,x.id),(x.id,)):
            with pytest.raises(ContractError,match="source parent binding"):commit(parents)
        assert l.db.execute("SELECT COUNT(*) FROM knowledge_review_v1").fetchone()==(0,)
        r=commit((x.id,y.id))
        assert r.parents==(x.id,y.id,proof.id)
        assert commit((x.id,y.id))==r
        with pytest.raises(ContractError,match="review id conflict"):commit(())
        assert l.experience.projection(a,r.id)["event_counts"]["confirmation"]==1
