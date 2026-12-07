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
            scope TEXT NOT NULL, target_key TEXT NOT NULL,
            expected INTEGER REFERENCES knowledge_v1(id));
        CREATE TABLE IF NOT EXISTS knowledge_review_v1(
            review_id TEXT NOT NULL, scope TEXT NOT NULL,
            proposal INTEGER NOT NULL REFERENCES knowledge_proposal_v1(proposal),
            result INTEGER NOT NULL REFERENCES knowledge_v1(id),
            receipt TEXT NOT NULL, PRIMARY KEY(scope,review_id));
        """)

    def _head(self, scope, key):
        row = self.db.execute("SELECT id FROM knowledge_heads_v1 WHERE scope=? AND key=?",
                              (scope,key)).fetchone()
        return row[0] if row else None

    def propose(self, access, *, proposal_id, scope, key, topic, values, source,
                expected=None):
        """Unverified counterclaims always have a separate key and no truth authority."""
        for x in (proposal_id,scope,key,topic,source):
            identifier(x)
        require(not key.startswith("k2:proposal:"), "reserved proposal namespace")
        require(scope in access.scopes, "guarded scope")
        if expected is not None:
            integer(expected)
        values = vector(values)
        pkey = "k2:proposal:" + digest([scope,key,proposal_id])
        require(not self.db.in_transaction, "nested guarded write")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            require(self._head(scope,key)==expected,"stale guarded target")
            require(self._head(scope,pkey) is None,"duplicate proposal")
            p = self.ledger._store_locked(access,scope=scope,key=pkey,topic=pkey,
                values=values,source=source,kind="hypothesis",status="HYPOTHESIS")
            self.db.execute("INSERT INTO knowledge_proposal_v1 VALUES(?,?,?,?)",
                            (p.id,scope,key,expected))
            # The proposed topic is not the searchable VERIFIED topic.
            # Bind it into a separate immutable proposal metadata record.
            meta_key = pkey+":topic"
            self.ledger._store_locked(access,scope=scope,key=meta_key,topic=topic,
                values=(p.id,),source=source,kind="hypothesis",status="HYPOTHESIS")
            return p

    def review(self, access, *, review_id, proposal, evidence, evidence_group,
               verifier_id, verifier, disposition):
        """Atomically verify admission OR mark an existing claim disputed.

        verifier(proposal_record, old_record_or_None, evidence_record, disposition)
        must return exactly True. This is a bounded host trust boundary; it cannot
        establish empirical independence or generic semantic truth by itself.
        """
        for x in (review_id,evidence_group,verifier_id):
            identifier(x)
        integer(proposal); integer(evidence)
        require(disposition in ("VERIFIED","UNCERTAIN","CONFLICTED","INVALIDATED"),
                "guarded disposition")
        require(callable(verifier),"independent verifier required")
        require(not self.db.in_transaction,"nested guarded write")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            p = self.ledger.read(proposal,access)
            row = self.db.execute("SELECT scope,target_key,expected FROM knowledge_proposal_v1 WHERE proposal=?",
                                  (proposal,)).fetchone()
            require(row is not None and row[0]==p.scope,"guarded proposal binding")
            scope,key,expected = row
            request = {"proposal":proposal,"evidence":evidence,"evidence_group":evidence_group,
                       "verifier":verifier_id,"disposition":disposition}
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
            meta = self.ledger.read(self._head(scope,p.key+":topic"),access)
            require(meta.status=="HYPOTHESIS" and meta.values==(p.id,),
                    "guarded topic binding")
            if old is not None:
                require(old.topic==meta.topic,"guarded topic cannot change")
            require(verifier(p,old,proof,disposition) is True,"independent review refused")
            values = p.values if disposition=="VERIFIED" else old.values
            r = self.ledger._store_locked(access,scope=scope,key=key,topic=meta.topic,
                values=values,source="k2:"+digest([scope,review_id]),kind="semantic",
                status=disposition,expected=expected,parents=(proof.id,))
            # A proof depending on the replaced head cannot justify replacing it.
            self.ledger.current_verified(proof.id,access)
            if disposition=="VERIFIED":
                self.ledger.current_verified(r.id,access)
            kind = {"VERIFIED":"confirmation","UNCERTAIN":"doubt",
                    "CONFLICTED":"contradiction","INVALIDATED":"refutation"}[disposition]
            event = ExperienceEvent("k2:"+digest([scope,review_id]),r.id if disposition=="VERIFIED" else old.id,
                        review_id,verifier_id,"host-review",kind,meta.topic,
                        evidence_revision=proof.id,evidence_group=evidence_group,verifier=verifier_id)
            self.ledger.experience._append_locked(access,event)
            receipt = {"request":request,"old":expected,"result":r.id,"target":key,
                       "proof_revision":proof.id}
            self.db.execute("INSERT INTO knowledge_review_v1 VALUES(?,?,?,?,?)",
                            (review_id,scope,p.id,r.id,json.dumps(receipt,sort_keys=True)))
            return r
