"""Trusted-host independent qualification for a continual graph candidate.

This is a bounded experimental admission gate, not autonomous discovery,
proof of training exclusion, or authentication against a trusted DB writer.
The host supplies an independent fresh corpus. All labels are computed by
independent BFS and closure; actual native original/relabel outputs and the
exact material/ABI/session are pinned in an immutable per-candidate receipt.
"""
import json
from collections import Counter

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .graph_native_core import GraphNativeCore,CONTINUAL_KIND,TASK_TAGS,graph_part
from .reachability_protocol import decode,bfs_oracle,closure_oracle,structural_signature
from .majority_curriculum import label
from .reachability_baselines import relabel
from .fragment_multiport import pack_ports

CONTRACT="graph-continual-native-qualification-v1"
MAX_BYTES=256*1024
SEED=169101
TASKS=tuple(TASK_TAGS)


def require(ok,why):
    if not ok:raise ContractError(why)


def _identity(core):
    require(type(core) is GraphNativeCore and core.kind==CONTINUAL_KIND and core.output_width==3 and
        core._identity()==core.artifact_sha256,"continual qualification core")
    m=core._manifest()
    return {"owner":core.id,"artifact_sha256":core.artifact_sha256,"material_sha256":core.material_sha256,
        "weights_sha256":m["weights_sha256"],"mode":m["mode"],"count":core.output_width}


def expected(payload):
    n,*_=decode(payload);majority,k=label(payload)
    reach=bfs_oracle(payload);require(reach==closure_oracle(payload),"qualification independent reachability")
    return {t:float(2*y-1) for t,y in zip(TASKS,(reach,majority,int(3*k>=2*n)))}


def audit_cases(cases):
    require(type(cases) is list and 48<=len(cases)<=128,"qualification independent case budget")
    seen=set();counts=Counter();out=[]
    for p in cases:
        require(type(p) is list and len(p)<=62,"qualification transport payload")
        n,e,_,_=decode(p);sig=structural_signature(n,e)
        require(sig not in seen,"qualification repeated graph structure");seen.add(sig)
        y=expected(p)
        for t,v in y.items():counts[t,v]+=1
        q=list(relabel(p,seed=SEED,graph_id=sig))
        require(expected(q)==y,"qualification relabel oracle")
        out.append({"payload":p,"structure":sig,"relabel":q,"expected":y})
    require(all(counts[t,v]>=8 for t in TASKS for v in (-1.,1.)),"qualification class coverage")
    return out


def _check_record(core,session,record):
    require(type(record) is dict and set(record)=={"contract","session","identity","dataset_sha256",
        "cases","results","counts","qualified"} and record["contract"]==CONTRACT and record["session"]==session and
        record["identity"]==_identity(core),"qualification receipt identity")
    cases=audit_cases([r["payload"] for r in record["cases"]])
    require(cases==record["cases"] and _hash(cases)==record["dataset_sha256"] and
        len(record["results"])==len(cases),"qualification pinned independent cases")
    counts={t:{"cases":len(cases),"original":0,"relabel":0} for t in TASKS}
    for c,r in zip(cases,record["results"]):
        require(type(r) is dict and set(r)=={"original","relabel"} and
            all(type(r[k]) is dict and set(r[k])==set(TASKS) for k in r),"qualification result schema")
        for t in TASKS:
            for k in ("original","relabel"):
                require(type(r[k][t]) is float and r[k][t] in (-1.,1.),"qualification signed output")
                counts[t][k]+=r[k][t]==c["expected"][t]
    good=record["identity"]["mode"]=="trained" and all(c["original"]==c["relabel"]==c["cases"] for c in counts.values())
    require(counts==record["counts"] and record["qualified"] is good,"qualification gate consistency")
    return good


def qualify(cooperation,session,core,cases):
    require(isinstance(cooperation,Cooperation) and not cooperation.db.in_transaction,"qualification idle host")
    identifier(session);identity=_identity(core);audited=audit_cases(cases)
    require(core.resident_weight_bytes()==core.required_weight_bytes,"qualification explicit preparation")
    db=cooperation.db
    # No hidden oracle in inference; only this trusted evaluator compares
    # native outputs to independent labels after actual calls.
    results=[];counts={t:{"cases":len(audited),"original":0,"relabel":0} for t in TASKS}
    for c in audited:
        row={}
        for arm,p in (("original",c["payload"]),("relabel",c["relabel"])):
            result={}
            for t in TASKS:
                v=core.contribute(pack_ports([graph_part(p,task=t),[99],[99]]))
                require(v[1:]==(0.,0.) and v[0] in (-1.,1.),"qualification native output")
                result[t]=float(v[0]);counts[t][arm]+=v[0]==c["expected"][t]
            row[arm]=result
        results.append(row)
    core.assert_live()
    record={"contract":CONTRACT,"session":session,"identity":identity,"dataset_sha256":_hash(audited),
        "cases":audited,"results":results,"counts":counts,"qualified":identity["mode"]=="trained" and
        all(c["original"]==c["relabel"]==c["cases"] for c in counts.values())}
    _check_record(core,session,record)
    raw=json.dumps(record,sort_keys=True,separators=(",",":"),allow_nan=False);sha=_hash(record)
    require(len(raw.encode())<=MAX_BYTES,"qualification receipt bound")
    db.execute("BEGIN IMMEDIATE")
    try:
        # Never replace qualification or add it after this owner was
        # already admitted to the bound session.
        db.execute("""CREATE TABLE IF NOT EXISTS graph_native_qualifications_v1(
            session TEXT NOT NULL, artifact TEXT NOT NULL, record TEXT NOT NULL, sha TEXT NOT NULL,
            PRIMARY KEY(session,artifact))""")
        from .social_revisions import history
        existing=db.execute("SELECT record,sha FROM graph_native_qualifications_v1 WHERE session=? AND artifact=?",
            (session,core.artifact_sha256)).fetchone()
        chain=history(db,session)
        require(existing is not None or not any(core.artifact_sha256 in spec["cores"].values()
            for spec,_ in chain),"qualification cannot be added retroactively")
        db.execute("INSERT OR IGNORE INTO graph_native_qualifications_v1 VALUES(?,?,?,?)",
            (session,core.artifact_sha256,raw,sha))
        require(db.execute("SELECT record,sha FROM graph_native_qualifications_v1 WHERE session=? AND artifact=?",
            (session,core.artifact_sha256)).fetchone()==(raw,sha),"qualification immutable evidence conflict")
        db.commit()
    except BaseException:db.rollback();raise
    return {"record":record,"sha256":sha}


def read_qualification(cooperation,session,core,*,expected_sha256=None):
    require(isinstance(cooperation,Cooperation),"qualification store");identifier(session);_identity(core)
    db=cooperation.db
    require(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='graph_native_qualifications_v1'").fetchone()
        is not None,"continual qualification required")
    row=db.execute("SELECT record,sha FROM graph_native_qualifications_v1 WHERE session=? AND artifact=? AND length(record)<=?",
        (session,core.artifact_sha256,MAX_BYTES)).fetchone()
    require(row is not None,"continual qualification missing")
    try:
        rec=json.loads(row[0]);_hex(row[1])
        require(_hash(rec)==row[1] and (expected_sha256 is None or _hex(expected_sha256)==row[1]),"continual qualification pin")
        require(_check_record(core,session,rec),"continual qualification rejected")
    except (ValueError,TypeError,KeyError) as e:raise ContractError("continual qualification schema") from e
    return {"record":rec,"sha256":row[1]}


def bind_qualified_population(pop,session,*,weight_budget_bytes):
    """Explicit trusted-host genesis binding before budgeted applications.

    The general runtime requires an existing bound population before
    enabling work/buffer guards. Bind the already qualified experimental
    graph-only population without an episode, oracle call or native
    forward. Check all owned CPU weight caps before any load; reject
    attempts to extend or replace a prior population here.
    """
    from .social_learning import SocialPopulation
    from .social_revisions import history
    identifier(session)
    require(type(pop) is SocialPopulation and not pop.db.in_transaction and
        pop.reference_abi=="signed-binary-multiport-v1" and pop.experimental_policy=="blind-fragment-v1" and
        pop.credit_policy=="isolated-activation-v2" and pop.output_width==3 and
        all(type(c) is GraphNativeCore and c.kind==CONTINUAL_KIND for c in pop.cores.values()),
        "qualification explicit genesis population")
    require(type(weight_budget_bytes) is int and 0<=weight_budget_bytes<2**63 and
        sum(c.required_weight_bytes for c in pop.cores.values())<=weight_budget_bytes,
        "qualification genesis weight budget exceeded")
    db=pop.db;db.execute("BEGIN IMMEDIATE")
    try:
        require(not history(db,session),"qualification genesis already bound")
        for c in pop.cores.values():read_qualification(pop._cooperation,session,c)
        chain=pop._bind(session)
        require(len(chain)==1 and chain[0]==(pop.spec,_hash(pop.spec)),"qualification genesis binding")
        require(sum(c.resident_weight_bytes() for c in pop.cores.values())==
            sum(c.required_weight_bytes for c in pop.cores.values()),"qualification genesis residency")
        db.commit()
        return chain[0][1]
    except BaseException:db.rollback();raise


def extend_qualified_population(pop,session,core,*,expected_sha256,weight_budget_bytes):
    """Bounded additive admission of one qualified independent graph owner.

    Existing population is a managed CPU experimental numeric population.
    Check exact source and total owned payload before candidate allocation.
    Candidate qualification is independent and already persisted; the
    existing append-only transaction remains the only revision authority.
    Exclusive trusted host, no automatic selection or physical peak claim.
    """
    from .social_learning import SocialPopulation
    from .native_resources import plan_native_resources
    identifier(session);_hex(expected_sha256);_identity(core)
    require(type(pop) is SocialPopulation and not pop.db.in_transaction and
        pop.reference_abi=="signed-binary-multiport-v1" and pop.experimental_policy=="blind-fragment-v1" and
        pop.credit_policy=="isolated-activation-v2" and pop.output_width==3 and core.id not in pop.cores,
        "qualification growth population")
    require(type(weight_budget_bytes) is int and 0<=weight_budget_bytes<2**63,"qualification growth weight budget")
    plan=plan_native_resources(pop,session)
    require(plan["source"]["population_sha256"]==expected_sha256 and plan["source"]["residency"] is None and
        not plan["unmanaged"] and set(plan["devices"])=={"cpu"},"qualification growth source/device")
    old=plan["devices"]["cpu"]
    require(core.resident_weight_bytes()==0 and old["resident_bytes"]==old["required_bytes"],
        "qualification growth explicit cold candidate/prepared population")
    require(old["required_bytes"]+core.required_weight_bytes<=weight_budget_bytes,
        "qualification growth weight budget exceeded")
    read_qualification(pop._cooperation,session,core)
    try:
        # extend rechecks the exact parent and candidate qualification in
        # its BEGIN IMMEDIATE transaction, then appends one revision.
        return pop.extend(session,[core],expected_sha=expected_sha256)
    except BaseException:
        core.release_weights();raise
