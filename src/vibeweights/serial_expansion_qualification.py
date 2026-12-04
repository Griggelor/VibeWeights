"""Independent evidence for one prospective fourth serial owner.

This evaluator never changes a live population revision or a learning
head. The trusted host supplies an independently owned, explicitly
prepared candidate and a disjoint qualification cohort. A separate
audit DB contains all actual frozen pair and full-set interventions.
The weight cap bounds already prepared persistent material, not staging
allocation or peak memory. A positive proof is not admission authority.
"""
import json
from types import SimpleNamespace
from collections import Counter

from .abi import ContractError
from .coalition import Cooperation
from .qwen3_fragments import _hash
from .social_learning import SocialPopulation
from .social_revisions import history
from .social_serial import FOUR_POLICY,normalize_budget,plan,METRICS,verify_history
from .social_serial_context import ContextWspPeer,impulse,native_payload,validate_population
from .reachability_protocol import decode,structural_signature
from .managed_serial_application import (ManagedSerialApplication,_idle,_size,_resident,_weight_cap,
    _boundary,_qualification_check,_cases,_put,_get,capture_material,IMPULSE)

CONTRACT="serial-four-prospective-qualification-v1"


def require(ok,why):
    if not ok:raise ContractError(why)


def _mapping(cohort,receivers,scores,parent_mapping,candidate):
    totals=Counter(c["payload"][0] for c in cohort)
    mapping={str(t):[p for p in receivers if scores[t][p]==totals[t]] for t in (21,22)}
    exact=all(scores[t][p] in (0,totals[t]) for t in (21,22) for p in receivers)
    old_unchanged=all([p for p in mapping[str(t)] if p!=candidate]==parent_mapping[str(t)] for t in (21,22))
    new_one=sum(candidate in mapping[str(t)] for t in (21,22))==1
    return mapping,bool(exact and old_unchanged and new_one)


def _cohort(app,cases):
    cohort=_cases(cases)
    prior=set(app._qualified_structures)
    for raw, in app.cooperation.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(app.session,)):
        p=native_payload(json.loads(raw)["payload"])
        if p is not None:prior.add(structural_signature(*decode(p)[:2]))
    require(not prior.intersection(c["structure"] for c in cohort),"serial expansion qualification overlap")
    return cohort


def _context(app,candidate,cap):
    require(type(app) is ManagedSerialApplication and type(candidate) is ContextWspPeer,
        "serial expansion managed parent/candidate")
    _idle(app.cooperation)
    resources=app.resources()
    require(app._pop is not None and resources["resident_bytes"]==resources["required_bytes"],
        "serial expansion prepared parent")
    require(candidate.id not in app._pop.cores,"serial expansion new owner")
    cores={**app._pop.cores,candidate.id:candidate}
    require(sum(_size(p) for p in cores.values())<=_weight_cap(cap),"serial expansion diagnostic weight cap")
    future=SimpleNamespace(cores=cores,output_width=1,credit_policy=FOUR_POLICY)
    validate_population(future,receivers=3)
    require(_resident(candidate)==_size(candidate),"serial expansion prepared candidate")
    proof=_qualification_check(app.cooperation,app.session,app.root,app._materials,app._qualification)
    source=_boundary(app.cooperation.db,app.session,app._spec)
    rows=capture_material(app.root,cores.values(),receiver_count=3)
    require([r for r in rows if r["id"]!=candidate.id]==app._materials,"serial expansion parent material unchanged")
    spec={**app._spec,"credit_policy":FOUR_POLICY,"cores":{r["id"]:r["artifact_sha256"] for r in rows}}
    return future,source,rows,spec,proof["receivers"]


def _actual(audit,qs,spec,cohort,parent_mapping,candidate):
    db=audit.db;require(history(db,qs)==[(spec,_hash(spec))],"serial expansion audit population")
    require(db.execute("SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?",(qs,)).fetchone()==(len(cohort),)
        and not db.execute("SELECT 1 FROM social_heads_v1 WHERE session=? LIMIT 1",(qs,)).fetchone(),
        "serial expansion audit frozen complete")
    # The producer and receiver topology was captured from exact prepared
    # descriptors; caller supplies candidate and original qualified mapping.
    receivers=sorted(set(parent_mapping["21"]+parent_mapping["22"]+[candidate]))
    producer=next(k for k in spec["cores"] if k not in receivers)
    scores={t:dict.fromkeys(receivers,0) for t in (21,22)};pins=[]
    for i,c in enumerate(cohort):
        ep=f"qual-{i}";row=db.execute("SELECT spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(qs,ep)).fetchone()
        require(row is not None,"serial expansion missing actual episode")
        r=json.loads(row[1]);require(_hash(r)==row[2] and r["spec_sha256"]==row[0] and r["session"]==qs and r["episode"]==ep
            and r["oracle_id"]=="serial-expansion-qualification" and r["payload"]==c["payload"]
            and r["impulse"]==impulse(c["payload"],"histogram") and r["members"]==sorted(spec["cores"])
            and not r["updates"] and not r["shot_ids"],"serial expansion actual episode pin")
        verify_history(db,r,FOUR_POLICY,population_spec=spec)
        for peer in receivers:
            pair=next(a for a in r["serial_causal"]["attempts"] if a["members"]==sorted([producer,peer]))
            correct=pair["candidate"]==[c["expected"]]
            require(pair["assessment"]["verified"] is correct,"serial expansion independent pair result")
            scores[c["payload"][0]][peer]+=correct
        pins.append(row[2])
    mapping,qualified=_mapping(cohort,receivers,scores,parent_mapping,candidate)
    return mapping,qualified,pins


def qualify_serial_expansion(app,audit,candidate,cases,*,weight_budget_bytes,serial_budget,suite_budget):
    """No production admission; persist an independently re-readable proof."""
    require(type(audit) is Cooperation and audit is not app.cooperation,"serial expansion separate audit")
    _idle(audit)
    live_path=app.cooperation.db.execute("PRAGMA database_list").fetchone()[2]
    audit_path=audit.db.execute("PRAGMA database_list").fetchone()[2]
    require(not live_path or not audit_path or live_path!=audit_path,"serial expansion separate audit file")
    require(not audit.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name<>'cooperation_v1'").fetchone()
        and not audit.db.execute("SELECT 1 FROM cooperation_v1 LIMIT 1").fetchone(),"serial expansion empty audit")
    future,source,rows,spec,parent_mapping=_context(app,candidate,weight_budget_bytes)
    cohort=_cohort(app,cases);budget=normalize_budget(serial_budget);suite=normalize_budget(suite_budget)
    planned=dict.fromkeys(METRICS,0)
    for c in cohort:
        _,cap=plan(future,c["payload"],sorted(future.cores))
        require(all(cap[k]<=budget[k] for k in METRICS),"serial expansion episode budget exceeded")
        for k in METRICS:planned[k]+=cap[k]
    require(all(planned[k]<=suite[k] for k in METRICS),"serial expansion suite budget exceeded")
    q=SocialPopulation(audit,future.cores.values(),width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
    require(q.spec==spec,"serial expansion prospective spec")
    qs="expand-"+_hash([app.session,source,spec,cohort])[:48]
    for i,c in enumerate(cohort):
        y=c["expected"]
        def oracle(v):
            ok=v==(y,);return ok,1. if ok else 0. if v==(0.,) else -1.
        p=c["payload"];q.run(qs,f"qual-{i}",impulse(p,"histogram"),p,oracle,
            oracle_id="serial-expansion-qualification",learn=False,recall=False,all_active=True,serial_budget=budget)
    mapping,qualified,pins=_actual(audit,qs,spec,cohort,parent_mapping,candidate.id)
    require(_boundary(app.cooperation.db,app.session,app._spec)==source,"serial expansion live source changed")
    record={"contract":CONTRACT,"session":app.session,"parent_source":source,"parent_qualification":app._qualification,
        "candidate":candidate.id,"prospective_spec":spec,"materials":rows,"cohort":cohort,"dataset_sha256":_hash(cohort),
        "qualification_session":qs,"receipt_pins":pins,"receivers":mapping,"qualified":qualified,
        "weight_budget_bytes":weight_budget_bytes,"serial_budget":budget,"suite_budget":suite,"planned":planned}
    sha=_put(audit,app.session,record)
    return {"record":record,"sha256":sha}


def read_serial_expansion(app,audit,candidate,sha):
    """Revalidate positive actual proof against still-current parent."""
    require(type(audit) is Cooperation and audit is not app.cooperation,"serial expansion separate audit")
    record=_get(audit,app.session,sha)
    require(record.get("contract")==CONTRACT and record.get("session")==app.session and record.get("candidate")==candidate.id,
        "serial expansion proof contract")
    future,source,rows,spec,parent_mapping=_context(app,candidate,record["weight_budget_bytes"])
    require(record["parent_source"]==source and record["parent_qualification"]==app._qualification and
        record["materials"]==rows and record["prospective_spec"]==spec,"serial expansion stale proof")
    cohort=_cohort(app,[c["payload"] for c in record["cohort"]])
    require(cohort==record["cohort"] and _hash(cohort)==record["dataset_sha256"],"serial expansion cohort pin")
    mapping,qualified,pins=_actual(audit,record["qualification_session"],spec,cohort,parent_mapping,candidate.id)
    require(qualified and record["qualified"] is True and mapping==record["receivers"] and pins==record["receipt_pins"],
        "serial expansion qualification rejected")
    return record
