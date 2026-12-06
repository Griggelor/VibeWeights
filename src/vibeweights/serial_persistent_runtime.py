"""Persistent frozen five-owner CPU runtime, with explicit execution grant.

Same session and third population revision. Actual old and imported head
bases are read-only and preserve their distinct source/audit hash ancestry.
No automatic learning, selection, admission, or implicit reconstruction.
Exclusive trusted host; crash after episode commit but before checkpoint is
a stale checkpoint and fails closed, not silent rollback or retraining.
"""
import json
import math
from collections import Counter
from pathlib import Path

import torch

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash, _hex
from .native_material_registry import _root
from .managed_serial_application import _idle, _weight_cap, _construct, _release, _resident, _episode
from .serial_reactivation_restore import _material_preflight
from .serial_variation_acquisition import AcquiredVariation
from .serial_assimilation import AcquiredReadoutPeer
from .serial_persistent_assimilation import plan_expansion
from .serial_persistent_revision import (_event_row, _source_guard, _validate, _raw,
    PERSISTENT_POLICY, MAX_PROOF)
from .social_revisions import history, historical
from .social_selection import residency_snapshot
from .social_serial_context import ContextGraphPeer, ContextWspPeer
from .social_serial import require, normalize_budget, verify_history, METRICS
from .serial_perception_migration import encode
from .social_learning import SocialPopulation

GRANT = "serial-persistent-frozen-execution-grant-v1"
CHECKPOINT = "serial-persistent-frozen-checkpoint-v1"
TABLE = "serial_persistent_runtime_checkpoints_v1"
APPEND = ("social_episodes_v1", "serial_workspace_receipts_v1")
MAX_NEW = 128
MAX_WORKSPACES = MAX_NEW * 32
_MARKER = object()


def execution_grant(transition, *, authority_sha256, verifier_sha256, oracle_id, max_new_episodes):
    """Host-provided explicit separate execution grant, not a signature."""
    _hex(authority_sha256)
    _hex(verifier_sha256)
    identifier(oracle_id)
    e = transition["event"]
    require(_hash(e) == transition["sha256"] and e["execution_authorized"] is False
            and type(max_new_episodes) is int and 1 <= max_new_episodes <= MAX_NEW,
            "persistent runtime grant scope")
    return {"contract": GRANT, "session": e["session"], "event_sha256": transition["sha256"],
            "population_sha256": e["current"], "authority_sha256": authority_sha256,
            "verifier_sha256": verifier_sha256, "oracle_id": oracle_id,
            "max_new_episodes": max_new_episodes, "authorize_frozen_execution": True,
            "authorize_learning": False}


def _prefix_limits(db):
    return {t: db.execute("SELECT COALESCE(MAX(rowid),0) FROM " + t).fetchone()[0] for t in APPEND}


def _base_rows(plan):
    """Return all 25 bases with actual provenance, not synthetic source updates."""
    old = plan["source_snapshot"]["owners"]
    owners = plan["qualified_population"]["cores"]
    rows = {(o, p): (tuple([0.] * 32), 0, "", "neutral")
            for o in owners for p in ["", *sorted(set(owners) - {o})]}
    for r in plan["migration"]["heads"]:
        rows[r["owner"], r["peer"]] = (tuple(r["weights"]), r["source_revision"],
                                       r["source_sha256"], "source-projected")
    for r in plan["audit"]["new_owner_heads"]:
        rows[r["owner"], r["peer"]] = (tuple(r["weights"]), r["revision"], r["sha256"], "independent-audit")
    require(len(rows) == 25 and set(owners)-set(old) == {"learned"}, "persistent runtime head base topology")
    return rows


def _head_pin(bases):
    return _hash([[o, p, list(w), rev, sha, origin]
                  for (o, p), (w, rev, sha, origin) in sorted(bases.items())])


def validate_population(pop):
    require(type(pop) is PersistentPopulation and pop.width == 32 and pop.output_width == 1
            and Counter(type(p) for p in pop.cores.values()) ==
            Counter({ContextGraphPeer: 1, ContextWspPeer: 3, AcquiredReadoutPeer: 1}),
            "persistent runtime exact managed population")
    receivers = [p for p in pop.cores.values() if type(p) is ContextWspPeer]
    require(len({id(p.receiver) for p in receivers}) == len({id(p.bridge) for p in receivers}) == 3,
            "persistent runtime independent receivers")


def require_prepared(pop, session, episode, impulse, payload, oracle_id, budget, learn,
                     shots, empty_shots, all_active, intervention, exclusions, member_budget,
                     recall, shot_recall, failure_shots):
    g = getattr(pop, "_runtime", None)
    if g is not None and g.get("learning") is not None:
        from .serial_persistent_learning import require_learning
        require_learning(pop,session,episode,learn)
        permitted = g["learn"] is learn
    else:
        permitted = learn is False
    require(type(pop) is PersistentPopulation and g is not None and g["marker"] is _MARKER
            and g["running"] and not g["closed"] and session == pop._session
            and episode == g["episode"] and oracle_id == g["oracle_id"] and budget == g["budget"]
            and permitted and not shots and not empty_shots and not all_active and not failure_shots
            and intervention is None and exclusions is None and member_budget == 5
            and recall is True and shot_recall is False, "persistent runtime explicit frozen execution")
    require(list(impulse) == encode(pop._registry, payload), "persistent runtime exact canonical impulse")
    require(pop.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",
                          (session, episode)).fetchone() is None, "persistent runtime fresh episode required")


def require_residency(pop, state):
    require(type(pop) is PersistentPopulation and state == pop._residency
            and not state["archived"] and not state["important"], "persistent runtime exact inherited residency")


class PersistentPopulation(SocialPopulation):
    def __init__(self, host, peers, plan, chain, event_pin):
        self._session = plan["source_session"]
        self._chain = chain
        self._event_pin = event_pin
        self._registry = dict(plan["migration"]["registry"])
        self._bases = _base_rows(plan)
        self._residency = plan["source_boundary"]["residency"]
        self._runtime = None
        super().__init__(host, peers, width=32, credit_policy=PERSISTENT_POLICY,
                         impulse_source_sha256=plan["migration"]["new_impulse_sha256"])
        require(self.spec == chain[-1][0], "persistent runtime reconstructed exact revision")

    def _bind(self, session):
        require(session == self._session and history(self.db, session) == self._chain
                and _event_row(self.db, session)[1] == self._event_pin,
                "persistent runtime stale population revision")
        return self._chain

    def _head(self, session, owner, peer):
        require(session == self._session and (owner, peer) in self._bases,
                "persistent runtime exact head slot")
        w, rev, sha, _ = getattr(self,"_learning_heads",self._bases)[owner, peer]
        return torch.tensor(w, dtype=torch.float32), rev, sha

    def _update(self, *args, **kwargs):
        if self._runtime is not None and self._runtime.get("learning") is not None:
            from .serial_persistent_learning import stage_update
            return stage_update(self,*args,**kwargs)
        raise ContractError("persistent runtime frozen heads")


def _receipt(db, session, episode, spec, plan, grant, bases):
    row = db.execute("SELECT spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",
                     (session, episode)).fetchone()
    require(row is not None, "persistent runtime missing episode")
    rr = json.loads(row[1])
    require(_hash(rr) == row[2] and rr["spec_sha256"] == row[0] and rr["session"] == session
            and rr["episode"] == episode and rr["population_sha256"] == _hash(spec)
            and rr["oracle_id"] == grant["oracle_id"]
            and rr["residency"] == plan["source_boundary"]["residency"]
            and rr["impulse"] == encode(plan["migration"]["registry"], rr["payload"])
            and not rr["updates"] and not rr["shot_ids"]
            and not any(k in rr for k in ("selection_intervention", "selection_exclusions")),
            "persistent runtime exact frozen receipt")
    verify_history(db, rr, PERSISTENT_POLICY, population_spec=spec)
    serial = rr["serial_causal"]
    require(serial["budget"] == plan["episode_budget"] and serial["initial_heads_sha256"] ==
            _hash([[o, p, rev, sha] for (o,p),(_,rev,sha,_) in sorted(bases.items())]),
            "persistent runtime exact head ancestry and budget")
    totals = dict.fromkeys(METRICS, 0)
    for a in serial["attempts"]:
        require(set(a["contributions"]) == set(a["members"])
                and a["candidate"] == [math.fsum(v[0] for v in a["contributions"].values())],
                "persistent runtime intervention sum")
        for k in METRICS:
            totals[k] += a["usage"][k]
    require(totals == serial["actual"] and all(totals[k] <= serial["planned"][k] <= serial["budget"][k] for k in METRICS)
            and rr["candidate"] == serial["attempts"][-1]["candidate"]
            and rr["verified"] == serial["attempts"][-1]["assessment"]["verified"]
            and rr["released"] == (rr["candidate"] if rr["verified"] else None),
            "persistent runtime actual resource/release receipt")
    return rr, row[2]


def _boundary(db, original, session, chain, event, plan, grant, bases):
    """Revalidate all immutable original rows, bounded appended receipts and workspace suffix."""
    require(history(db, session) == chain and _event_row(db, session)[0] == event
            and residency_snapshot(db, session, chain) == plan["source_boundary"]["residency"],
            "persistent runtime revision/residency")
    limits = _prefix_limits(original)
    require(_source_guard(original, session) == event["source_guard"]
            == _source_guard(db, session, prefix_limits=limits),
            "persistent runtime exact original history prefix")
    require(db.execute("SELECT COUNT(*) FROM social_serial_persistent_expansion_v1").fetchone()[0] == 1,
            "persistent runtime exclusive transition store")
    rows = db.execute("SELECT rowid,session,episode FROM social_episodes_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                      (limits[APPEND[0]], MAX_NEW+1)).fetchall()
    require(len(rows) <= grant["max_new_episodes"], "persistent runtime appended episode bound")
    episodes, expected = [], {}
    for rid, sess, ep in rows:
        require(sess == session, "persistent runtime foreign appended episode")
        rr, pin = _receipt(db, session, ep, chain[-1][0], plan, grant, bases)
        episodes.append([rid, ep, pin])
        for a in rr["serial_causal"]["attempts"]:
            require(a["scope"] not in expected, "persistent runtime duplicate workspace")
            expected[a["scope"]] = a["workspace_sha256"]
    work = db.execute("SELECT rowid,scope,sha FROM serial_workspace_receipts_v1 WHERE rowid>? ORDER BY rowid LIMIT ?",
                      (limits[APPEND[1]], MAX_WORKSPACES+1)).fetchall()
    require(len(work) <= MAX_WORKSPACES and len(work) == len(expected)
            and {scope:sha for _,scope,sha in work} == expected,
            "persistent runtime exact appended workspaces")
    return {"population_sha256": chain[-1][1], "event_sha256": _hash(event),
            "original_guard": event["source_guard"], "head_bases_sha256": _head_pin(bases),
            "historical_episodes": plan["source_boundary"]["episodes"], "new_episodes": len(episodes),
            "episode_suffix_sha256": _hash(episodes), "workspace_suffix_sha256": _hash(work),
            "new_workspaces": len(work)}


class PersistentSerialApplication:
    """Cold constructor; explicit prepare, run, checkpoint, release and restore."""
    def __init__(self, live, original, audit, session, checkpoint, *, expected_event_sha256,
                 expected_plan_sha256, expected_grant_sha256, grant, execution_grant_sha256,
                 oracle_id, verifier_sha256, weight_budget_bytes, _restore_pin=None, **preflight_options):
        for h in (live, original, audit):
            _idle(h)
        dbs = [h.db for h in (live, original, audit)]
        paths = [d.execute("PRAGMA database_list").fetchone()[2] for d in dbs]
        files = [Path(p).resolve() for p in paths if p]
        require(len({id(d) for d in dbs}) == 3 and len(set(files)) == len(files),
                "persistent runtime independent stores")
        self.live, self.original, self.audit, self.session = live, original, audit, session
        self._pop, self._peers, self._child = None, [], None
        self._chain = history(live.db, session)
        old = history(original.db, session)
        require(len(self._chain)==3 and len(old)==2 and self._chain[:2]==old,
                "persistent runtime exact historical revision chain")
        self._event, self._event_pin, self._plan, old_grant = _event_row(live.db, session)
        require(self._event_pin == expected_event_sha256 and self._event["plan_sha256"] == expected_plan_sha256
                and self._event["grant_sha256"] == expected_grant_sha256,
                "persistent runtime external transition pins")
        _validate(self._plan, old_grant, expected_grant_sha256, old[-1][0], self._chain[-1][0], session)
        require(_hash(grant) == execution_grant_sha256 and grant == execution_grant(
            {"event":self._event,"sha256":self._event_pin}, authority_sha256=grant["authority_sha256"],
            verifier_sha256=verifier_sha256, oracle_id=oracle_id, max_new_episodes=grant["max_new_episodes"]),
            "persistent runtime separate execution grant pin")
        self._grant = json.loads(_raw(grant))
        self._grant_pin = execution_grant_sha256
        self._root = _root(preflight_options["material_root"])
        self._child_root = _root(preflight_options["child_root"])
        self._cap = _weight_cap(weight_budget_bytes)
        self._required = self._plan["projected_owned_bytes"]
        require(self._required <= self._cap <= self._plan["weight_budget_bytes"],
                "persistent runtime projected full weight cap")
        actual = plan_expansion(original, audit, session, checkpoint,
                                weight_budget_bytes=self._plan["weight_budget_bytes"], **preflight_options)
        require(actual == self._plan and _hash(actual)==expected_plan_sha256,
                "persistent runtime independent actual preflight")
        self._bases = _base_rows(self._plan)
        self._boundary = self._read_boundary()
        has_checkpoint = live.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(TABLE,)).fetchone()
        existing = has_checkpoint and live.db.execute("SELECT 1 FROM serial_persistent_runtime_checkpoints_v1 WHERE session=? LIMIT 1",(session,)).fetchone()
        require(_restore_pin is _MARKER or (self._boundary["new_episodes"]==0 and not existing),
                "persistent runtime existing journal requires checkpoint restore")

    def _read_boundary(self):
        return _boundary(self.live.db, self.original.db, self.session, self._chain,
                         self._event, self._plan, self._grant, self._bases)

    def resources(self):
        resident = sum(_resident(p) for p in self._peers)
        if self._child is not None:
            resident += sum(v.numel()*v.element_size() for v in self._child.t.values())
        return {"required_bytes":self._required,"resident_bytes":resident,"device":"cpu",
                "scope":"owned persistent CPU payload, not physical allocator peak"}

    def prepare(self):
        _idle(self.live)
        require(self._boundary == self._read_boundary(), "persistent runtime stale checkpoint boundary")
        if self._pop is not None:
            return self.resources()
        materials = self._plan["source_materials"]
        child = self._plan["child"]
        full = sum(r["bytes"] for r in materials)
        require(full+child["bytes"]==self._required<=self._cap,"persistent runtime full cap")
        _material_preflight(self._root,materials,full)
        try:
            self._child = AcquiredVariation(self._child_root,expected_sha256=child["sha256"],
                                           weight_budget_bytes=child["bytes"])
            self._peers = _construct(self._root,materials,full,receiver_count=3)
            self._pop = PersistentPopulation(self.live,[*self._peers,AcquiredReadoutPeer("learned",self._child)],
                                            self._plan,self._chain,self._event_pin)
            require(self._pop._bases == self._bases and self.resources()["resident_bytes"]==self._required,
                    "persistent runtime actual head/material identity")
            return self.resources()
        except BaseException:
            self._release_material()
            raise

    def _release_material(self):
        if self._pop is not None and self._pop._runtime is not None:
            self._pop._runtime["closed"]=True
        _release(self._peers)
        if self._child is not None:
            self._child.t.clear()
        self._pop,self._peers,self._child=None,[],None

    def release(self):
        _idle(self.live)
        try:
            require(self._boundary == self._read_boundary(), "persistent runtime stale release boundary")
        finally:
            self._release_material()
        return self.resources()

    def run(self, episode, payload, oracle, *, seed=0):
        _idle(self.live)
        identifier(episode)
        require(self._pop is not None and self.resources()["resident_bytes"]==self._required,
                "persistent runtime explicit preparation required")
        require(self._boundary == self._read_boundary() and
                self._boundary["new_episodes"] < self._grant["max_new_episodes"],
                "persistent runtime stale or exhausted episode boundary")
        p = list(payload)
        impulse = encode(self._pop._registry,p)
        g = {"marker":_MARKER,"running":True,"closed":False,"episode":episode,
             "oracle_id":self._grant["oracle_id"],"budget":self._plan["episode_budget"]}
        self._pop._runtime = g
        try:
            rr = self._pop.run(self.session,episode,impulse,p,oracle,oracle_id=g["oracle_id"],
                               seed=seed,learn=False,recall=True,member_budget=5,serial_budget=g["budget"])
        finally:
            g["running"]=False
            g["closed"]=True
        r,pin = _receipt(self.live.db,self.session,episode,self._chain[-1][0],self._plan,self._grant,self._bases)
        require(r=={k:v for k,v in rr.items() if k!="historical"} and not rr["historical"],
                "persistent runtime actual fresh receipt")
        next_boundary=self._read_boundary()
        require(next_boundary["new_episodes"]==self._boundary["new_episodes"]+1,
                "persistent runtime append exactly one episode")
        self._boundary=next_boundary
        return {"receipt":r,"receipt_sha256":pin}

    def replay(self, episode):
        _idle(self.live)
        require(self._boundary == self._read_boundary(), "persistent runtime stale replay boundary")
        row=self.live.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?",
                                 (self.session,episode)).fetchone()
        require(row is not None,"persistent runtime replay missing")
        spec,_=historical(self._chain,json.loads(row[0]))
        if spec["credit_policy"]==PERSISTENT_POLICY:
            rr,pin=_receipt(self.live.db,self.session,episode,spec,self._plan,self._grant,self._bases)
        else:
            rr,pin=_episode(self.live.db,self.session,episode,spec)
        return {"receipt":rr,"receipt_sha256":pin,"historical":True}

    def checkpoint(self):
        _idle(self.live)
        require(self._boundary==self._read_boundary(),"persistent runtime stale checkpoint boundary")
        record={"contract":CHECKPOINT,"session":self.session,"event_sha256":self._event_pin,
                "plan_sha256":self._event["plan_sha256"],"execution_grant_sha256":self._grant_pin,
                "weight_budget_bytes":self._cap,"boundary":self._boundary}
        raw,pin=_raw(record),_hash(record)
        db=self.live.db
        db.execute("BEGIN IMMEDIATE")
        try:
            db.execute("CREATE TABLE IF NOT EXISTS serial_persistent_runtime_checkpoints_v1("
                       "session TEXT NOT NULL,sha TEXT NOT NULL,record TEXT NOT NULL,PRIMARY KEY(session,sha))")
            db.execute("INSERT OR IGNORE INTO serial_persistent_runtime_checkpoints_v1 VALUES(?,?,?)",
                       (self.session,pin,raw))
            require(db.execute("SELECT record FROM serial_persistent_runtime_checkpoints_v1 WHERE session=? AND sha=?",
                               (self.session,pin)).fetchone()==(raw,),"persistent runtime checkpoint pin")
            db.commit()
        except BaseException:
            db.rollback()
            raise
        return pin

    @classmethod
    def restore(cls, live, original, audit, session, checkpoint, *, expected_checkpoint_sha256, **opts):
        _hex(expected_checkpoint_sha256)
        _idle(live)
        require(live.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(TABLE,)).fetchone()
                is not None,"persistent runtime checkpoint table missing")
        row=live.db.execute("SELECT record FROM serial_persistent_runtime_checkpoints_v1 "
                            "WHERE session=? AND sha=? AND length(record)<=?",
                            (session,expected_checkpoint_sha256,MAX_PROOF)).fetchone()
        require(row is not None,"persistent runtime checkpoint missing")
        cp=json.loads(row[0])
        require(_hash(cp)==expected_checkpoint_sha256 and cp["contract"]==CHECKPOINT,
                "persistent runtime checkpoint integrity")
        app=cls(live,original,audit,session,checkpoint,_restore_pin=_MARKER,**opts)
        expected={"contract":CHECKPOINT,"session":session,"event_sha256":app._event_pin,
                  "plan_sha256":app._event["plan_sha256"],"execution_grant_sha256":app._grant_pin,
                  "weight_budget_bytes":app._cap,"boundary":app._boundary}
        require(cp==expected,"persistent runtime stale checkpoint")
        return app
