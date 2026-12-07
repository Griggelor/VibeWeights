"""Append-only actual 5→6 population admission, cold readback only.

The normal population history chain now includes revision3. The actual
experimental SGD and workspace history remains in its separately pinned
store; imported bases refer to those actual revisions, not synthetic steps.
No native execution or further learning authority is granted here.
"""
import hashlib,json,sqlite3,math
from pathlib import Path
from .abi import ContractError
from .qwen3_fragments import _hash,_hex
from .managed_serial_application import _idle
from .serial_persistent_revision import _raw,_quote,MAX_BYTES,MAX_ROWS,MAX_PROOF
from .serial_persistent_perception_revision import PerceptionRevision,full_guard,EVENT as PERCEPTION
from .serial_persistent_runtime import _head_pin
from .serial_six_experiment import SixExperiment,SESSION,MAX_EPISODES
from .serial_second_peer import NEW_OWNER
from .social_serial import require
from . import social_revisions as revisions

CONTRACT="serial-six-persistent-admission-v1"
TABLE=revisions.SIX_TABLE
POLICY=revisions.SIX_PERSISTENT_POLICY
SCHEMA="CREATE TABLE "+TABLE+"(session TEXT PRIMARY KEY,event TEXT NOT NULL,sha TEXT NOT NULL)"
TECH={"actual_complete_208","actual_held_frozen","actual_new_owner_only","actual_two_cold_restarts",
      "unauthorized_run_refused","old_heads_exact","old_source_stores_exact","all_prior_1116","no_native_weights_resident"}
SCIENCE={"retain_21","retain_22","retain_23","new24_all_correct","new24_natural_causal","new24_no_old",
         "no_new_on_old_or_opaque","opaque_abstains","actual_new_head_learning"}


def _rows(bases):
    return [[o,p,list(w),r,h,a] for (o,p),(w,r,h,a) in sorted(bases.items())]


def _bases(rows,owners):
    require(type(rows) is list and len(rows)==36,"six admission exact head rows")
    out={}
    for o,p,w,r,h,a in rows:
        require((o,p) not in out and o in owners and (p=="" or p in owners-{o})
                and type(w) is list and len(w)==32 and all(type(x) in (float,int) and math.isfinite(x) for x in w)
                and type(r) is int and r>=0 and type(a) is str and (r>0 or h==""),
                "six admission head schema")
        if r:_hex(h)
        out[o,p]=(tuple(w),r,h,a)
    require(set(out)=={(o,p) for o in owners for p in ["",*sorted(owners-{o})]},"six admission exact head keys")
    return out


def _old_bases(bases):
    return {k:v for k,v in bases.items() if NEW_OWNER not in k}


def _guard(db,session,*,extended=False):
    """Hash every prior schema object and row except the explicit CAS head.

    The single allowed new revision row and exact event table are omitted
    only in extended mode. The original revision-head value is checked
    separately, not silently discarded.
    """
    h=hashlib.sha256();count=size=0
    def add(v):
        nonlocal size
        raw=_raw(v).encode("utf-8");size+=len(raw);require(size<=MAX_BYTES,"six admission byte cap")
        h.update(len(raw).to_bytes(8,"big"));h.update(raw)
    for kind,name,table,sql in db.execute("SELECT type,name,tbl_name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"):
        if name==TABLE:
            require(extended and kind=="table" and table==name and sql==SCHEMA,"six admission exact extension schema")
            continue
        add([kind,name,table,sql])
        if kind!="table":continue
        rowid="WITHOUT ROWID" not in sql.upper();params=()
        query=("SELECT rowid,* FROM " if rowid else "SELECT * FROM ")+_quote(name)
        if name=="social_population_revision_heads_v1":
            query+=" WHERE session<>?";params=(session,)
        elif name=="social_population_revisions_v1" and extended:
            query+=" WHERE session<>? OR revision<>3";params=(session,)
        cols=[r[1] for r in db.execute("PRAGMA table_info("+_quote(name)+")")]
        query+=" ORDER BY "+("rowid" if rowid else ",".join(_quote(c) for c in cols))
        for row in db.execute(query,params):
            count+=1;require(count<=MAX_ROWS,"six admission row cap")
            add([{"blob":v.hex()} if isinstance(v,bytes) else v for v in row])
    return {"sha256":h.hexdigest(),"rows":count,"bytes":size}


def _report(proof,expected):
    _hex(expected)
    require(_hash(proof)==expected and proof["contract"]=="six-owner-assimilation-probe-v1"
            and proof["status"]=="COMPLETED" and proof["measurement_pass"] is True and proof["assimilation_pass"] is True
            and set(proof["technical"])==TECH and all(v is True for v in proof["technical"].values())
            and set(proof["scientific"])==SCIENCE and all(v is True for v in proof["scientific"].values())
            and proof["actual_population_episodes"]==208 and proof["actual_new_head_updates"]>0
            and proof["admission_authorized"] is False,"six admission actual positive assimilation required")
    require(all(proof["held"][k]["cases"]==proof["held"][k]["correct"]==n
                for k,n in (("21",16),("22",16),("23",16),("24",48),("opaque",8)))
            and all(proof["held"]["24"][k]==48 for k in ("new_membership","new_natural","new_independent","new_causal"))
            and proof["held"]["24"]["old_membership"]==0 and proof["held"]["opaque"]["native_forwards"]==0
            and all(proof["held"][k]["new_membership"]==0 for k in ("21","22","23","opaque")),
            "six admission recomputed held evidence")


def plan_admission(view,experiment,proof,*,expected_proof_sha256,authority_sha256):
    _hex(authority_sha256);_report(proof,expected_proof_sha256)
    require(type(view) is PerceptionRevision and type(experiment) is SixExperiment and experiment.view is view,
            "six admission exact source and experimental lineage")
    view._check();app=view.app
    cp=experiment.checkpoint()
    require(cp==proof["checkpoints"]["held"] and experiment.count==MAX_EPISODES
            and experiment.steps==proof["actual_new_head_updates"] and _hash(experiment.record)==proof["experiment_sha256"]
            and experiment.record==proof["experiment"] and experiment.record["cohort_sha256"]==proof["cohort_sha256"]
            and experiment.record["staging_plan_sha256"]==proof["staging_plan_sha256"],
            "six admission exact measured experiment checkpoint")
    db=view.live.db;session=app.session;chain=revisions.history(db,session)
    require(len(chain)==3 and chain[-1][1]==view.event["population_sha256"],"six admission exact revision2 source")
    previous,prev=chain[-1];current={**previous,"cores":experiment.pop.identities,"credit_policy":POLICY,
                                    "impulse_source_sha256":view.event["impulse_sha256"]}
    require(len(current["cores"])==6 and set(current["cores"])-set(previous["cores"])=={NEW_OWNER}
            and all(current["cores"][k]==v for k,v in previous["cores"].items()),"six admission exact additive owners")
    bases=dict(experiment.pop.bases)
    require(_old_bases(bases)==app._current,"six admission exact 25 prior current heads")
    for p in ["",*sorted(set(current["cores"])-{NEW_OWNER})]:
        w,r,h=experiment.pop._head(SESSION,NEW_OWNER,p)
        if r:bases[NEW_OWNER,p]=(tuple(w.tolist()),r,h,SESSION)
    require(any(r>0 and any(w) for (o,p),(w,r,h,a) in bases.items() if o==NEW_OWNER),
            "six admission real imported newcomer heads")
    require(db.execute("SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?",(session,)).fetchone()==(2,prev),
            "six admission exact old CAS head")
    return {"contract":CONTRACT,"session":session,"revision":3,"previous":prev,"current":_hash(current),
            "spec":current,"perception_sha256":view.pin,"source_checkpoint_sha256":view.event["prior_checkpoint_sha256"],
            "source_guard":_guard(db,session),"source_full_guard":full_guard(db,extended=True),
            "old_heads_sha256":_head_pin(app._current),"heads":_rows(bases),"heads_sha256":_head_pin(bases),
            "experiment_sha256":proof["experiment_sha256"],"experiment_checkpoint_sha256":cp,
            "experiment_guard":full_guard(experiment.host.db),"experiment_session":SESSION,
            "experiment_episodes":experiment.count,"experiment_updates":experiment.steps,
            "proof_sha256":expected_proof_sha256,"authority_sha256":authority_sha256,
            "execution_authorized":False,"learning_authorized":False}


def validate_event(db,session,previous,current):
    """Normal history reader verifies exact revision and imported head identities."""
    try:
        row=db.execute("SELECT event,sha FROM "+TABLE+" WHERE session=? AND length(event)<=?",(session,MAX_PROOF)).fetchone()
        require(row is not None,"six admission missing event")
        e=json.loads(row[0]);require(_hash(e)==row[1] and e["contract"]==CONTRACT and e["session"]==session
                and e["revision"]==3 and e["previous"]==_hash(previous) and e["current"]==_hash(current)
                and e["spec"]==current and previous["credit_policy"]==revisions.PERSISTENT_POLICY
                and current["credit_policy"]==POLICY and e["execution_authorized"] is False and e["learning_authorized"] is False
                and {k:v for k,v in previous.items() if k not in ("cores","credit_policy","impulse_source_sha256")}==
                    {k:v for k,v in current.items() if k not in ("cores","credit_policy","impulse_source_sha256")}
                and len(previous["cores"])==5 and len(current["cores"])==6 and set(current["cores"])-set(previous["cores"])=={NEW_OWNER}
                and all(current["cores"][k]==v for k,v in previous["cores"].items()),"six admission revision identity")
        raw,sha=db.execute("SELECT record,sha FROM "+PERCEPTION+" WHERE session=?",(session,)).fetchone()
        p=json.loads(raw)
        require(_hash(p)==sha==e["perception_sha256"] and p["population_sha256"]==e["previous"]
                and p["impulse_sha256"]==current["impulse_source_sha256"] and p["current_heads_sha256"]==e["old_heads_sha256"]
                and p["prior_checkpoint_sha256"]==e["source_checkpoint_sha256"],"six admission exact perception ancestry")
        bases=_bases(e["heads"],set(current["cores"]))
        require(_head_pin(bases)==e["heads_sha256"] and _head_pin(_old_bases(bases))==e["old_heads_sha256"]
                and e["experiment_session"]==SESSION and e["experiment_episodes"]==208 and e["experiment_updates"]>0
                and all(a==SESSION if r else a=="neutral" for (o,k),(w,r,h,a) in bases.items() if o==NEW_OWNER)
                and all(v==(tuple([0.]*32),0,"","neutral") for (o,k),v in bases.items() if o!=NEW_OWNER and k==NEW_OWNER),
                "six admission imported head ancestry")
        for k in ("proof_sha256","authority_sha256","experiment_sha256","experiment_checkpoint_sha256","heads_sha256"):_hex(e[k])
        return True
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,sqlite3.Error) as exc:raise ContractError("six admission event schema") from exc


def _separate(live,view,experiment):
    hosts=(live,view.live,view.app.live,view.app.prior.live,view.app.original,view.app.audit,experiment.host)
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(all(paths) and len({Path(p).resolve() for p in paths})==len(paths),"six admission independent stores")


def commit_admission(live,view,experiment,proof,event,*,expected_event_sha256):
    _idle(live);_separate(live,view,experiment);_hex(expected_event_sha256)
    actual=plan_admission(view,experiment,proof,expected_proof_sha256=event["proof_sha256"],authority_sha256=event["authority_sha256"])
    require(actual==event and _hash(event)==expected_event_sha256,"six admission explicit event pin")
    db=live.db;s=event["session"]
    require(full_guard(db,extended=True)==event["source_full_guard"] and _guard(db,s)==event["source_guard"],
            "six admission exact source copy")
    db.execute("BEGIN IMMEDIATE")
    try:
        require(_guard(db,s)==event["source_guard"] and db.execute(
            "SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?",(s,)).fetchone()==(2,event["previous"]),
            "six admission stale source")
        db.execute(SCHEMA)
        db.execute("INSERT INTO "+TABLE+" VALUES(?,?,?)",(s,_raw(event),expected_event_sha256))
        db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",(s,3,event["previous"],_raw(event["spec"]),event["current"]))
        cur=db.execute("UPDATE social_population_revision_heads_v1 SET revision=3,spec_sha=? WHERE session=? AND revision=2 AND spec_sha=?",
                       (event["current"],s,event["previous"]))
        require(cur.rowcount==1 and _guard(db,s,extended=True)==event["source_guard"]
                and revisions.history(db,s)[-1]==(event["spec"],event["current"]),"six admission atomic revision")
        db.commit()
    except BaseException:db.rollback();raise
    return expected_event_sha256


class SixAdmission:
    """Cold admitted six-owner state; no run/learn method before new grant."""
    def __init__(self,live,view,experiment,proof,*,expected_event_sha256):
        _idle(live);_separate(live,view,experiment);_hex(expected_event_sha256)
        row=live.db.execute("SELECT event,sha FROM "+TABLE+" WHERE session=?",(view.app.session,)).fetchone()
        require(row is not None and row[1]==expected_event_sha256,"six admission exact stored event pin")
        e=json.loads(row[0])
        require(_hash(e)==expected_event_sha256 and plan_admission(view,experiment,proof,
                expected_proof_sha256=e["proof_sha256"],authority_sha256=e["authority_sha256"])==e,
                "six admission actual external lineage")
        self.live=live;self.view=view;self.experiment=experiment;self.event=e;self.pin=expected_event_sha256
        self.bases=_bases(e["heads"],set(e["spec"]["cores"]));self._check()

    def _check(self):
        e=self.event;db=self.live.db
        require(db.execute("SELECT session,event,sha FROM "+TABLE).fetchall()==[(e["session"],_raw(e),self.pin)]
                and revisions.history(db,e["session"])[-1]==(e["spec"],e["current"])
                and _guard(db,e["session"],extended=True)==e["source_guard"]
                and full_guard(self.experiment.host.db)==e["experiment_guard"],"six admission immutable history")
        self.view._check()
        require(_head_pin(self.bases)==e["heads_sha256"],"six admission exact imported bases")

    def replay(self,episode):
        self._check();r=self.view.replay(episode)
        row=self.live.db.execute("SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(self.event["session"],episode)).fetchone()
        require(row==(r["receipt_sha256"],),"six admission actual original receipt")
        return r
