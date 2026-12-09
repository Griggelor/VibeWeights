"""Admission-only revision4; no native execution or learning grant.

A full historical application binding must be completed and externally
pinned before the exact dev236 proposal can become an official revision.
The material-only experiment and the proposal journal alone are insufficient.
"""
import hashlib,json,math,sqlite3
from pathlib import Path
from .qwen3_fragments import _hash,_hex
from .serial_persistent_runtime import _head_pin
from .social_serial import require
from .abi import ContractError

CONTRACT="serial-seven-persistent-admission-v1"
POLICY="serial-context-seven-persistent-v1"
TABLE="social_serial_seven_admission_v1"
SCHEMA="CREATE TABLE "+TABLE+"(session TEXT PRIMARY KEY,event TEXT NOT NULL,sha TEXT NOT NULL)"
OWNER="learned-temporal"
PROPOSAL="c7adef61e91d512a9d99413d462f16a7bd27145f3b71105b014b38f85067c737"
PREVIOUS="593ab008612199f694f655d24a4c328035ebb73433cb525af02103284341b7ff"
CURRENT="4b1e272ac37a9bbf83956beef487502e91f947ccccfba1d2dedf7b69feeb8146"
SOURCE_REVISION="05802a6f8d0a7464641dd7814e0a5e5bfbcbe16697633dc95adc4ddd5e1b79d6"
SOURCE_CHECKPOINT="2b1ec33190781e78976c897af8bb8826c8182f22108c3baeefda1734b9c541a0"
OLD_HEADS="617466b0f827b4c6660794c9d92fc132e5efba1d9a828613329ba0e8073098d5"
HEADS="d2c7aa4afed0148753f521d94538c81753954b6a224338bdf2f02831ec545257"
INITIAL="23216c66e73163db1db47e5a51e9bf1f73661fea0ef4a70e9594528807584e5d"
RECORDS="99583a6621a6b71ec46052647d73c58cedb7f0fc4eb0762a6ae73d77dae6fb53"
REPORT="058550c79af2bbe1ae915ba20acc08414e0e9557cb9719ec90f4e756f7b96bd7"
STAGING_GUARD={"sha256":"942e9149b4f446bc2d708842af7966addaa9c36fc21a0c1d618df0c520d2f8ca",
               "rows":10553,"bytes":24705362}
BINDING_GATES={"exact_frozen_native_records","exact_experiment_summary","exact_plastic_chain",
               "exact_frozen_chain","exact_final_heads","scientific_retention","initial_heads_unchanged"}
FROZEN_GATES={"inherited_budget_refused","new_exact_forced_causal","old_coalitions_unchanged",
              "positive_old_native_control","all_groups","all_heads_unchanged"}
SCIENCE={"actual_activation_learning","frozen_heads_exact","frozen_no_new_competence","new_causal_independent",
         "new_natural_exact","new_no_old_interference","old_retention","opaque_zero_native"}

def raw(v):return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)

def guard(db,*,event=None):
    """Same canonical guard as dev236; normalize only the authorized CAS.

    Exclude exactly the new event table and revision4 row in admitted mode.
    All other rows, including historical encoder and checkpoints, remain
    byte-for-byte in the canonical guard.
    """
    h=hashlib.sha256();count=size=0;found=False;rev_count=head_count=0
    def add(v):
        nonlocal size
        b=raw(v).encode();size+=len(b);require(size<=128*1024*1024,"seven admission guard byte cap")
        h.update(len(b).to_bytes(8,"big"));h.update(b)
    def quote(v):return '"'+v.replace('"','""')+'"'
    for kind,name,table,sql in db.execute("SELECT type,name,tbl_name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"):
        if name==TABLE:
            require(event is not None and kind=="table" and table==name and sql==SCHEMA,
                    "seven admission exact event schema")
            found=True;continue
        add([kind,name,table,sql])
        if kind!="table":continue
        cols=[r[1] for r in db.execute("PRAGMA table_info("+quote(name)+")")]
        rowid="WITHOUT ROWID" not in sql.upper()
        q=("SELECT rowid,* FROM " if rowid else "SELECT * FROM ")+quote(name)
        q+=" ORDER BY "+("rowid" if rowid else ",".join(quote(c) for c in cols))
        offset=int(rowid)
        for row in db.execute(q):
            row=list(row)
            if event is not None and name=="social_population_revisions_v1" and row[offset:offset+2]==[event["session"],4]:
                require(row[offset:]==[event["session"],4,event["previous"],raw(event["spec"]),event["current"]],
                        "seven admission exact revision row")
                rev_count+=1;continue
            if event is not None and name=="social_population_revision_heads_v1" and row[offset]==event["session"]:
                require(row[offset:]==[event["session"],4,event["current"]],"seven admission exact new CAS head")
                row[offset:]=[event["session"],3,event["previous"]];head_count+=1
            count+=1;require(count<=100000,"seven admission guard row cap")
            add([{"blob":v.hex()} if isinstance(v,bytes) else v for v in row])
    require(found==(event is not None) and rev_count==head_count==int(event is not None),
            "seven admission exact extension coverage")
    return {"sha256":h.hexdigest(),"rows":count,"bytes":size}

def bases(proposal):
    require(_hash(proposal)==PROPOSAL and proposal["status"]=="STAGED_NOT_ADMITTED"
            and proposal["full_application_readback_required"] is True
            and proposal["source_guard"]==STAGING_GUARD and proposal["projected_population_sha256"]==CURRENT
            and proposal["previous_population_sha256"]==PREVIOUS and proposal["source_revision_sha256"]==SOURCE_REVISION
            and proposal["source_checkpoint_sha256"]==SOURCE_CHECKPOINT
            and proposal["old_heads_sha256"]==OLD_HEADS and proposal["initial_heads_sha256"]==INITIAL
            and proposal["actual_records_sha256"]==RECORDS and proposal["actual_experiment_sha256"]==REPORT
            and all(proposal[k] is False for k in ("admission_authorized","native_execution_authorized","learning_authorized","official_population_changed")),
            "seven admission exact original staged proposal")
    owners=set(proposal["projected_spec"]["cores"]);out={}
    for o,p,w,r,h,a in proposal["heads"]:
        require((o,p) not in out and o in owners and p in (owners-{o})|{""}
                and type(w) is list and len(w)==32 and all(type(x) in (float,int) and math.isfinite(x) for x in w)
                and type(r) is int and r>=0 and type(a) is str and (r>0 or h==""),
                "seven admission head schema")
        if r:_hex(h)
        out[o,p]=(tuple(w),r,h,a)
    require(len(owners)==7 and set(out)=={(o,p) for o in owners for p in ["",*sorted(owners-{o})]}
            and _head_pin(out)==proposal["heads_sha256"]==HEADS
            and _head_pin({k:v for k,v in out.items() if OWNER not in k})==OLD_HEADS,
            "seven admission exact 49 head identities")
    learned=out[OWNER,""]
    require(learned[1]==proposal["actual_imported_steps"]==54
            and learned[2]==proposal["actual_imported_head_step_sha256"]
            and learned[3]=="serial-seven-experimental-activation-step-v1"
            and learned[0][17]>.35 and all(v==0. for i,v in enumerate(learned[0]) if i!=17)
            and all(v==(tuple([0.]*32),0,"","neutral") for k,v in out.items() if OWNER in k and k!=(OWNER,"")),
            "seven admission actual learned and neutral origin")
    return out

def binding_proof(proof,traces,*,expected_sha256,proposal):
    """Exact externally anchored full binding; never accepts local reports."""
    _hex(expected_sha256);bases(proposal)
    require(_hash(proof)==expected_sha256 and proof.get("contract")=="dev236-full-application-material-binding-v1"
            and proof.get("status")=="COMPLETED" and proof.get("measurement_pass") is True
            and proof.get("full_application_readback") is True and proof.get("binding_pass") is True
            and proof.get("source_unchanged") is True and proof.get("cold_released") is True
            and proof.get("original_report_sha256")==REPORT and proof.get("original_records_sha256")==RECORDS
            and proof.get("proposal_sha256")==PROPOSAL and proof.get("projected_population_sha256")==CURRENT
            and proof.get("actual_records_sha256")==RECORDS and proof.get("actual_experiment_episodes")==512
            and proof.get("actual_population_episodes")==0 and proof.get("admission_authorized") is False
            and proof.get("native_execution_authorized") is False
            and set(proof.get("gates",{}))==BINDING_GATES and all(v is True for v in proof["gates"].values()),
            "seven admission full application binding required")
    require(set(traces)=={"historical_frozen","historical_records","native_regression"}
            and _hash(traces["native_regression"])==RECORDS,"seven admission exact native regression")
    frozen=traces["historical_frozen"];reg=traces["native_regression"];g=reg["grant"];arms=reg["arms"]
    require(_hash(frozen)==proof["historical_frozen_readback_sha256"]
            and frozen["contract"]=="actual-seven-frozen-readback-v1"
            and frozen["full_application_readback"] is True and frozen["measurement_pass"] is True
            and set(frozen["gates"])==FROZEN_GATES and all(v is True for v in frozen["gates"].values())
            and frozen["records_sha256"]==_hash(traces["historical_records"])
            and frozen["subset_attempts"]==1280 and frozen["actual_population_episodes"]==0
            and frozen["admission_authorized"] is False
            and frozen["grant"]["owners"]==g["owners"]==proposal["projected_spec"]["cores"]
            and frozen["grant"]["revision_sha256"]==g["revision_sha256"]==SOURCE_REVISION
            and frozen["grant"]["prior_checkpoint_sha256"]==g["prior_checkpoint_sha256"]==SOURCE_CHECKPOINT
            and _hash(g)==proposal["actual_experiment_grant_sha256"],"seven admission exact historical prerequisite")
    ex=proof["actual_experiment"]
    require(ex["contract"]=="serial-seven-social-experiment-v1" and ex["measurement_pass"] is True
            and ex["assimilation_pass"] is True and ex["actual_experiment_episodes"]==512
            and ex["actual_population_episodes"]==0 and ex["admission_authorized"] is False
            and set(ex["scientific"])==SCIENCE and all(v is True for v in ex["scientific"].values())
            and ex["grant_sha256"]==_hash(g) and set(arms)=={"plastic","frozen"}
            and arms["plastic"]["final_heads"]==proposal["heads"]
            and arms["plastic"]["final_heads_sha256"]==ex["arms"]["plastic"]["final_heads_sha256"]==HEADS
            and arms["frozen"]["final_heads_sha256"]==ex["arms"]["frozen"]["final_heads_sha256"]==INITIAL
            and len(arms["plastic"]["steps"])==54 and not arms["frozen"]["steps"]
            and arms["plastic"]["final_experiment_sha256"]==proposal["actual_experiment_final_sha256"],
            "seven admission exact positive measured regression")
    return _hash(traces)

def plan_admission(view,proposal,proof,traces,*,expected_proof_sha256,authority_sha256):
    # Import only on the real authority path: no duck-typed snapshot substitute.
    from .serial_evolved_perception import EvolvedPerceptionRevision
    from . import social_revisions as revisions
    _hex(authority_sha256)
    traces_sha=binding_proof(proof,traces,expected_sha256=expected_proof_sha256,proposal=proposal)
    require(type(view) is EvolvedPerceptionRevision and view.checkpoint()==SOURCE_REVISION
            and view.prior.checkpoint()==SOURCE_CHECKPOINT
            and _head_pin(view.prior.current_heads)==OLD_HEADS
            and view.event["session"]==proposal["session"]
            and view.event["population_sha256"]==PREVIOUS
            and view.event["impulse_sha256"]==proposal["projected_spec"]["impulse_source_sha256"],
            "seven admission actual full restored historical view required")
    db=view.live.db;chain=revisions.history(db,proposal["session"])
    require(len(chain)==4 and chain[-1][1]==PREVIOUS and guard(db)==STAGING_GUARD,
            "seven admission exact old population and full source guard")
    return {"contract":CONTRACT,"session":proposal["session"],"revision":4,
            "previous":PREVIOUS,"current":CURRENT,"spec":proposal["projected_spec"],
            "proposal":proposal,"proposal_sha256":PROPOSAL,"source_guard":STAGING_GUARD,
            "binding_sha256":expected_proof_sha256,"binding_traces_sha256":traces_sha,
            "authority_sha256":authority_sha256,"execution_authorized":False,"learning_authorized":False}

def validate_event(db,session,previous,current):
    """History reader: recognize only the exact additive admission event.

    Full external proof is revalidated by SevenAdmission, not inferred from
    an arbitrary revision row. No generic runtime accepts this policy yet.
    """
    try:
        row=db.execute("SELECT event,sha FROM "+TABLE+" WHERE session=? AND length(event)<=?",(session,256*1024)).fetchone()
        require(row is not None,"seven admission missing event")
        e=json.loads(row[0]);p=e["proposal"];bases(p)
        require(_hash(e)==row[1] and e["contract"]==CONTRACT and e["session"]==session
                and e["revision"]==4 and e["previous"]==_hash(previous)==PREVIOUS
                and e["current"]==_hash(current)==CURRENT and e["spec"]==current==p["projected_spec"]
                and e["proposal_sha256"]==PROPOSAL and e["source_guard"]==STAGING_GUARD
                and previous["credit_policy"]=="serial-context-six-persistent-v1" and current["credit_policy"]==POLICY
                and len(previous["cores"])==6 and set(current["cores"])-set(previous["cores"])=={OWNER}
                and all(current["cores"].get(k)==v for k,v in previous["cores"].items())
                and {k:v for k,v in previous.items() if k not in ("cores","credit_policy","impulse_source_sha256")}==
                    {k:v for k,v in current.items() if k not in ("cores","credit_policy","impulse_source_sha256")}
                and e["execution_authorized"] is False and e["learning_authorized"] is False,
                "seven admission exact revision identity")
        r,h=db.execute("SELECT record,sha FROM serial_evolved_perception_event_v1 WHERE session=?",(session,)).fetchone()
        source=json.loads(r)
        require(_hash(source)==h==SOURCE_REVISION and source["population_sha256"]==PREVIOUS
                and source["prior_checkpoint_sha256"]==SOURCE_CHECKPOINT
                and source["current_heads_sha256"]==OLD_HEADS
                and source["impulse_sha256"]==current["impulse_source_sha256"]
                and db.execute("SELECT sha FROM serial_evolved_perception_head_v1 WHERE session=?",(session,)).fetchone()==(SOURCE_REVISION,),
                "seven admission exact evolved perception ancestry")
        for k in ("binding_sha256","binding_traces_sha256","authority_sha256"):_hex(e[k])
        return True
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,sqlite3.Error) as exc:raise ContractError("seven admission event schema") from exc

def _separate(live,view):
    from .managed_serial_application import _idle
    _idle(live)
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in (live,view.live)]
    require(all(paths) and Path(paths[0]).resolve()!=Path(paths[1]).resolve() and live.db is not view.live.db,
            "seven admission independent source and target stores")

def commit_admission(live,view,proposal,proof,traces,event,*,expected_event_sha256):
    from . import social_revisions as revisions
    _separate(live,view)
    require(_hash(event)==expected_event_sha256 and plan_admission(view,proposal,proof,traces,
            expected_proof_sha256=event["binding_sha256"],authority_sha256=event["authority_sha256"])==event,
            "seven admission explicit externally bound event")
    db=live.db;s=event["session"]
    require(not db.in_transaction,"seven admission idle target transaction")
    db.execute("BEGIN IMMEDIATE")
    try:
        require(guard(db)==STAGING_GUARD and db.execute("SELECT revision,spec_sha FROM social_population_revision_heads_v1 WHERE session=?",(s,)).fetchone()==(3,PREVIOUS),
                "seven admission stale or changed source")
        db.execute(SCHEMA)
        db.execute("INSERT INTO "+TABLE+" VALUES(?,?,?)",(s,raw(event),expected_event_sha256))
        db.execute("INSERT INTO social_population_revisions_v1 VALUES(?,?,?,?,?)",(s,4,PREVIOUS,raw(event["spec"]),CURRENT))
        cur=db.execute("UPDATE social_population_revision_heads_v1 SET revision=4,spec_sha=? WHERE session=? AND revision=3 AND spec_sha=?",(CURRENT,s,PREVIOUS))
        require(cur.rowcount==1 and guard(db,event=event)==STAGING_GUARD
                and revisions.history(db,s)[-1]==(event["spec"],CURRENT),"seven admission atomic exact revision")
        db.commit()
    except BaseException:db.rollback();raise
    return expected_event_sha256

class SevenAdmission:
    """Cold official admission readback, not a population executor."""
    def __init__(self,live,view,proposal,proof,traces,*,expected_event_sha256):
        _separate(live,view)
        s=proposal["session"];db=live.db
        row=db.execute("SELECT event,sha FROM "+TABLE+" WHERE session=?",(s,)).fetchone()
        require(row is not None and row[1]==expected_event_sha256,"seven admission exact cold event pin")
        e=json.loads(row[0])
        require(_hash(e)==expected_event_sha256 and plan_admission(view,proposal,proof,traces,
                expected_proof_sha256=e["binding_sha256"],authority_sha256=e["authority_sha256"])==e,
                "seven admission cold external lineage")
        self.live=live;self.view=view;self.event=e;self.pin=expected_event_sha256;self.bases=bases(proposal)
        self.checkpoint()

    def checkpoint(self):
        from . import social_revisions as revisions
        e=self.event;db=self.live.db
        require(_hash(e)==self.pin and db.execute("SELECT session,event,sha FROM "+TABLE).fetchall()==[(e["session"],raw(e),self.pin)]
                and revisions.history(db,e["session"])[-1]==(e["spec"],CURRENT)
                and guard(db,event=e)==STAGING_GUARD and self.view.checkpoint()==SOURCE_REVISION
                and guard(self.view.live.db)==STAGING_GUARD and _head_pin(self.bases)==HEADS,
                "seven admission immutable cold source and heads")
        return self.pin

    def replay(self,episode):
        self.checkpoint();r=self.view.replay(episode)
        row=self.live.db.execute("SELECT receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(self.event["session"],episode)).fetchone()
        require(row==(r["receipt_sha256"],),"seven admission original historical receipt")
        return r
