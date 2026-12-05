"""Cold readback of serial selection evidence. No selection authorization.

A trusted host pins a report and independently supplies the same ordered
cohort and verifier callbacks. Read the actual audit receipts again, not
just the report's claimed decisions. Neither database is modified.
"""
import json
import math
from collections import Counter
from itertools import combinations

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .managed_serial_application import _idle,_get,_episode,MAX_EPISODES
from .managed_expanded_serial import _boundary,_event
from .managed_serial_retention import _signature
from .social_revisions import history
from .social_serial import FOUR_POLICY,METRICS,normalize_budget
from .social_serial_context import impulse
from .serial_selection_evidence import CONTRACT,_key,recommendations


def require(ok,why):
    if not ok:raise ContractError(why)


def _head_pin(db,session,eligible):
    pins=[]
    for owner in sorted(eligible):
        for peer in ["",*sorted(set(eligible)-{owner})]:
            row=db.execute("SELECT revision,sha FROM social_heads_v1 WHERE session=? AND owner=? AND peer=? ORDER BY revision DESC LIMIT 1",
                (session,owner,peer)).fetchone()
            pins.append([owner,peer,*(row or (0,""))])
    return _hash(pins)


def _budget_values(v):
    require(type(v) is dict and set(v)==set(METRICS) and
        all(type(x) is int and 0<=x<=2**40 for x in v.values()),"serial selection readback budget values")
    return v


def _check_attempts(rr,oracle,per):
    serial=rr["serial_causal"]
    require(serial["contract"]==FOUR_POLICY and serial["budget"]==per,"serial selection readback episode budget")
    planned=_budget_values(serial["planned"]);actual=_budget_values(serial["actual"])
    total=dict.fromkeys(METRICS,0)
    for a in serial["attempts"]:
        values=a["contributions"]
        require(set(values)==set(a["members"]) and all(type(v) is list and len(v)==1 and
            type(v[0]) in (int,float) and v[0] in (-1.,0.,1.) for v in values.values()),
            "serial selection readback contributions")
        candidate=[math.fsum(v[0] for v in values.values())]
        require(candidate==a["candidate"],"serial selection readback candidate")
        ok,u=oracle(tuple(candidate))
        require(type(ok) is bool and type(u) in (int,float) and math.isfinite(u) and -1<=u<=1,
            "serial selection readback oracle")
        expected={"verified":bool(ok and candidate[0] in (-1.,1.)),"utility":float(u)}
        require(a["assessment"]==expected,"serial selection readback independent assessment")
        usage=_budget_values(a["usage"])
        require(usage["subsets"]==usage["oracle_calls"]==1 and usage["owner_steps"]==len(a["members"]),
            "serial selection readback work accounting")
        for k in METRICS:total[k]+=usage[k]
    require(total==actual and all(actual[k]<=planned[k]<=per[k] for k in METRICS),
        "serial selection readback actual budget")
    require(rr["utility"]==serial["attempts"][-1]["assessment"]["utility"] and
        rr["core_calls"]==actual["owner_steps"] and rr["oracle_calls"]==actual["oracle_calls"],
        "serial selection readback receipt accounting")
    return actual


def read_serial_selection_evidence(live,audit,session,report_sha256,cases,*,dataset_sha256,oracle_id):
    """Cold current-source proof revalidation; even valid evidence is not authority."""
    try:
        return _read(live,audit,session,report_sha256,cases,dataset_sha256,oracle_id)
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,AttributeError) as e:
        raise ContractError("serial selection readback schema") from e


def _read(live,audit,session,report_sha256,cases,dataset_sha256,oracle_id):
    identifier(session);identifier(oracle_id)
    require(type(live) is Cooperation and type(audit) is Cooperation and live is not audit and live.db is not audit.db,
        "serial selection readback separate host")
    _idle(live);_idle(audit)
    lp=live.db.execute("PRAGMA database_list").fetchone()[2];ap=audit.db.execute("PRAGMA database_list").fetchone()[2]
    require(not lp or not ap or lp!=ap,"serial selection readback separate files")
    report=_get(audit,session,report_sha256)
    require(report["contract"]==CONTRACT and report["session"]==session and report["oracle_id"]==oracle_id
        and report["dataset_sha256"]==dataset_sha256 and report["selection_authorized"] is False,
        "serial selection readback pinned report")
    chain=history(live.db,session);event,event_pin=_event(live.db,session,chain)
    spec=chain[-1][0];require(spec["credit_policy"]==FOUR_POLICY,"serial selection readback policy")
    source=_boundary(live.db,session,chain,event)
    require(source==report["source"] and report["expansion_sha256"]==event_pin and
        report["qualification_sha256"]==event["proof"],"serial selection readback stale source")
    require(history(audit.db,session)==chain and _event(audit.db,session,chain)==(event,event_pin),
        "serial selection readback audit revision")
    final=_boundary(audit.db,session,chain,event)
    require(final==report["audit_boundary"] and final["head_chain_sha256"]==source["head_chain_sha256"]
        and final["head_revisions"]==source["head_revisions"],"serial selection readback audit boundary")
    def episodes(db):
        return db.execute("SELECT episode,spec_sha,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
    live_rows=episodes(live.db);audit_rows=episodes(audit.db)
    require(audit_rows[:len(live_rows)]==live_rows,"serial selection readback audit source prefix")
    proof=_get(live,session,event["proof"]);original=_get(live,session,proof["parent_qualification"])
    require(_get(audit,session,event["proof"])==proof and
        _get(audit,session,proof["parent_qualification"])==original,"serial selection readback audit proof")
    materials=proof["materials"];owners=sorted(spec["cores"]);receivers=sorted(r["id"] for r in materials if r["kind"]=="receiver")
    sizes={r["id"]:r["bytes"] for r in materials}
    require(len(owners)==4 and len(receivers)==3 and set(sizes)==set(owners) and
        {r["id"]:r["artifact_sha256"] for r in materials}==spec["cores"] and
        type(report["weight_budget_bytes"]) is int and sum(sizes.values())<=report["weight_budget_bytes"]<=event["weight_budget_bytes"],
        "serial selection readback material budget")
    arms=[(),*((o,) for o in owners),*combinations(receivers,2)]
    require(report["arms"]==[list(a) for a in arms] and type(cases) in (tuple,list) and 8<=len(cases)<=128
        and len(audit_rows)==len(live_rows)+len(cases)*len(arms)<=MAX_EPISODES,"serial selection readback coverage")
    per=normalize_budget(report["episode_budget"]);limits=normalize_budget(report["suite_budget"])
    planned=_budget_values(report["planned"]);declared_actual=_budget_values(report["actual"])
    seen=set();structures={c["structure"] for q in (proof,original) for c in q["cohort"]}
    exposure={o:set() for o in owners}
    for raw, in live.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(session,)):
        r=json.loads(raw);p=r["payload"];sig=_signature(p);pin=_hash(p);seen.add(pin)
        if sig is not None:structures.add(sig)
        if sig is not None and r["verified"] and r["updates"] and not r.get("selection_exclusions"):
            for o in r["members"]:exposure[o].add(pin)
    data=[];counts=Counter()
    for c in cases:
        require(type(c) is dict and set(c)=={"family","payload","oracle"} and callable(c["oracle"]),
            "serial selection readback case schema")
        identifier(c["family"]);p=list(c["payload"]);sig=_signature(p);pin=_hash(p)
        require(pin not in seen and (sig is None or sig not in structures),"serial selection readback overlap")
        seen.add(pin)
        if sig is not None:structures.add(sig)
        counts[c["family"]]+=1;data.append({"family":c["family"],"payload":p})
    require(len(counts)>=2 and min(counts.values())>=4 and _hash(data)==dataset_sha256,
        "serial selection readback independent cohort")
    records=[];actual=dict.fromkeys(METRICS,0);ordered=[]
    for i,c in enumerate(data):
        p=c["payload"];supported=_signature(p) is not None;values={}
        for excluded in arms:
            ep="select187-"+_hash([source,dataset_sha256,i,list(excluded)])[:48]
            rr,pin=_episode(audit.db,session,ep,spec)
            require(rr["payload"]==p and rr["impulse"]==impulse(p,"histogram") and rr["oracle_id"]==oracle_id
                and rr.get("selection_exclusions",[])==list(excluded) and not rr["updates"] and not rr["shot_ids"]
                and not set(excluded)&set(rr["members"]) and not rr.get("selection_intervention")
                and rr["serial_causal"]["initial_heads_sha256"]==_head_pin(live.db,session,[o for o in owners if o not in excluded]),
                "serial selection readback frozen actual receipt")
            usage=_check_attempts(rr,cases[i]["oracle"],per)
            require(supported or usage["native_forwards"]==0,"serial selection readback unsupported work")
            for k in METRICS:actual[k]+=usage[k]
            correct=rr["verified"] if supported else not rr["verified"] and rr["released"] is None
            values[_key(excluded)]={"episode":ep,"receipt_sha256":pin,"correct":correct,"verified":rr["verified"],
                "released":rr["released"],"utility":rr["utility"],"members":rr["members"],
                "native_forwards":usage["native_forwards"],"owner_steps":usage["owner_steps"]}
            ordered.append((ep,rr["spec_sha256"],pin))
        records.append({"case":i,"family":c["family"],"payload_sha256":_hash(p),"arms":values})
    require(audit_rows[len(live_rows):]==ordered and _hash(records)==report["records_sha256"] and
        actual==declared_actual and all(actual[k]<=planned[k]<=limits[k] for k in METRICS),
        "serial selection readback actual evidence pins")
    decisions,conflicts=recommendations(owners,receivers,records,{o:len(v) for o,v in exposure.items()},sizes)
    require(decisions==report["owners"] and conflicts==report["exclusive_archive_sets"] and
        _boundary(live.db,session,chain,event)==source and _boundary(audit.db,session,chain,event)==final,
        "serial selection readback recommendations or source changed")
    return {"contract":"serial-selection-readback-v1","report_sha256":report_sha256,"source":source,
        "records_sha256":report["records_sha256"],"owners":decisions,"exclusive_archive_sets":conflicts,
        "actual":actual,"selection_authorized":False}
