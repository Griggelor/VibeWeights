"""Guarded numeric knowledge admission on the existing ledger, not a new truth owner.

The verifier is an explicitly trusted independent host function, not a model vote.
Legacy raw host writes are NOT secured by this opt-in reference path.
"""
import hashlib
import json
from .abi import ContractError
from .environment import identifier
from .knowledge import integer, vector
from .knowledge_experience import ExperienceEvent


def require(condition, message):
    if not condition:
        raise ContractError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",",":"),
                                     allow_nan=False).encode()).hexdigest()


class GuardedKnowledge:
    def __init__(self, ledger):
        self.ledger = ledger
        self.db = ledger.db
        require(not self.db.in_transaction, "idle guarded knowledge initialization required")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS knowledge_proposal_v1(
            proposal INTEGER PRIMARY KEY REFERENCES knowledge_v1(id),
            scope TEXT NOT NULL, target_key TEXT NOT NULL, target_topic TEXT NOT NULL,
            expected INTEGER REFERENCES knowledge_v1(id));
        CREATE TABLE IF NOT EXISTS knowledge_review_v1(
            review_id TEXT NOT NULL, scope TEXT NOT NULL,
            proposal INTEGER NOT NULL REFERENCES knowledge_proposal_v1(proposal),
            result INTEGER NOT NULL REFERENCES knowledge_v1(id),
            receipt TEXT NOT NULL, PRIMARY KEY(scope,review_id));
        CREATE TRIGGER IF NOT EXISTS knowledge_proposal_no_update_v1
            BEFORE UPDATE ON knowledge_proposal_v1 BEGIN SELECT RAISE(ABORT,'immutable proposal'); END;
        CREATE TRIGGER IF NOT EXISTS knowledge_proposal_no_delete_v1
            BEFORE DELETE ON knowledge_proposal_v1 BEGIN SELECT RAISE(ABORT,'immutable proposal'); END;
        CREATE TRIGGER IF NOT EXISTS knowledge_review_no_update_v1
            BEFORE UPDATE ON knowledge_review_v1 BEGIN SELECT RAISE(ABORT,'immutable review'); END;
        CREATE TRIGGER IF NOT EXISTS knowledge_review_no_delete_v1
            BEFORE DELETE ON knowledge_review_v1 BEGIN SELECT RAISE(ABORT,'immutable review'); END;
        """)

    def _head(self, scope, key):
        row = self.db.execute("SELECT id FROM knowledge_heads_v1 WHERE scope=? AND key=?",
                              (scope,key)).fetchone()
        return row[0] if row else None

    def propose(self, access, *, proposal_id, scope, key, topic, values, source,
                expected=None):
        """Own transaction; an unverified claim never changes the target head."""
        require(not self.db.in_transaction, "nested guarded write")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            return self._propose_locked(access,proposal_id=proposal_id,scope=scope,key=key,
                topic=topic,values=values,source=source,expected=expected)

    def _propose_locked(self, access, *, proposal_id, scope, key, topic, values, source,
                        expected=None):
        """Internal trusted host path; caller owns the IMMEDIATE transaction."""
        require(self.db.in_transaction, "guarded proposal transaction required")
        for x in (proposal_id,scope,key,topic,source):
            identifier(x)
        require(not key.startswith("k2:proposal:"), "reserved proposal namespace")
        require(scope in access.scopes, "guarded scope")
        if expected is not None:
            integer(expected)
        values = vector(values)
        pkey = "k2:proposal:" + digest([scope,key,proposal_id])
        require(self._head(scope,key)==expected,"stale guarded target")
        require(self._head(scope,pkey) is None,"duplicate proposal")
        p = self.ledger._store_locked(access,scope=scope,key=pkey,topic=pkey,
            values=values,source=source,kind="hypothesis",status="HYPOTHESIS")
        self.db.execute("INSERT INTO knowledge_proposal_v1 VALUES(?,?,?,?,?)",
                        (p.id,scope,key,topic,expected))
        return p

    def review(self, access, *, review_id, proposal, evidence, evidence_group,
               verifier_id, verifier, disposition):
        """Own transaction for evidence-gated review."""
        require(not self.db.in_transaction,"nested guarded write")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            return self._review_locked(access,review_id=review_id,proposal=proposal,
                evidence=evidence,evidence_group=evidence_group,verifier_id=verifier_id,
                verifier=verifier,disposition=disposition)

    def _review_locked(self, access, *, review_id, proposal, evidence, evidence_group,
                       verifier_id, verifier, disposition, source_parents=()):
        """Internal path: trusted independent host verifier in caller transaction.

        The verifier must return exactly True. This is not a generic empirical
        independence proof. Caller owns commit/rollback for the whole intake.
        """
        require(self.db.in_transaction,"guarded review transaction required")
        for x in (review_id,evidence_group,verifier_id):
            identifier(x)
        integer(proposal); integer(evidence)
        require(disposition in ("VERIFIED","UNCERTAIN","CONFLICTED","INVALIDATED"),
                "guarded disposition")
        require(callable(verifier),"independent verifier required")
        require(type(source_parents) is tuple and len(source_parents)<=63 and len(set(source_parents))==len(source_parents),"guarded source parent contract")
        for rid in source_parents:integer(rid)
        require(not source_parents or disposition=="VERIFIED","guarded source parents require verification")
        p = self.ledger.read(proposal,access)
        row = self.db.execute("SELECT scope,target_key,target_topic,expected FROM knowledge_proposal_v1 WHERE proposal=?",
                              (proposal,)).fetchone()
        require(row is not None and row[0]==p.scope,"guarded proposal binding")
        scope,key,topic,expected = row
        request = {"proposal":proposal,"evidence":evidence,"evidence_group":evidence_group,
                   "verifier":verifier_id,"disposition":disposition}
        if source_parents:request["source_parents"]=list(source_parents)
        replay = self.db.execute("SELECT result,receipt FROM knowledge_review_v1 WHERE scope=? AND review_id=?",
                                 (scope,review_id)).fetchone()
        if replay is not None:
            require(json.loads(replay[1])["request"]==request,"guarded review id conflict")
            return self.ledger.read(replay[0],access)
        require(p.status=="HYPOTHESIS" and self._head(scope,p.key)==p.id,
                "current hypothesis required")
        require(self._head(scope,key)==expected,"stale guarded target")
        old = self.ledger.read(expected,access) if expected is not None else None
        if disposition!="VERIFIED":
            require(old is not None and old.status=="VERIFIED","live verified target required")
        proof = self.ledger.current_verified(evidence,access)
        require(proof.scope in ("global",scope),"guarded proof scope")
        require(proof.id not in (p.id,expected) and proof.source != p.source,
                "separate proof origin required")
        if source_parents:
            require(proof.parents==source_parents and proof.id not in source_parents,
                    "guarded proof source parent binding")
        if old is not None:
            require(old.topic==topic,"guarded topic cannot change")
        require(verifier(p,old,proof,disposition) is True,"independent review refused")
        values = p.values if disposition=="VERIFIED" else old.values
        r = self.ledger._store_locked(access,scope=scope,key=key,topic=topic,
            values=values,source="k2:"+digest([scope,review_id]),kind="semantic",
            status=disposition,expected=expected,parents=source_parents+(proof.id,))
        # A proof depending on the replaced head cannot justify replacing it.
        self.ledger.current_verified(proof.id,access)
        if disposition=="VERIFIED":
            self.ledger.current_verified(r.id,access)
        kind = {"VERIFIED":"confirmation","UNCERTAIN":"doubt",
                "CONFLICTED":"contradiction","INVALIDATED":"refutation"}[disposition]
        event = ExperienceEvent("k2:"+digest([scope,review_id]),r.id if disposition=="VERIFIED" else old.id,
                    review_id,verifier_id,"host-review",kind,topic,
                    evidence_revision=proof.id,evidence_group=evidence_group,verifier=verifier_id)
        self.ledger.experience._append_locked(access,event)
        receipt = {"request":request,"old":expected,"result":r.id,"target":key,
                   "proof_revision":proof.id}
        self.db.execute("INSERT INTO knowledge_review_v1 VALUES(?,?,?,?,?)",
                        (review_id,scope,p.id,r.id,json.dumps(receipt,sort_keys=True)))
        return r
