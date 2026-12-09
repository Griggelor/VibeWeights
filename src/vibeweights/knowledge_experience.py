"""Revision-bound, append-only experience on the existing KnowledgeLedger connection.

Trusted host observations, not a truth score, autonomous verifier or security sandbox.
An evidence group is a declared common-origin cluster, not proof of independence.
"""
from dataclasses import dataclass, asdict
import json
import time

from .abi import ContractError
from .environment import identifier

KINDS = (
    "opportunity", "retrieved", "used", "causal", "verified_success", "failure",
    "unknown_outcome", "confirmation", "doubt", "contradiction", "refutation",
    "clarification_open", "clarification_resolved", "relevance", "confidence",
)
EVIDENTIAL = frozenset(("causal", "verified_success", "failure", "confirmation",
                        "doubt", "contradiction", "refutation", "clarification_resolved"))
RELEVANCE = frozenset(("usefulness", "dependency", "rare", "critical", "core"))


@dataclass(frozen=True)
class ExperienceEvent:
    event_id: str
    revision: int
    episode: str
    expert: str
    material: str
    kind: str
    domain: str
    evidence_revision: int | None = None
    evidence_group: str | None = None
    verifier: str | None = None
    relevance: str | None = None
    # Calibrated probability is deliberately not inferred from these observations.
    assessment: str | None = None

    def validate(self):
        from .knowledge import integer
        for value in (self.event_id, self.episode, self.expert, self.material, self.domain):
            identifier(value)
        integer(self.revision)
        if self.kind not in KINDS:
            raise ContractError("experience kind")
        if self.kind in EVIDENTIAL:
            if self.evidence_revision is None or self.evidence_group is None or self.verifier is None:
                raise ContractError("experience evidence required")
        elif any(v is not None for v in (self.evidence_revision, self.evidence_group, self.verifier)):
            raise ContractError("unexpected evidence fields")
        if self.evidence_revision is not None:
            integer(self.evidence_revision)
            if self.evidence_revision == self.revision:
                raise ContractError("experience self evidence")
            identifier(self.evidence_group)
            identifier(self.verifier)
        if self.kind == "relevance":
            if self.relevance not in RELEVANCE:
                raise ContractError("experience relevance")
        elif self.relevance is not None:
            raise ContractError("unexpected relevance")
        if self.kind == "confidence":
            if self.assessment not in ("unknown", "uncalibrated"):
                raise ContractError("numeric confidence requires a separate calibration contract")
        elif self.assessment is not None:
            raise ContractError("unexpected assessment")


class ExperienceIndex:
    def __init__(self, ledger):
        self.ledger = ledger
        self.db = ledger.db
        if self.db.in_transaction:
            raise ContractError("idle experience initialization required")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS knowledge_experience_v1(
            scope TEXT NOT NULL, event_id TEXT NOT NULL,
            revision INTEGER NOT NULL REFERENCES knowledge_v1(id),
            payload TEXT NOT NULL, created_ns INTEGER NOT NULL,
            PRIMARY KEY(scope,event_id));
        CREATE INDEX IF NOT EXISTS knowledge_experience_revision_v1
            ON knowledge_experience_v1(revision,created_ns,event_id);
        CREATE TRIGGER IF NOT EXISTS knowledge_experience_no_update_v1
            BEFORE UPDATE ON knowledge_experience_v1
            BEGIN SELECT RAISE(ABORT,'immutable experience event'); END;
        CREATE TRIGGER IF NOT EXISTS knowledge_experience_no_delete_v1
            BEFORE DELETE ON knowledge_experience_v1
            BEGIN SELECT RAISE(ABORT,'immutable experience event'); END;
        """)

    def append(self, access, event):
        """Own transaction, exactly idempotent on scope/event_id; no head mutation."""
        if self.db.in_transaction:
            raise ContractError("nested public experience write")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            return self._append_locked(access, event)

    def _append_locked(self, access, event):
        """Internal path for an existing trusted IMMEDIATE transaction."""
        if not self.db.in_transaction or type(event) is not ExperienceEvent:
            raise ContractError("experience transaction/event required")
        event.validate()
        target = self.ledger.read(event.revision, access)
        payload = json.dumps(asdict(event), sort_keys=True, separators=(",", ":"), allow_nan=False)
        old = self.db.execute(
            "SELECT revision,payload FROM knowledge_experience_v1 WHERE scope=? AND event_id=?",
            (target.scope, event.event_id)).fetchone()
        if old is not None:
            if old != (target.id, payload):
                raise ContractError("experience idempotency conflict")
            return False
        if event.evidence_revision is not None:
            evidence = self.ledger.read(event.evidence_revision, access)
            if evidence.scope not in ("global", target.scope):
                raise ContractError("experience source scope cannot be widened")
            # A claimed successful verification must at least reference a live
            # verified record. This is necessary, not sufficient, for causality.
            if event.kind in ("verified_success", "confirmation", "causal"):
                self.ledger.current_verified(evidence.id, access)
        self.db.execute("INSERT INTO knowledge_experience_v1 VALUES(?,?,?,?,?)",
                        (target.scope, event.event_id, target.id, payload, time.time_ns()))
        return True

    def projection(self, access, revision, *, max_events=10000, domain=None, expert=None, material=None,
                   correlate=False, max_lineage=4096):
        """Reconstruct counts without treating repetitions or usage as truth.

        Explicitly bounded; never silently truncate. Correlated group counts
        are upper bounds, not statistically independent samples. Optional exact
        domain/expert/material filters apply after validating the bounded event
        stream; max_events bounds all scanned events, not just matching ones.
        """
        from .knowledge import integer
        integer(max_events, 1, 100000)
        if type(correlate) is not bool:
            raise ContractError('experience correlation policy')
        integer(max_lineage, 1, 100000)
        filters = {k: identifier(v) for k,v in (("domain",domain),("expert",expert),("material",material)) if v is not None}
        target = self.ledger.read(revision, access)
        rows = self.db.execute(
            "SELECT payload,created_ns FROM knowledge_experience_v1 "
            "WHERE scope=? AND revision=? ORDER BY created_ns,event_id LIMIT ?",
            (target.scope, target.id, max_events+1)).fetchall()
        if len(rows) > max_events:
            raise ContractError("experience projection budget exceeded")
        counts = {k: 0 for k in KINDS}
        units = {k: set() for k in KINDS}
        groups = {k: set() for k in EVIDENTIAL}
        live_groups = {k: set() for k in EVIDENTIAL}
        evidence_ids = {k: set() for k in EVIDENTIAL}
        relevance = set()
        last_use = last_check = None
        correlation_events = []
        live_evidence_ids = {k: set() for k in EVIDENTIAL}
        for payload, created in rows:
            e = ExperienceEvent(**json.loads(payload))
            e.validate()
            if e.revision != target.id:
                raise ContractError("experience revision binding")
            if correlate and e.kind in EVIDENTIAL:
                correlation_events.append(e)
            if any(getattr(e,k)!=v for k,v in filters.items()):
                continue
            counts[e.kind] += 1
            units[e.kind].add((e.episode, e.expert, e.domain))
            if e.kind in EVIDENTIAL:
                groups[e.kind].add(e.evidence_group)
                evidence_ids[e.kind].add(e.evidence_revision)
                try:
                    self.ledger.current_verified(e.evidence_revision, access)
                except ContractError:
                    pass
                else:
                    live_groups[e.kind].add(e.evidence_group)
                    live_evidence_ids[e.kind].add(e.evidence_revision)
                last_check = created
            if e.kind in ("retrieved", "used", "causal", "verified_success", "failure", "unknown_outcome"):
                last_use = created
            if e.relevance is not None:
                relevance.add(e.relevance)
        result = {
            "revision": target.id, "status": target.status,
            "event_counts": counts,
            "distinct_episode_expert_domain_counts": {k: len(v) for k,v in units.items()},
            "distinct_evidence_revision_counts": {k: len(v) for k,v in evidence_ids.items()},
            "declared_evidence_group_counts": {k: len(v) for k,v in groups.items()},
            "live_verified_evidence_group_counts": {k: len(v) for k,v in live_groups.items()},
            "relevance_tags": sorted(relevance),
            "last_use_ns": last_use, "last_check_ns": last_check,
            "calibrated_confidence": None,
        }
        if filters:result["filters"]=filters
        if correlate:
            from .experience_correlation import correlated_groups
            result["correlation"] = correlated_groups(self.ledger, access, target.scope,
                correlation_events, evidence_ids, live_evidence_ids, max_lineage=max_lineage)
        return result
