"""Independent frozen serial retention diagnostics, not archive authorization.

Actual natural baseline and one exclusion per owner on a separate trusted
audit database. The live population, head journal and residency never
change. Every arm runs the existing complete serial causal protocol.
A measured loss protects an owner; no loss is not sufficient to archive.
Fixed dev172 contextual topology only. No automatic selection or physical
GPU/UMA claim. Host supplies independent cases and explicit whole-suite
logical limits in addition to the application's per-episode cap.
"""
from collections import Counter
import json

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .managed_serial_application import (ManagedSerialApplication,_boundary,_episode,_put,
    _idle,_qualification_check,_weight_cap,MAX_EPISODES)
from .social_learning import SocialPopulation
from .social_serial import CONTEXT_POLICY,METRICS,normalize_budget,plan
from .social_serial_context import native_payload,impulse
from .reachability_protocol import decode,structural_signature

CONTRACT="managed-serial-retention-diagnostic-v1"


def require(ok,why):
    if not ok:raise ContractError(why)


def _signature(payload):
    raw=native_payload(payload)
    return None if raw is None else structural_signature(*decode(raw)[:2])


def _suite(app,cases):
    require(type(cases) in (tuple,list) and 8<=len(cases)<=128,"serial retention case bound")
    seen=set();structures=set(app._qualified_structures);counts=Counter()
    for raw, in app.cooperation.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(app.session,)):
        r=json.loads(raw);sig=_signature(r["payload"])
        if sig is not None:structures.add(sig)
        seen.add(_hash(r["payload"]))
    rows=[]
    for c in cases:
        require(type(c) is dict and set(c)=={"family","payload","oracle"} and callable(c["oracle"]),
            "serial retention case schema")
        identifier(c["family"])
        require(type(c["payload"]) in (tuple,list),"serial retention numeric payload")
        p=list(c["payload"]);sig=_signature(p);key=_hash(p)
        require(key not in seen and (sig is None or sig not in structures),"serial retention historical or cohort overlap")
        seen.add(key)
        if sig is not None:structures.add(sig)
        counts[c["family"]]+=1;rows.append((c["family"],p,c["oracle"]))
    require(len(counts)>=2 and min(counts.values())>=4,"serial retention family coverage")
    return rows


def evaluate_serial_retention(app,audit,cases,*,weight_budget_bytes,suite_budget):
    """Retain actual matched diagnostic receipts in an initially empty audit DB.

    Audit DB contains an exact snapshot of live history and each new
    frozen arm. It is not a production handle and cannot authorize a
    selection event. No oracle or native forward occurs before conservative
    preflight of every arm and suite. On error the audit may hold a partial
    diagnostic, but no complete report is returned or stored.
    """
    require(type(app) is ManagedSerialApplication and type(audit) is Cooperation and audit is not app.cooperation,
        "serial retention separate audit host")
    _idle(app.cooperation);_idle(audit)
    require(audit.db is not app.cooperation.db and not audit.db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name<>'cooperation_v1'").fetchone()
        and not audit.db.execute("SELECT 1 FROM cooperation_v1 LIMIT 1").fetchone(),
        "serial retention empty audit database")
    # Reject a second connection to the same file before backup.
    live_path=app.cooperation.db.execute("PRAGMA database_list").fetchone()[2]
    audit_path=audit.db.execute("PRAGMA database_list").fetchone()[2]
    require(not live_path or not audit_path or live_path!=audit_path,"serial retention separate audit file")
    resources=app.resources()
    require(app._pop is not None and resources["resident_bytes"]==resources["required_bytes"],
        "serial retention explicit preparation")
    require(resources["required_bytes"]<=_weight_cap(weight_budget_bytes),"serial retention weight budget exceeded")
    limits=normalize_budget(suite_budget)
    source=_boundary(app.cooperation.db,app.session,app._spec)
    _qualification_check(app.cooperation,app.session,app.root,app._materials,app._qualification)
    rows=_suite(app,cases);owners=sorted(app._spec["cores"])
    require(source["episodes"]+len(rows)*(1+len(owners))<=MAX_EPISODES,"serial retention audit episode bound")
    planned=dict.fromkeys(METRICS,0)
    for family,p,_ in rows:
        for excluded in [None,*owners]:
            eligible=[k for k in owners if k!=excluded]
            _,cap=plan(app._pop,p,eligible)
            require(all(cap[k]<=app._budget[k] for k in METRICS),"serial retention episode budget exceeded")
            for k in METRICS:planned[k]+=cap[k]
    require(all(planned[k]<=limits[k] for k in METRICS),"serial retention suite budget exceeded")
    app.cooperation.db.backup(audit.db)
    q=SocialPopulation(audit,app._pop.cores.values(),width=32,credit_policy=CONTEXT_POLICY,
        impulse_source_sha256=app._spec["impulse_source_sha256"])
    require(q.spec==app._spec and _boundary(audit.db,app.session,q.spec)==source,"serial retention exact audit source")
    actual=dict.fromkeys(METRICS,0);records=[];families={};stats={k:{} for k in owners}
    dataset=[{"family":f,"payload":p} for f,p,_ in rows]
    dataset_pin=_hash(dataset)
    for i,(family,p,oracle) in enumerate(rows):
        arms={}
        for arm,excluded in enumerate([None,*owners]):
            ep="retain-"+_hash([source,dataset_pin,i,arm])[:48]
            kwargs={} if excluded is None else {"selection_intervention":(excluded,"exclude")}
            r=q.run(app.session,ep,impulse(p,"histogram"),p,oracle,oracle_id=app.oracle_id,
                learn=False,recall=True,all_active=False,seed=i,serial_budget=app._budget,**kwargs)
            rr,sha=_episode(audit.db,app.session,ep,q.spec)
            require(not r["historical"] and not rr["updates"] and not rr["shot_ids"] and
                (excluded is None or excluded not in rr["scores"] and excluded not in rr["members"]),
                "serial retention frozen natural intervention")
            usage=rr["serial_causal"]["actual"]
            for k in METRICS:actual[k]+=usage[k]
            arms["baseline" if excluded is None else "exclude-"+excluded]={"episode":ep,"receipt_sha256":sha,
                "members":rr["members"],"verified":rr["verified"],"released":rr["released"],
                "utility":rr["utility"],"native_forwards":usage["native_forwards"]}
        a=arms["baseline"]
        f=families.setdefault(family,{"cases":0,"verified":0,"native_forwards":0})
        f["cases"]+=1;f["verified"]+=a["verified"];f["native_forwards"]+=a["native_forwards"]
        for owner in owners:
            b=arms["exclude-"+owner];s=stats[owner].setdefault(family,{"cases":0,"baseline_verified":0,"excluded_verified":0,
                "regressions":0,"improvements":0,"utility_losses":0,"utility_gains":0})
            s["cases"]+=1;s["baseline_verified"]+=a["verified"];s["excluded_verified"]+=b["verified"]
            s["regressions"]+=a["verified"] and not b["verified"];s["improvements"]+=b["verified"] and not a["verified"]
            s["utility_losses"]+=b["utility"]<a["utility"]-1e-12;s["utility_gains"]+=a["utility"]<b["utility"]-1e-12
        records.append({"case":i,"family":family,"payload_sha256":_hash(p),"arms":arms})
    final=_boundary(audit.db,app.session,q.spec)
    require(final["head_chain_sha256"]==source["head_chain_sha256"] and final["head_revisions"]==source["head_revisions"]
        and final["episodes"]==source["episodes"]+len(rows)*(1+len(owners)) and
        _boundary(app.cooperation.db,app.session,app._spec)==source and app.resources()==resources,
        "serial retention live source preserved")
    require(all(actual[k]<=planned[k]<=limits[k] for k in METRICS),"serial retention actual suite budget")
    decisions={o:{"recommendation":"PROTECT_MEASURED_CONTRIBUTION" if any(
        s["regressions"] or s["utility_losses"] for s in stats[o].values()) else "RETAIN_UNRESOLVED",
        "families":stats[o]} for o in owners}
    report={"contract":CONTRACT,"session":app.session,"verifier_sha256":app._verifier,
        "qualification_sha256":app._qualification,"source":source,"audit_boundary":final,
        "dataset_sha256":dataset_pin,"records_sha256":_hash(records),"families":families,"owners":decisions,
        "weight_budget_bytes":weight_budget_bytes,"required_bytes":resources["required_bytes"],
        "suite_budget":limits,"planned":planned,"actual":actual,"selection_authorized":False}
    sha=_put(audit,app.session,report)
    return {"report":report,"sha256":sha,"records":records}
