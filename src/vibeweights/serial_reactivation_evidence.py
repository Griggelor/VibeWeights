"""Frozen actual reactivation utility diagnostic; no residency transition.

The archived arm runs from a disposable copy of the exact current dev190
checkpoint. Full arms use a separate copy of the independently pinned
pre-archive history, whose heads have not changed through archive/restore.
Availability interventions are diagnostic exclusions only. No live event,
no head edit, no forced participation, no automatic reactivation authority.
"""
from collections import Counter
import json

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .native_material_registry import _root
from .managed_serial_application import (_idle,_get,_put,_construct,_release,_episode,
    _weight_cap,capture_material,MAX_EPISODES,IMPULSE)
from .managed_expanded_serial import _boundary,_event
from .managed_serial_retention import _signature
from .social_revisions import history
from .social_selection import residency_snapshot
from .social_learning import SocialPopulation
from .social_serial import FOUR_POLICY,METRICS,normalize_budget,plan
from .social_serial_context import impulse
from .serial_archive import _archive_boundary,CONTRACT as ARCHIVE,CHECKPOINT,require
from .serial_archive_restore import restore_archived,archived_descriptor
from .serial_selection_readback import read_serial_selection_evidence,_check_attempts

CONTRACT="serial-reactivation-utility-evidence-v1"
ARMS=("archived","restored-normal","archived-unavailable","restored-unavailable")


def score(records):
    """Preregistered loss-first, conditional resilience criteria; not authority."""
    families={}
    for row in records:
        x= row["arms"]
        a,b,c,d=(x[k] for k in ARMS)
        f=families.setdefault(row["family"],{"cases":0,"baseline_failures":0,"normal_losses":0,
            "restored_stress_failures":0,"stress_losses":0,"recoveries":0,"causal_recoveries":0,
            "normal_extra_forwards":0,"normal_extra_steps":0})
        f["cases"]+=1;f["baseline_failures"]+=not a["correct"]
        f["normal_losses"]+=not b["correct"] or b["released"]!=a["released"]
        f["restored_stress_failures"]+=not d["correct"] or d["released"]!=a["released"]
        f["stress_losses"]+=c["correct"] and (not d["correct"] or d["released"]!=c["released"])
        gain=a["correct"] and not c["correct"] and d["correct"] and d["released"]==a["released"]
        f["recoveries"]+=gain;f["causal_recoveries"]+=gain and d["owner_pair"]
        f["normal_extra_forwards"]+=b["native_forwards"]-a["native_forwards"]
        f["normal_extra_steps"]+=b["owner_steps"]-a["owner_steps"]
    total={k:sum(f[k] for f in families.values()) for k in next(iter(families.values()),{})}
    gates={"family_coverage":len(families)>=2 and all(f["cases"]>=4 for f in families.values()),
        "archived_baseline_correct":bool(total) and total["baseline_failures"]==0,
        "normal_retention":bool(total) and total["normal_losses"]==0,
        "restored_stress_retention":bool(total) and total["restored_stress_failures"]==0,
        "no_stress_regression":bool(total) and total["stress_losses"]==0,
        "causal_gain":bool(total) and total["recoveries"]>=8 and total["recoveries"]==total["causal_recoveries"]
            and sum(f["recoveries"]>=4 for f in families.values())>=2}
    return {"families":families,"total":total,"gates":gates,"conditional_resilience_pass":all(gates.values()),
        "reactivation_authorized":False}


def _separate(hosts,audits):
    for h in hosts:_idle(h)
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(len({id(h.db) for h in hosts})==len(hosts) and
        len(set(p for p in paths if p))==sum(bool(p) for p in paths),"reactivation distinct hosts")
    for h in audits:
        require(not h.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name<>'cooperation_v1'").fetchone()
            and not h.db.execute("SELECT 1 FROM cooperation_v1 LIMIT 1").fetchone(),"reactivation empty audits")


def evaluate_reactivation(live,source,selection_audit,archive_audit,full_audit,session,checkpoint_sha256,
                          cases,*,selection_cases,evidence_oracle_id,material_root,unavailable,
                          weight_budget_bytes,suite_budget,oracle_id,verifier_sha256):
    identifier(session);identifier(unavailable);identifier(oracle_id)
    _separate([live,source,selection_audit,archive_audit,full_audit],[archive_audit,full_audit])
    cp=_get(live,session,checkpoint_sha256);chain=history(live.db,session);expansion,_=_event(live.db,session,chain)
    state=residency_snapshot(live.db,session,chain)
    require(cp["contract"]==CHECKPOINT and cp["session"]==session and cp["state"]==state and
        state["revision"]==1 and len(state["archived"])==1,"reactivation current archived checkpoint")
    owner=state["archived"][0]
    event=json.loads(live.db.execute("SELECT event FROM social_selection_events_v1 WHERE session=? AND revision=1",(session,)).fetchone()[0])
    report=json.loads(live.db.execute("SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",
        (session,event["report_id"])).fetchone()[0])
    require(_hash(report)==event["report_id"]==cp["authorization_sha256"] and report["contract"]==ARCHIVE
        and report["verifier_sha256"]==verifier_sha256,"reactivation original authorization")
    before=_archive_boundary(live.db,session,chain,expansion,report,state)
    require(before==cp["boundary"],"reactivation stale checkpoint")
    pair=sorted([owner,unavailable])
    require(owner!=unavailable and any(x["owners"]==pair and x["constraint"]=="NOT_BOTH"
        for x in report["exclusive_archive_sets"]),"reactivation measured redundant partner")
    proof=_get(live,session,expansion["proof"]);materials=proof["materials"];root=_root(material_root)
    sizes={r["id"]:r["bytes"] for r in materials};full=sum(sizes.values());retained=full-sizes[owner]
    require(full<=_weight_cap(weight_budget_bytes)<=expansion["weight_budget_bytes"]
        and retained==report["projected_required_bytes"],"reactivation full weight preflight")
    require(_hash(materials)==report["material_sha256"]==cp["material_sha256"],"reactivation material pin")
    archived_descriptor(root,next(r for r in materials if r["id"]==owner))
    original=read_serial_selection_evidence(source,selection_audit,session,report["evidence_sha256"],selection_cases,
        dataset_sha256=report["dataset_sha256"],oracle_id=evidence_oracle_id)
    pre=_boundary(source.db,session,chain,expansion)
    require(history(source.db,session)==chain and _get(source,session,expansion["proof"])==proof
        and original["source"]==pre==report["source"] and original["records_sha256"]==report["records_sha256"]
        and original["owners"][owner]==report["owner_decision"]
        and original["exclusive_archive_sets"]==report["exclusive_archive_sets"]
        and before["head_chain_sha256"]==pre["head_chain_sha256"] and before["head_revisions"]==pre["head_revisions"],
        "reactivation unchanged proven heads")
    sel_before=_boundary(selection_audit.db,session,chain,expansion)
    per=normalize_budget(report["episode_budget"]);limit=normalize_budget(suite_budget)
    require(type(cases) in (tuple,list) and 8<=len(cases)<=128
        and before["episodes"]+len(cases)<=MAX_EPISODES and pre["episodes"]+3*len(cases)<=MAX_EPISODES,
        "reactivation case/episode bound")
    seen=set();structures=set()
    for q in (proof,_get(source,session,proof["parent_qualification"])):
        structures.update(c["structure"] for c in q["cohort"])
    for h in (live,selection_audit):
        for raw, in h.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(session,)):
            payload=json.loads(raw)["payload"];seen.add(_hash(payload));sig=_signature(payload)
            if sig is not None:structures.add(sig)
    rows=[];counts=Counter()
    for c in cases:
        require(type(c) is dict and set(c)=={"family","payload","oracle"} and callable(c["oracle"]),
            "reactivation case schema")
        identifier(c["family"]);p=list(c["payload"]);sig=_signature(p);pin=_hash(p)
        require(pin not in seen and (sig is None or sig not in structures),"reactivation cohort overlap")
        seen.add(pin)
        if sig is not None:structures.add(sig)
        counts[c["family"]]+=1;rows.append((c["family"],p,c["oracle"],sig is not None))
    require(len(counts)>=2 and min(counts.values())>=4,"reactivation family coverage")
    dataset=[{"family":f,"payload":p} for f,p,_,_ in rows];dataset_pin=_hash(dataset)
    exclude={"archived":[owner],"restored-normal":[],"archived-unavailable":pair,"restored-unavailable":[unavailable]}
    graph=next(r["id"] for r in materials if r["kind"]=="graph")
    records=[{"case":i,"family":f,"payload_sha256":_hash(p),"arms":{}} for i,(f,p,_,_) in enumerate(rows)]
    planned=dict.fromkeys(METRICS,0);actual=dict.fromkeys(METRICS,0)
    def record(rr,pin,i,arm):
        f,p,oracle,supported=rows[i];ex=exclude[arm]
        require(rr["payload"]==p and not rr["updates"] and not rr["shot_ids"] and not set(ex)&set(rr["members"]),
            "reactivation frozen eligibility")
        if arm=="archived":
            require(rr.get("residency")==state and not rr.get("selection_exclusions"),"reactivation actual archived arm")
        else:require(not rr.get("residency") and rr.get("selection_exclusions",[])==ex,"reactivation isolated availability arm")
        usage=_check_attempts(rr,oracle,per)
        require(supported or usage["native_forwards"]==0,"reactivation unsupported work")
        for k in METRICS:actual[k]+=usage[k]
        correct=rr["verified"] if supported else not rr["verified"] and rr["released"] is None
        owner_pair=any(x["members"]==sorted([owner,graph]) and x["assessment"]["verified"]
            for x in rr["serial_causal"]["attempts"])
        records[i]["arms"][arm]={"episode":rr["episode"],"receipt_sha256":pin,"correct":correct,
            "released":rr["released"],"verified":rr["verified"],"members":rr["members"],
            "owner_pair":owner_pair,"native_forwards":usage["native_forwards"],"owner_steps":usage["owner_steps"]}
    # Full diagnostic first; release before the retained-only runtime is constructed.
    source.db.backup(full_audit.db);peers=[]
    try:
        peers=_construct(root,materials,weight_budget_bytes,receiver_count=3)
        pop=SocialPopulation(full_audit,peers,width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
        require(pop.spec==chain[-1][0] and _boundary(full_audit.db,session,chain,expansion)==pre
            and capture_material(root,peers,receiver_count=3)==materials,"reactivation full audit identity")
        for _,p,_,_ in rows:
            for arm in ARMS:
                _,cap=plan(pop,p,[o for o in sorted(pop.cores) if o not in exclude[arm]])
                require(all(cap[k]<=per[k] for k in METRICS),"reactivation per-episode cap")
                for k in METRICS:planned[k]+=cap[k]
        require(all(planned[k]<=limit[k] for k in METRICS),"reactivation suite cap")
        for i,(_,p,oracle,_) in enumerate(rows):
            for arm in ARMS[1:]:
                ep="react191-"+_hash([checkpoint_sha256,dataset_pin,i,arm])[:48]
                opts={"selection_exclusions":exclude[arm]} if exclude[arm] else {}
                r=pop.run(session,ep,impulse(p,"histogram"),p,oracle,oracle_id=oracle_id,
                    learn=False,recall=True,all_active=False,seed=i,serial_budget=per,**opts)
                rr,pin=_episode(full_audit.db,session,ep,pop.spec);require(not r["historical"],"reactivation fresh diagnostic")
                record(rr,pin,i,arm)
        full_after=_boundary(full_audit.db,session,chain,expansion)
        require(full_after["episodes"]==pre["episodes"]+3*len(rows) and full_after["head_chain_sha256"]==pre["head_chain_sha256"]
            and full_after["head_revisions"]==pre["head_revisions"] and capture_material(root,peers,receiver_count=3)==materials,
            "reactivation full audit frozen")
    finally:_release(peers)
    live.db.backup(archive_audit.db);app=None
    try:
        app=restore_archived(archive_audit,session,checkpoint_sha256,source=source,audit=selection_audit,cases=selection_cases,
            evidence_oracle_id=evidence_oracle_id,material_root=root,weight_budget_bytes=retained,
            oracle_id=report["oracle_id"],verifier_sha256=verifier_sha256)
        require(app.resources()["resident_bytes"]==retained,"reactivation actual retained baseline")
        for i,(_,p,oracle,_) in enumerate(rows):
            ep="react191-"+_hash([checkpoint_sha256,dataset_pin,i,"archived"])[:48]
            out=app.run(ep,p,oracle,seed=i);record(out["receipt"],out["receipt_sha256"],i,"archived")
        archive_after=_archive_boundary(archive_audit.db,session,chain,expansion,report,state)
        require(archive_after["episodes"]==before["episodes"]+len(rows) and
            archive_after["head_chain_sha256"]==before["head_chain_sha256"] and archive_after["head_revisions"]==before["head_revisions"],
            "reactivation archived audit frozen")
    finally:
        if app is not None:app.release()
    require(all(actual[k]<=planned[k]<=limit[k] for k in METRICS) and
        _archive_boundary(live.db,session,chain,expansion,report,state)==before and
        _boundary(source.db,session,chain,expansion)==pre and _boundary(selection_audit.db,session,chain,expansion)==sel_before,
        "reactivation source/actual budget unchanged")
    decision=score(records)
    result={"contract":CONTRACT,"session":session,"checkpoint_sha256":checkpoint_sha256,
        "archive_authorization_sha256":_hash(report),"source":before,"prearchive_source":pre,
        "archive_audit_boundary":archive_after,"full_audit_boundary":full_after,"selection_audit_boundary":sel_before,
        "owner":owner,"unavailable":unavailable,"arms":exclude,"dataset_sha256":dataset_pin,"records_sha256":_hash(records),
        "weight_budget_bytes":weight_budget_bytes,"retained_bytes":retained,"full_bytes":full,
        "additional_owned_bytes":full-retained,"planned":planned,"actual":actual,"suite_budget":limit,
        "episode_budget":per,"oracle_id":oracle_id,"archive_oracle_id":report["oracle_id"],**decision,
        "scope":"conditional availability resilience in isolated matched audits; no live reactivation"}
    return {"report":result,"sha256":_put(full_audit,session,result),"records":records}
