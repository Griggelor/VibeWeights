"""Four-owner frozen selection evidence; never a residency transition.

The host supplies independent cases and resources. Evaluate natural baseline,
all single removals and receiver-pair removals on a separate exact audit copy.
Recommendations are revision-bound, not permission to archive.
"""
from collections import Counter
from itertools import combinations
import json

from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .managed_serial_application import (_idle,_get,_put,_episode,_resident,_weight_cap,
    capture_material,MAX_EPISODES)
from .managed_expanded_serial import _boundary,_event
from .managed_serial_retention import _signature
from .social_learning import SocialPopulation
from .social_revisions import history
from .social_serial import FOUR_POLICY,METRICS,normalize_budget,plan
from .social_serial_context import impulse

CONTRACT="serial-evolutionary-selection-evidence-v1"
PROTECT="PROTECT_MEASURED_CONTRIBUTION"
RETAIN="RETAIN_UNRESOLVED"
ELIGIBLE="ELIGIBLE_FOR_SINGLE_ARCHIVE_EVALUATION"


def require(ok,why):
    if not ok:raise ContractError(why)


def _key(excluded):
    return "baseline" if not excluded else "exclude-"+"-".join(excluded)


def recommendations(owners,receiver_ids,records,exposure,material_bytes):
    """No ranking or transition. Exact case losses dominate cost and usage."""
    out={};conflicts=[]
    for owner in owners:
        families={}
        for row in records:
            a,b=(row["arms"][k] for k in ("baseline",_key((owner,))))
            s=families.setdefault(row["family"],{"cases":0,"baseline_failures":0,
                "losses":0,"natural_membership":0,"forwards_saved":0,"steps_saved":0})
            s["cases"]+=1;s["baseline_failures"]+=not a["correct"]
            s["losses"]+=a["correct"] and (not b["correct"] or b["released"]!=a["released"]
                or b["utility"]<a["utility"]-1e-12)
            s["natural_membership"]+=owner in a["members"] and a["verified"]
            s["forwards_saved"]+=a["native_forwards"]-b["native_forwards"]
            s["steps_saved"]+=a["owner_steps"]-b["owner_steps"]
        adequate=bool(families) and min(s["cases"] for s in families.values())>=4
        losses=sum(s["losses"] for s in families.values())
        baseline_failures=sum(s["baseline_failures"] for s in families.values())
        saved=sum(s["forwards_saved"] for s in families.values())
        steps_saved=sum(s["steps_saved"] for s in families.values())
        decision=PROTECT if losses else RETAIN
        if (not losses and not baseline_failures and adequate and owner in receiver_ids
            and exposure[owner]>=8 and sum(s["natural_membership"] for s in families.values())>=4
            and saved>0 and steps_saved>0 and material_bytes[owner]>0):
            decision=ELIGIBLE
        out[owner]={"recommendation":decision,"families":families,"distinct_verified_learning_inputs":exposure[owner],
            "owned_bytes":material_bytes[owner],"forwards_saved":saved,"steps_saved":steps_saved}
    for pair in combinations(sorted(receiver_ids),2):
        lost=[row["case"] for row in records if row["arms"]["baseline"]["correct"] and
            not row["arms"][_key(pair)]["correct"]]
        if lost and all(out[o]["recommendation"]==ELIGIBLE for o in pair):
            conflicts.append({"owners":list(pair),"lost_cases":lost,"constraint":"NOT_BOTH"})
    return out,conflicts


def evaluate_serial_selection(pop,session,audit,cases,*,material_root,weight_budget_bytes,
                              episode_budget,suite_budget,oracle_id):
    require(type(pop) is SocialPopulation and pop.credit_policy==FOUR_POLICY and
        type(audit) is Cooperation and audit is not pop._cooperation,"serial selection separate four-owner audit")
    identifier(session);identifier(oracle_id);_idle(pop._cooperation);_idle(audit)
    live_path=pop.db.execute("PRAGMA database_list").fetchone()[2]
    audit_path=audit.db.execute("PRAGMA database_list").fetchone()[2]
    require(pop.db is not audit.db and (not live_path or not audit_path or live_path!=audit_path)
        and not audit.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name<>'cooperation_v1'").fetchone()
        and not audit.db.execute("SELECT 1 FROM cooperation_v1 LIMIT 1").fetchone(),"serial selection empty separate audit")
    chain=history(pop.db,session);event,event_pin=_event(pop.db,session,chain)
    require(chain[-1][0]==pop.spec,"serial selection source population")
    proof=_get(pop._cooperation,session,event["proof"])
    materials=proof["materials"];sizes={r["id"]:r["bytes"] for r in materials}
    require({k:_resident(p) for k,p in pop.cores.items()}==sizes and
        sum(sizes.values())<=_weight_cap(weight_budget_bytes)<=event["weight_budget_bytes"],
        "serial selection weight preflight")
    require(capture_material(material_root,pop.cores.values(),receiver_count=3)==materials,
        "serial selection exact material")
    owners=sorted(pop.cores);receivers=sorted(r["id"] for r in materials if r["kind"]=="receiver")
    require(len(owners)==4 and len(receivers)==3,"serial selection topology")
    arms=[(),*((o,) for o in owners),*combinations(receivers,2)]
    before=_boundary(pop.db,session,chain,event)
    limits=normalize_budget(suite_budget);per=normalize_budget(episode_budget)
    require(type(cases) in (tuple,list) and 8<=len(cases)<=128 and
        before["episodes"]+len(cases)*len(arms)<=MAX_EPISODES,"serial selection case/episode bound")
    seen=set();structures=set()
    original=_get(pop._cooperation,session,proof["parent_qualification"])
    for q in (proof,original):
        structures.update(c["structure"] for c in q["cohort"])
    exposure={o:set() for o in owners}
    for raw, in pop.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(session,)):
        r=json.loads(raw);p=r["payload"];sig=_signature(p);pin=_hash(p);seen.add(pin)
        if sig is not None:structures.add(sig)
        if sig is not None and r["verified"] and r["updates"] and not r.get("selection_exclusions"):
            for o in r["members"]:exposure[o].add(pin)
    rows=[];counts=Counter();planned=dict.fromkeys(METRICS,0)
    for c in cases:
        require(type(c) is dict and set(c)=={"family","payload","oracle"} and callable(c["oracle"]),
            "serial selection case schema")
        identifier(c["family"]);p=list(c["payload"]);sig=_signature(p);pin=_hash(p)
        require(pin not in seen and (sig is None or sig not in structures),"serial selection cohort overlap")
        seen.add(pin)
        if sig is not None:structures.add(sig)
        counts[c["family"]]+=1;rows.append((c["family"],p,c["oracle"],sig is not None))
        for excluded in arms:
            _,cap=plan(pop,p,[o for o in owners if o not in excluded])
            require(all(cap[k]<=per[k] for k in METRICS),"serial selection episode budget")
            for k in METRICS:planned[k]+=cap[k]
    require(len(counts)>=2 and min(counts.values())>=4,"serial selection family coverage")
    require(all(planned[k]<=limits[k] for k in METRICS),"serial selection suite budget")
    dataset=[{"family":f,"payload":p} for f,p,_,_ in rows];dataset_pin=_hash(dataset)
    pop.db.backup(audit.db)
    q=SocialPopulation(audit,pop.cores.values(),width=32,credit_policy=FOUR_POLICY,
        impulse_source_sha256=pop.spec["impulse_source_sha256"])
    require(q.spec==pop.spec and _boundary(audit.db,session,chain,event)==before,"serial selection audit source")
    records=[];actual=dict.fromkeys(METRICS,0)
    for i,(family,p,oracle,supported) in enumerate(rows):
        values={}
        for excluded in arms:
            ep="select187-"+_hash([before,dataset_pin,i,list(excluded)])[:48]
            opts={"selection_exclusions":list(excluded)} if excluded else {}
            r=q.run(session,ep,impulse(p,"histogram"),p,oracle,oracle_id=oracle_id,
                learn=False,recall=True,all_active=False,seed=i,serial_budget=per,**opts)
            rr,pin=_episode(audit.db,session,ep,q.spec)
            require(not r["historical"] and rr["payload"]==p and not rr["updates"] and not rr["shot_ids"]
                and not set(excluded)&set(rr["members"]) and rr.get("selection_exclusions",[])==list(excluded),
                "serial selection frozen intervention")
            usage=rr["serial_causal"]["actual"]
            require(supported or usage["native_forwards"]==0,"serial selection unsupported native work")
            for k in METRICS:actual[k]+=usage[k]
            correct=rr["verified"] if supported else not rr["verified"] and rr["released"] is None
            values[_key(excluded)]={"episode":ep,"receipt_sha256":pin,"correct":correct,
                "verified":rr["verified"],"released":rr["released"],"utility":rr["utility"],
                "members":rr["members"],"native_forwards":usage["native_forwards"],"owner_steps":usage["owner_steps"]}
        records.append({"case":i,"family":family,"payload_sha256":_hash(p),"arms":values})
    after=_boundary(audit.db,session,chain,event)
    require(after["episodes"]==before["episodes"]+len(rows)*len(arms) and
        after["head_chain_sha256"]==before["head_chain_sha256"] and after["head_revisions"]==before["head_revisions"]
        and _boundary(pop.db,session,chain,event)==before and
        capture_material(material_root,pop.cores.values(),receiver_count=3)==materials,
        "serial selection frozen source")
    require(all(actual[k]<=planned[k]<=limits[k] for k in METRICS),"serial selection actual suite budget")
    decisions,conflicts=recommendations(owners,receivers,records,{o:len(v) for o,v in exposure.items()},sizes)
    report={"contract":CONTRACT,"session":session,"source":before,"audit_boundary":after,
        "expansion_sha256":event_pin,"qualification_sha256":event["proof"],"oracle_id":oracle_id,
        "dataset_sha256":dataset_pin,"records_sha256":_hash(records),"owners":decisions,
        "exclusive_archive_sets":conflicts,"arms":[list(a) for a in arms],"planned":planned,"actual":actual,
        "suite_budget":limits,"episode_budget":per,"weight_budget_bytes":weight_budget_bytes,
        "selection_authorized":False}
    return {"report":report,"sha256":_put(audit,session,report),"records":records}
