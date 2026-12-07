"""Append-only encoder revision of the exact evolved six-owner state.

No population-spec rewrite, native runtime grant, head modification or
learning. Old grants and receipts retain their original encoder identity.
"""
import json
from pathlib import Path
from .qwen3_fragments import _hash,_hex
from .managed_serial_application import _idle
from .serial_persistent_revision import _raw,MAX_PROOF
from .serial_persistent_runtime import _head_pin
from .serial_six_runtime import baseline_guard,prefix_limits
from .serial_six_continuation import SixContinuation,_lineage
from .serial_shortest_ingress import plan_shortest_ingress,pinned_teacher_payloads
from .serial_perception_migration import encode
from .social_serial import require

CONTRACT="serial-evolved-perception-revision-v1"
EVENT="serial_evolved_perception_event_v1"
HEAD="serial_evolved_perception_head_v1"
SCHEMA={
    EVENT:"CREATE TABLE "+EVENT+"(session TEXT PRIMARY KEY,record TEXT NOT NULL,sha TEXT NOT NULL)",
    HEAD:"CREATE TABLE "+HEAD+"(session TEXT PRIMARY KEY,sha TEXT NOT NULL)"}
INGRESS_PIN="77fd98419f5ccb39957d71e31d860d62f60a32ae18f132f380857cf9dc6b43a9"

def guard(db,extended=False):
    # Include every row, including any unexpected appended receipt/workspace.
    return baseline_guard(db,limits=prefix_limits(db) if extended else None,
                          extension_schema=SCHEMA if extended else {})

def proposal_registry(old,heads,report):
    require(report["outcome"]=="PROPOSED_ONLY" and len(report["proposals"])==1
            and report["original_registry"]==old,"evolved perception exact positive proposal")
    p=report["proposals"][0];slot=p["slot"]
    new=report["proposed_registry"]
    require(p["context"]==26 and slot==17 and p["neutral_in_all_heads"] is True
            and "26" not in old and slot not in old.values() and new=={**old,"26":slot}
            and len(heads)==36 and all(v[0][slot]==0. for v in heads.values())
            and report["proposed_impulse_sha256"]==_hash(["numeric-leading-symbol-registry-v1",new]),
            "evolved perception strictly additive neutral slot")
    return dict(new)

def plan_revision(prior,continuation,teacher,ingress,*,expected_continuation_sha256,
                  expected_ingress_sha256,checkpoint_sha256,authority_sha256):
    for pin in (expected_continuation_sha256,expected_ingress_sha256,checkpoint_sha256,authority_sha256):_hex(pin)
    require(expected_ingress_sha256==INGRESS_PIN and _hash(ingress)==expected_ingress_sha256,
            "evolved perception actual external ingress pin")
    require(type(prior) is SixContinuation,"evolved perception exact predecessor type")
    recomputed=plan_shortest_ingress(prior,continuation,teacher,
                        expected_report_sha256=expected_continuation_sha256,
                        expected_checkpoint_sha256=checkpoint_sha256)
    require(set(ingress)==set(recomputed)|{"actual_segment_files_sha256","actual_segment_stores_unchanged"}
            and all(ingress[k]==v for k,v in recomputed.items())
            and ingress["actual_segment_stores_unchanged"] is True,
            "evolved perception independently recomputed ingress")
    new=proposal_registry(prior.grant["registry"],prior.current_heads,ingress)
    require(guard(prior.live.db)==ingress["source_guard"],"evolved perception exact source guard")
    return {"contract":CONTRACT,"session":prior.session,"revision":1,
            "prior_checkpoint_sha256":checkpoint_sha256,"prior_grant_sha256":prior.pin,
            "population_sha256":prior.grant["population_sha256"],
            "current_heads_sha256":_head_pin(prior.current_heads),"source_guard":ingress["source_guard"],
            "continuation_report_sha256":expected_continuation_sha256,"ingress_sha256":expected_ingress_sha256,
            "authority_sha256":authority_sha256,"old_registry":dict(prior.grant["registry"]),"registry":new,
            "old_impulse_sha256":prior.grant["impulse_sha256"],
            "impulse_sha256":ingress["proposed_impulse_sha256"],"inputs_sha256":ingress["inputs_sha256"],
            "new_symbol":26,"new_slot":17,"native_execution_authorized":False,
            "learning_authorized":False,"admission_authorized":False}

def _separate(live,prior):
    chain,root=_lineage(prior);app=root.admission.view.app
    hosts=[live,*[p.live for p in chain],root.live,root.admission.live,root.admission.view.live,
           root.admission.experiment.host,app.live,app.prior.live,app.original,app.audit]
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(all(paths) and len({Path(p).resolve() for p in paths})==len(paths)
            and len({id(h.db) for h in hosts})==len(paths),"evolved perception independent stores")

def _replan(prior,continuation,teacher,ingress,event):
    return plan_revision(prior,continuation,teacher,ingress,
        expected_continuation_sha256=event["continuation_report_sha256"],
        expected_ingress_sha256=event["ingress_sha256"],checkpoint_sha256=event["prior_checkpoint_sha256"],
        authority_sha256=event["authority_sha256"])

def commit_revision(live,prior,continuation,teacher,ingress,event,*,expected_revision_sha256):
    _idle(live);_separate(live,prior);_hex(expected_revision_sha256)
    require(_hash(event)==expected_revision_sha256 and _replan(prior,continuation,teacher,ingress,event)==event,
            "evolved perception exact authorized revision")
    db=live.db
    require(guard(db)==event["source_guard"],"evolved perception exact baseline copy")
    db.execute("BEGIN IMMEDIATE")
    try:
        require(guard(db)==event["source_guard"],"evolved perception stale baseline")
        for sql in SCHEMA.values():db.execute(sql)
        db.execute("INSERT INTO "+EVENT+" VALUES(?,?,?)",(prior.session,_raw(event),expected_revision_sha256))
        db.execute("INSERT INTO "+HEAD+" VALUES(?,?)",(prior.session,expected_revision_sha256))
        require(guard(db,extended=True)==event["source_guard"],"evolved perception immutable baseline")
        db.commit()
    except BaseException:db.rollback();raise
    return expected_revision_sha256

class EvolvedPerceptionRevision:
    def __init__(self,live,prior,continuation,teacher,ingress,*,expected_revision_sha256):
        _idle(live);_separate(live,prior);_hex(expected_revision_sha256)
        db=live.db
        rows=db.execute("SELECT session,record,sha FROM "+EVENT+" WHERE length(record)<=? LIMIT 2",(MAX_PROOF,)).fetchall()
        require(len(rows)==1 and rows[0][0]==prior.session and rows[0][2]==expected_revision_sha256,
                "evolved perception exact event pin")
        event=json.loads(rows[0][1])
        require(_hash(event)==expected_revision_sha256 and _replan(prior,continuation,teacher,ingress,event)==event,
                "evolved perception exact prior and revision")
        self.live=live;self.prior=prior;self.event=event;self.pin=expected_revision_sha256
        self.checkpoint()

    def checkpoint(self):
        _idle(self.live);e=self.event;db=self.live.db
        require(_hash(e)==self.pin and db.execute("SELECT session,record,sha FROM "+EVENT).fetchall()==
                [(e["session"],_raw(e),self.pin)] and db.execute("SELECT session,sha FROM "+HEAD).fetchall()==
                [(e["session"],self.pin)],"evolved perception exact journal head")
        require(guard(db,extended=True)==e["source_guard"]==guard(self.prior.live.db)
                and self.prior.checkpoint()==e["prior_checkpoint_sha256"]
                and _head_pin(self.prior.current_heads)==e["current_heads_sha256"]
                and self.prior.grant["registry"]==e["old_registry"]
                and self.prior.resources()["resident_bytes"]==0,
                "evolved perception immutable source and current heads")
        return self.pin

    def encode_many(self,payloads):
        self.checkpoint()
        require(type(payloads) is list and 1<=len(payloads)<=2048,"evolved perception bounded inputs")
        return [encode(self.event["registry"],p) for p in payloads]

    def replay(self,episode):
        self.checkpoint()
        return self.prior.replay(episode)
