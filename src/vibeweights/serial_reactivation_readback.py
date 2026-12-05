"""Read-only revalidation of current archived-state utility evidence.

The host must independently pin both the actual report and ordered cohort.
No construction, state transition, policy authorization or model execution.
"""
import json
from collections import Counter
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash
from .managed_serial_application import _get,_episode,_weight_cap,MAX_EPISODES
from .managed_expanded_serial import _boundary,_event
from .managed_serial_retention import _signature
from .social_revisions import history
from .social_selection import residency_snapshot
from .social_serial import METRICS,normalize_budget,FOUR_POLICY
from .social_serial_context import impulse
from .serial_archive import _archive_boundary,CONTRACT as ARCHIVE,CHECKPOINT,require
from .serial_selection_readback import read_serial_selection_evidence,_head_pin,_budget_values,_check_attempts
from .serial_reactivation_evidence import CONTRACT,ARMS,score,_separate

READBACK="serial-reactivation-utility-readback-v1"


def _episodes(db,session):
    return db.execute("SELECT episode,spec_sha,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",
        (session,)).fetchall()


def _prefix(original,audit,session,extra):
    a=_episodes(original,session);b=_episodes(audit,session)
    require(b[:len(a)]==a and len(b)==len(a)+extra<=MAX_EPISODES,"reactivation readback audit prefix")
    return b[len(a):]


def _actual_record(rr,pin,case,arm,*,excluded,owner,graph,state,oracle_id,per,head_pin):
    """Check execution context, every causal assessment, and frozen eligibility."""
    p=case["payload"];supported=_signature(p) is not None
    require(rr["payload"]==p and rr["impulse"]==impulse(p,"histogram") and rr["oracle_id"]==oracle_id
        and not rr["updates"] and not rr["shot_ids"] and not rr.get("selection_intervention")
        and not set(excluded)&set(rr["members"]) and rr["serial_causal"]["initial_heads_sha256"]==head_pin,
        "reactivation readback frozen receipt")
    if arm=="archived":
        require(rr.get("residency")==state and not rr.get("selection_exclusions"),"reactivation readback archived arm")
    else:
        require(not rr.get("residency") and rr.get("selection_exclusions",[])==excluded,
            "reactivation readback diagnostic exclusions")
    usage=_check_attempts(rr,case["oracle"],per)
    require(supported or usage["native_forwards"]==0,"reactivation readback unsupported work")
    correct=rr["verified"] if supported else not rr["verified"] and rr["released"] is None
    owner_pair=any(x["members"]==sorted([owner,graph]) and x["assessment"]["verified"]
        for x in rr["serial_causal"]["attempts"])
    return {"episode":rr["episode"],"receipt_sha256":pin,"correct":correct,"released":rr["released"],
        "verified":rr["verified"],"members":rr["members"],"owner_pair":owner_pair,
        "native_forwards":usage["native_forwards"],"owner_steps":usage["owner_steps"]},usage


def read_reactivation_evidence(live,source,selection_audit,archive_audit,full_audit,session,report_sha256,cases,*,
                               checkpoint_sha256,dataset_sha256,selection_cases,evidence_oracle_id,
                               oracle_id,verifier_sha256):
    try:
        return _read(live,source,selection_audit,archive_audit,full_audit,session,report_sha256,cases,
            checkpoint_sha256,dataset_sha256,selection_cases,evidence_oracle_id,oracle_id,verifier_sha256)
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,AttributeError) as e:
        raise ContractError("reactivation readback schema") from e


def _read(live,source,selection_audit,archive_audit,full_audit,session,pin,cases,
          checkpoint_sha256,dataset_sha256,selection_cases,evidence_oracle_id,oracle_id,verifier_sha256):
    identifier(session);identifier(oracle_id)
    _separate([live,source,selection_audit,archive_audit,full_audit],[])
    report=_get(full_audit,session,pin)
    require(report["contract"]==CONTRACT and report["session"]==session
        and report["checkpoint_sha256"]==checkpoint_sha256 and report["dataset_sha256"]==dataset_sha256
        and report["oracle_id"]==oracle_id and report["reactivation_authorized"] is False,
        "reactivation readback pinned report")
    cp=_get(live,session,checkpoint_sha256);chain=history(live.db,session);spec=chain[-1][0]
    expansion,expansion_pin=_event(live.db,session,chain);state=residency_snapshot(live.db,session,chain)
    require(spec["credit_policy"]==FOUR_POLICY and cp["contract"]==CHECKPOINT and cp["session"]==session
        and cp["state"]==state and state["revision"]==1 and len(state["archived"])==1,
        "reactivation readback archive checkpoint")
    event=json.loads(live.db.execute("SELECT event FROM social_selection_events_v1 WHERE session=? AND revision=1",(session,)).fetchone()[0])
    auth=json.loads(live.db.execute("SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",
        (session,event["report_id"])).fetchone()[0])
    owner=state["archived"][0];unavailable=report["unavailable"];pair=sorted([owner,unavailable])
    require(_hash(auth)==event["report_id"]==cp["authorization_sha256"]==report["archive_authorization_sha256"]
        and auth["contract"]==ARCHIVE and auth["owner"]==owner==report["owner"]
        and auth["verifier_sha256"]==verifier_sha256 and auth["oracle_id"]==report["archive_oracle_id"]
        and owner!=unavailable and any(x["owners"]==pair and x["constraint"]=="NOT_BOTH" for x in auth["exclusive_archive_sets"]),
        "reactivation readback original authorization")
    before=_archive_boundary(live.db,session,chain,expansion,auth,state)
    require(before==cp["boundary"]==report["source"],"reactivation readback stale source")
    original=read_serial_selection_evidence(source,selection_audit,session,auth["evidence_sha256"],selection_cases,
        dataset_sha256=auth["dataset_sha256"],oracle_id=evidence_oracle_id)
    pre=_boundary(source.db,session,chain,expansion)
    sel=_boundary(selection_audit.db,session,chain,expansion)
    require(history(source.db,session)==chain and original["source"]==pre==auth["source"]==report["prearchive_source"]
        and original["records_sha256"]==auth["records_sha256"] and original["owners"][owner]==auth["owner_decision"]
        and original["exclusive_archive_sets"]==auth["exclusive_archive_sets"] and sel==report["selection_audit_boundary"]
        and before["head_chain_sha256"]==pre["head_chain_sha256"] and before["head_revisions"]==pre["head_revisions"],
        "reactivation readback original proof")
    proof=_get(live,session,expansion["proof"]);materials=proof["materials"]
    for h in (source,selection_audit,archive_audit,full_audit):
        require(history(h.db,session)==chain and _event(h.db,session,chain)==(expansion,expansion_pin)
            and _get(h,session,expansion["proof"])==proof,"reactivation readback audit revision")
    require(_get(archive_audit,session,checkpoint_sha256)==cp and residency_snapshot(archive_audit.db,session,chain)==state,
        "reactivation readback archived audit checkpoint")
    aevent=json.loads(archive_audit.db.execute("SELECT event FROM social_selection_events_v1 WHERE session=? AND revision=1",(session,)).fetchone()[0])
    aauth=json.loads(archive_audit.db.execute("SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",
        (session,event["report_id"])).fetchone()[0])
    require(aevent==event and aauth==auth,"reactivation readback archived audit authorization")
    afinal=_archive_boundary(archive_audit.db,session,chain,expansion,auth,state)
    ffinal=_boundary(full_audit.db,session,chain,expansion)
    require(afinal==report["archive_audit_boundary"] and ffinal==report["full_audit_boundary"]
        and all(x["head_chain_sha256"]==before["head_chain_sha256"] and x["head_revisions"]==before["head_revisions"]
            for x in (afinal,ffinal)),"reactivation readback frozen audits")
    sizes={r["id"]:r["bytes"] for r in materials};owners=sorted(spec["cores"])
    require(len(sizes)==len(owners)==4 and {r["id"]:r["artifact_sha256"] for r in materials}==spec["cores"]
        and _hash(materials)==auth["material_sha256"]==cp["material_sha256"],"reactivation readback material pin")
    full=sum(sizes.values());retained=full-sizes[owner]
    require(full==report["full_bytes"]<=_weight_cap(report["weight_budget_bytes"])<=expansion["weight_budget_bytes"]
        and retained==report["retained_bytes"]==auth["projected_required_bytes"]
        and sizes[owner]==report["additional_owned_bytes"],"reactivation readback weight cap")
    excluded={"archived":[owner],"restored-normal":[],"archived-unavailable":pair,"restored-unavailable":[unavailable]}
    require(report["arms"]==excluded and type(cases) in (tuple,list) and 8<=len(cases)<=128,
        "reactivation readback matched arms")
    arows=_prefix(live.db,archive_audit.db,session,len(cases));frows=_prefix(source.db,full_audit.db,session,3*len(cases))
    per=normalize_budget(report["episode_budget"]);limit=normalize_budget(report["suite_budget"])
    require(per==normalize_budget(auth["episode_budget"]),"reactivation readback original episode cap")
    planned=_budget_values(report["planned"]);declared=_budget_values(report["actual"])
    seen=set();structures={c["structure"] for q in (proof,_get(source,session,proof["parent_qualification"])) for c in q["cohort"]}
    for h in (live,selection_audit):
        for raw, in h.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(session,)):
            p=json.loads(raw)["payload"];seen.add(_hash(p));sig=_signature(p)
            if sig is not None:structures.add(sig)
    data=[];counts=Counter()
    for c in cases:
        require(type(c) is dict and set(c)=={"family","payload","oracle"} and callable(c["oracle"]),
            "reactivation readback case schema")
        identifier(c["family"]);p=list(c["payload"]);sig=_signature(p);ph=_hash(p)
        require(ph not in seen and (sig is None or sig not in structures),"reactivation readback cohort overlap")
        seen.add(ph)
        if sig is not None:structures.add(sig)
        counts[c["family"]]+=1;data.append({"family":c["family"],"payload":p})
    require(len(counts)>=2 and min(counts.values())>=4 and _hash(data)==dataset_sha256,
        "reactivation readback independent cohort")
    graph=next(r["id"] for r in materials if r["kind"]=="graph")
    records=[];actual=dict.fromkeys(METRICS,0);ordered_a=[];ordered_f=[]
    for i,c in enumerate(data):
        arms={}
        for arm in ARMS:
            is_archived=arm=="archived";host=archive_audit if is_archived else full_audit
            ep="react191-"+_hash([checkpoint_sha256,dataset_sha256,i,arm])[:48]
            rr,rpin=_episode(host.db,session,ep,spec);ex=excluded[arm]
            arms[arm],usage=_actual_record(rr,rpin,{**c,"oracle":cases[i]["oracle"]},arm,
                excluded=ex,owner=owner,graph=graph,state=state,oracle_id=auth["oracle_id"] if is_archived else oracle_id,
                per=per,head_pin=_head_pin(live.db,session,[o for o in owners if o not in ex]))
            for k in METRICS:actual[k]+=usage[k]
            (ordered_a if is_archived else ordered_f).append((ep,rr["spec_sha256"],rpin))
        records.append({"case":i,"family":c["family"],"payload_sha256":_hash(c["payload"]),"arms":arms})
    require(arows==ordered_a and frows==ordered_f and _hash(records)==report["records_sha256"]
        and actual==declared and all(actual[k]<=planned[k]<=limit[k] for k in METRICS),
        "reactivation readback actual records/budget")
    decision=score(records)
    require(all(report[k]==v for k,v in decision.items()) and
        _archive_boundary(live.db,session,chain,expansion,auth,state)==before and
        _boundary(source.db,session,chain,expansion)==pre and _boundary(selection_audit.db,session,chain,expansion)==sel
        and _archive_boundary(archive_audit.db,session,chain,expansion,auth,state)==afinal
        and _boundary(full_audit.db,session,chain,expansion)==ffinal,"reactivation readback decisions or source changed")
    return {"contract":READBACK,"report_sha256":pin,"checkpoint_sha256":checkpoint_sha256,
        "dataset_sha256":dataset_sha256,"records_sha256":report["records_sha256"],
        "owner":owner,"unavailable":unavailable,"source":before,"additional_owned_bytes":sizes[owner],
        "actual":actual,**decision}
