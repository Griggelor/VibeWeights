"""Proof-bound experimental fork retaining original frozen social heads.

This is NOT a live revision of the managed source. Source heads are read-only
observations, not copied SGD updates in a new session. The new owner alone
may learn local heads from actual practice. All owner selection, recruitment,
native kernels and causal intervention mechanics remain unchanged.
"""
import json
import math
import torch

from .qwen3_fragments import _hash,_hex
from .environment import identifier
from .social_serial import ASSIMILATION_POLICY,require
from .social_learning import SocialPopulation
from .social_revisions import history
from .serial_local_variation import _context
from .serial_assimilation import prepare_experiment
from .managed_serial_application import _idle,IMPULSE

SNAPSHOT="serial-inherited-head-snapshot-v1"
FORK="serial-inherited-experimental-fork-v1"
TABLE="serial_inherited_forks_v1"


def _keys(owners):
    return [(o,p) for o in sorted(owners) for p in ["",*sorted(set(owners)-{o})]]


def validate_snapshot(snapshot,pin):
    _hex(pin)
    require(type(snapshot) is dict and _hash(snapshot)==pin and set(snapshot)=={
        "contract","session","checkpoint","authorization_sha256","boundary","owners","heads"
    } and snapshot["contract"]==SNAPSHOT,"inherited snapshot identity")
    identifier(snapshot["session"]);_hex(snapshot["checkpoint"]);_hex(snapshot["authorization_sha256"])
    owners=snapshot["owners"];boundary=snapshot["boundary"]
    require(type(owners) is dict and len(owners)==4 and type(boundary) is dict
        and type(boundary["head_revisions"]) is int and boundary["head_revisions"]>0,
        "inherited snapshot source topology")
    for k,v in owners.items():identifier(k);_hex(v)
    _hex(boundary["head_chain_sha256"]);_hex(boundary["population_sha256"])
    rows=snapshot["heads"]
    require(type(rows) is list and [(x["owner"],x["peer"]) for x in rows]==_keys(owners),
        "inherited snapshot complete head slots")
    for row in rows:
        require(set(row)=={"owner","peer","revision","episode","previous","weights","sha256"}
            and type(row["revision"]) is int and 0<=row["revision"]<=boundary["head_revisions"]
            and type(row["weights"]) is list and len(row["weights"])==32
            and all(type(x) in (float,int) and math.isfinite(x) for x in row["weights"]),
            "inherited snapshot head schema")
        if row["revision"]:
            identifier(row["episode"]);_hex(row["sha256"])
            if row["revision"]>1:_hex(row["previous"])
            else:require(row["previous"]=="","inherited snapshot initial ancestry")
            require(_hash([snapshot["session"],row["owner"],row["peer"],row["revision"],
                row["episode"],row["previous"],row["weights"]])==row["sha256"],
                "inherited snapshot head digest")
        else:
            require(row["episode"]==row["previous"]==row["sha256"]=="" and
                row["weights"]==[0.]*32,"inherited snapshot neutral absent head")
    require(sum(r["revision"] for r in rows)==boundary["head_revisions"],
        "inherited snapshot complete revision count")
    return {(r["owner"],r["peer"]):r for r in rows}


def capture_snapshot(source,session,checkpoint,authorization_sha256):
    """Read actual exact current checkpoint, including all historical updates."""
    chain,_,boundary,_=_context(source,session,checkpoint,authorization_sha256)
    spec=chain[-1][0];owners=spec["cores"]
    require(spec["width"]==32 and spec["impulse_source_sha256"]==IMPULSE,
        "inherited snapshot exact impulse ABI")
    rows=[]
    for o,p in _keys(owners):
        latest=source.db.execute("SELECT revision,episode,previous,weights,sha FROM social_heads_v1 "
            "WHERE session=? AND owner=? AND peer=? ORDER BY revision DESC LIMIT 1",(session,o,p)).fetchone()
        rev,ep,prior,w,sha=latest or (0,"","",json.dumps([0.]*32),"")
        rows.append({"owner":o,"peer":p,"revision":rev,"episode":ep,"previous":prior,
            "weights":json.loads(w),"sha256":sha})
    result={"contract":SNAPSHOT,"session":session,"checkpoint":checkpoint,
        "authorization_sha256":authorization_sha256,"boundary":boundary,"owners":owners,"heads":rows}
    validate_snapshot(result,_hash(result))
    require(_context(source,session,checkpoint,authorization_sha256)[2]==boundary,
        "inherited snapshot source changed")
    return result


def _verify_record(record,pin,spec,session):
    _hex(pin)
    fields={"contract","session","population_sha256","snapshot_sha256","snapshot","acquisition_sha256"}
    require(type(record) is dict and _hash(record)==pin and set(record) in (fields,fields|{"migration","migration_sha256"})
        and record["contract"]==FORK and record["session"]==session and
        record["population_sha256"]==_hash(spec) and spec["credit_policy"]==ASSIMILATION_POLICY,
        "inherited fork identity")
    _hex(record["acquisition_sha256"])
    snap=record["snapshot"];heads=validate_snapshot(snap,record["snapshot_sha256"])
    require(all(spec["cores"].get(k)==v for k,v in snap["owners"].items())
        and len(set(spec["cores"])-set(snap["owners"]))<=1,
        "inherited fork exact retained owners")
    if "migration" in record:
        from .serial_perception_runtime import validate_projection
        validate_projection(snap,record["snapshot_sha256"],record["migration"],record["migration_sha256"])
        require(spec["impulse_source_sha256"]==record["migration"]["new_impulse_sha256"],
            "inherited fork migrated impulse identity")
    else:
        require(spec.get("impulse_source_sha256")==IMPULSE,"inherited fork original impulse identity")
    return heads


class InheritedPopulation(SocialPopulation):
    def __init__(self,host,cores,record,pin):
        self._fork_record=json.loads(json.dumps(record,allow_nan=False))
        self._migration=self._fork_record.get("migration")
        if self._migration is not None:
            from .serial_perception_runtime import validate_projection
            validate_projection(self._fork_record["snapshot"],self._fork_record["snapshot_sha256"],
                self._migration,self._fork_record["migration_sha256"])
        identity=IMPULSE if self._migration is None else self._migration["new_impulse_sha256"]
        super().__init__(host,cores,width=32,credit_policy=ASSIMILATION_POLICY,impulse_source_sha256=identity)
        self._fork_pin=pin
        self._inherited=_verify_record(self._fork_record,pin,self.spec,record["session"])
        self.inherited_owners=frozenset(record["snapshot"]["owners"])
        self._projected={} if self._migration is None else {
            (r["owner"],r["peer"]):r["weights"] for r in self._migration["heads"]}

    def _bind(self,session):
        require(session==self._fork_record["session"],"inherited fork session")
        stored=self.db.execute("SELECT record,sha FROM serial_inherited_forks_v1 WHERE session=?",(session,)).fetchone()
        require(stored is not None and stored[1]==self._fork_pin and json.loads(stored[0])==self._fork_record,
            "inherited fork persisted provenance")
        _verify_record(self._fork_record,self._fork_pin,self.spec,session)
        require(not any(o in self.inherited_owners for o, in self.db.execute(
            "SELECT DISTINCT owner FROM social_heads_v1 WHERE session=?",(session,))),
            "inherited fork forbidden old-owner update")
        return super()._bind(session)

    def _head(self,session,owner,peer):
        require(session==self._fork_record["session"],"inherited fork session")
        if owner in self.inherited_owners:
            row=self._inherited.get((owner,peer))
            if row is None:return torch.zeros(32,dtype=torch.float32),0,""
            w=self._projected.get((owner,peer),row["weights"])
            return torch.tensor(w,dtype=torch.float32),row["revision"],row["sha256"]
        return super()._head(session,owner,peer)

    def _update(self,session,episode,owner,peer,x,reward,lr):
        require(owner not in self.inherited_owners,"inherited fork old heads frozen")
        return super()._update(session,episode,owner,peer,x,reward,lr)


def prepare_inherited_experiment(host,source,source_session,checkpoint,*,expected_snapshot_sha256,
                                 migration=None,expected_migration_sha256=None,**opts):
    """Exact source snapshot + dev199 qualification; no source mutation."""
    _idle(host);_idle(source)
    snapshot=capture_snapshot(source,source_session,checkpoint,opts["authorization_sha256"])
    validate_snapshot(snapshot,expected_snapshot_sha256)
    require((migration is None)==(expected_migration_sha256 is None),"inherited migration paired pins")
    if migration is not None:
        from .serial_perception_runtime import validate_projection
        from .serial_perception_migration import plan
        validate_projection(snapshot,expected_snapshot_sha256,migration,expected_migration_sha256)
        require(plan(source,source_session,checkpoint,opts["authorization_sha256"],
            expected_snapshot_sha256=expected_snapshot_sha256)==migration,"inherited actual migration readback")
    session=opts["session"];db=host.db
    app=None
    try:
        # Existing independently qualified material, authority and caps.
        app=prepare_experiment(host,source,source_session,checkpoint,**opts)
        original=app.pop
        spec=dict(original.spec)
        if migration is not None:spec["impulse_source_sha256"]=migration["new_impulse_sha256"]
        record={"contract":FORK,"session":session,"population_sha256":_hash(spec),
            "snapshot_sha256":expected_snapshot_sha256,"snapshot":snapshot,
            "acquisition_sha256":_hash(app.report)}
        if migration is not None:record.update(migration=migration,migration_sha256=expected_migration_sha256)
        pin=_hash(record)
        pop=InheritedPopulation(host,list(original.cores.values()),record,pin)
        db.execute("BEGIN IMMEDIATE")
        try:
            require(not history(db,session),"inherited fork fresh session")
            db.execute("CREATE TABLE IF NOT EXISTS serial_inherited_forks_v1("
                "session TEXT PRIMARY KEY,record TEXT NOT NULL,sha TEXT NOT NULL)")
            require(db.execute("SELECT 1 FROM serial_inherited_forks_v1 WHERE session=?",(session,)).fetchone() is None,
                "inherited fork already prepared")
            db.execute("INSERT INTO serial_inherited_forks_v1 VALUES(?,?,?)",
                (session,json.dumps(record,sort_keys=True,separators=(",",":"),allow_nan=False),pin))
            pop._bind(session)
            db.commit()
        except BaseException:db.rollback();raise
        pop._assimilation_grant=app.grant
        del original._assimilation_grant
        app.pop=pop
        app.report={**app.report,"head_inheritance":{"contract":FORK,"sha256":pin,
            "snapshot_sha256":expected_snapshot_sha256,"old_owners":sorted(pop.inherited_owners),
            "frozen":True,"live_revision":False}}
        if migration is not None:
            app.report["population"]=pop.spec
            app.report["perception_migration"]={"sha256":expected_migration_sha256,
                "impulse_sha256":migration["new_impulse_sha256"],"registry":migration["registry"]}
        return app
    except BaseException:
        if app is not None:app.release()
        raise


def read_inheritance(host,source,session,*,expected_fork_sha256):
    """Cold independent provenance readback, not native execution."""
    _idle(host);_idle(source)
    row=host.db.execute("SELECT record,sha FROM serial_inherited_forks_v1 WHERE session=?",(session,)).fetchone()
    require(row is not None and row[1]==expected_fork_sha256,"inherited fork readback pin")
    record=json.loads(row[0]);chain=history(host.db,session)
    require(len(chain)==1,"inherited fork no live revision")
    _verify_record(record,row[1],chain[0][0],session)
    snap=record["snapshot"]
    require(capture_snapshot(source,snap["session"],snap["checkpoint"],snap["authorization_sha256"])==snap,
        "inherited fork actual source snapshot")
    if "migration" in record:
        from .serial_perception_migration import plan
        require(plan(source,snap["session"],snap["checkpoint"],snap["authorization_sha256"],
            expected_snapshot_sha256=record["snapshot_sha256"])==record["migration"],
            "inherited fork actual migration readback")
    require(not any(o in snap["owners"] for o, in host.db.execute(
        "SELECT DISTINCT owner FROM social_heads_v1 WHERE session=?",(session,))),
        "inherited fork forbidden old-owner update")
    return record
