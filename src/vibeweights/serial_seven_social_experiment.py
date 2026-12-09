"""Bounded seven-owner social experiment on a restored actual source.

Uses existing local workspace, consent and causal credit functions.
Separate experimental evidence only; no persistent population receipt,
runtime admission, or new semantic routing. Negative results retained.
"""
from .qwen3_fragments import _hash
from .serial_persistent_runtime import _head_pin
from .serial_perception_migration import encode
from .social_serial import require,credit,METRICS,ZERO
from .social_serial_consent import pair_credit
from .social_serial_context import activation_targets
from .serial_assimilation import independent_activation
from .serial_frozen_shortest_baseline import assess
from .serial_seven_frozen_diagnostic import BUDGET,execute_selected
from .serial_seven_local_learning import select,step
from .serial_temporal_peer import NEW_OWNER,TemporalSkillPeer

CONTRACT="serial-seven-social-experiment-v1"
ARMS=("plastic","frozen")
PHASES=("practice","held")

def schedule(data):
    require(set(data)==set(PHASES) and all(len(data[p])==128 for p in PHASES),
            "seven bounded mixed schedule")
    return [{"phase":p,"episode":f"{p}-{i}","payload_sha256":_hash(r["payload"]),
             "seed":int(_hash([234101,p,i])[:16],16)%2**63}
            for p in PHASES for i,r in enumerate(data[p])]

def oracle_for(expected):
    require(expected is None or expected in (-1.,1.),"seven exact external answer")
    def verify(values):
        if expected is None:return False,0. if values==(0.,) else -1.
        ok=values==(expected,)
        return ok,1. if ok else 0. if values==(0.,) else -1.
    return verify

def causal(rows,members,oracle):
    assess({"attempts":rows},oracle)
    results={}
    for a in rows:
        results[tuple(a["members"])]={**a,"candidate":[a["candidate"]],
                     "assessment":{"verified":a["verified"],"utility":a["utility"]}}
    group=tuple(members);full=results[group];empty=results[()]["assessment"]
    solo={o:results[(o,)]["assessment"] for o in group}
    without={o:results[tuple(k for k in group if k!=o)]["assessment"] for o in group}
    marginal,participation,independent=credit(full["assessment"],without,empty,solo)
    pair=pair_credit(None,group,results,empty)
    activation=independent_activation(activation_targets(group,pair),independent,results)
    require(NEW_OWNER not in pair,"seven temporal scalar has no producer partner credit")
    return {"full":full["assessment"],"candidate":full["candidate"],"solo":solo,"without":without,
            "marginal":marginal,"participation":participation,"independent":independent,
            "partner_credit":pair,"activation_credit":activation}

def run_arm(peers,bases,registry,data,*,arm,base_grant,expected_for):
    require(arm in ARMS and type(peers.get(NEW_OWNER)) is TemporalSkillPeer
            and {o:p.artifact_sha256 for o,p in sorted(peers.items())}==base_grant["owners"]
            and base_grant["contract"]==CONTRACT and base_grant["initial_heads_sha256"]==_head_pin(bases)
            and base_grant["schedule"]==schedule(data) and base_grant["cohort_sha256"]==_hash(data)
            and base_grant["encoder_sha256"]==_hash(["numeric-leading-symbol-registry-v1",registry])
            and base_grant["budget"]==BUDGET and base_grant["admission_authorized"] is False
            and base_grant["population_episode_authorized"] is False,"seven exact experimental authority")
    heads=dict(bases);records=[];steps=[];totals=dict(ZERO)
    grant={**base_grant,"arm":arm,"experiment_population_sha256":_hash([_hash(base_grant),arm])}
    pin=_hash(grant);previous=pin
    for s,row in zip(grant["schedule"],[r for p in PHASES for r in data[p]]):
        p=row["payload"];phase=s["phase"];episode=s["episode"];z=encode(registry,p)
        require(_hash(p)==s["payload_sha256"],"seven exact scheduled payload")
        chosen=select(heads,z,peers,seed=s["seed"],explore=phase=="practice")
        before=_head_pin(heads)
        ep_grant={**grant,"episode":episode,"current_heads_sha256":before,"previous_experiment_sha256":previous}
        planned,actual,attempts=execute_selected(peers,heads,z,p,episode=f"{arm}-{episode}",grant=ep_grant,
                               members=tuple(chosen["members"]),scope="dev234-seven-experiment")
        # Only now access external expected answer, never in selection or native execution.
        expected=expected_for(p);require(expected==row["expected"],"seven independent scheduled label")
        evidence=causal(attempts,chosen["members"],oracle_for(expected))
        update=None
        if arm=="plastic" and phase=="practice" and NEW_OWNER in chosen["members"]:
            heads[NEW_OWNER,""],update=step(heads[NEW_OWNER,""],z,evidence["activation_credit"][NEW_OWNER],
                                        episode=episode,owner=NEW_OWNER,previous_sha256=previous)
            steps.append(update)
        require(all(heads[k]==v for k,v in bases.items() if k!=(NEW_OWNER,"")),
                "seven inherited and non-self heads unchanged")
        released=evidence["candidate"] if evidence["full"]["verified"] else None
        record={"episode":episode,"phase":phase,"family":row["family"],"payload_sha256":_hash(p),
                "seed":s["seed"],"previous_sha256":previous,"initial_heads_sha256":before,
                "final_heads_sha256":_head_pin(heads),"selection":chosen,"planned":planned,"actual":actual,
                "attempts":attempts,"causal":evidence,"update":update,
                "released":released,"correct":released==([expected] if expected is not None else None)}
        previous=_hash(record);records.append({"record":record,"sha256":previous})
        for k in METRICS:totals[k]+=actual[k]
    require(len(records)==256 and all(v["record"]["update"] is None and not v["record"]["selection"]["shot_ids"]
                                       for v in records if v["record"]["phase"]=="held"),
            "seven exact frozen held suffix")
    held=[v["record"] for v in records if v["record"]["phase"]=="held"]
    summary={}
    for family in ("21","22","23","24","26","opaque"):
        rr=[v for v in held if v["family"]==family]
        summary[family]={"cases":len(rr),"correct":sum(v["correct"] for v in rr),
                         "new_self_activated":sum(NEW_OWNER in v["selection"]["self_activated"] for v in rr),
                         "new_participated":sum(NEW_OWNER in v["selection"]["members"] for v in rr),
                         "new_independent":sum(v["causal"]["independent"].get(NEW_OWNER,False) for v in rr),
                         "new_necessary":sum(v["causal"]["participation"].get(NEW_OWNER,0.)==1. for v in rr),
                         "native_forwards":sum(v["actual"]["native_forwards"] for v in rr)}
    return {"arm":arm,"grant_sha256":pin,"final_experiment_sha256":previous,
            "initial_heads_sha256":_head_pin(bases),"final_heads_sha256":_head_pin(heads),
            "final_heads":[[o,p,list(w),rev,h,origin] for (o,p),(w,rev,h,origin) in sorted(heads.items())],
            "steps":steps,"records":records,"held":summary,"actual":totals}

def experiment(peers,bases,registry,data,*,grant,expected_for):
    for p in peers.values():p.ready()
    arms={arm:run_arm(peers,bases,registry,data,arm=arm,base_grant=grant,expected_for=expected_for) for arm in ARMS}
    for p in peers.values():p.ready()
    p,f=(arms[k] for k in ARMS);a=p["held"];b=f["held"]
    scientific={"new_natural_exact":a["26"]["correct"]==a["26"]["new_self_activated"]==56,
                "new_causal_independent":a["26"]["new_necessary"]==a["26"]["new_independent"]==56,
                "frozen_no_new_competence":b["26"]["correct"]==b["26"]["new_self_activated"]==0,
                "old_retention":all(a[k]["correct"]==b[k]["correct"]==16 for k in ("21","22","23","24")),
                "new_no_old_interference":all(a[k]["new_participated"]==b[k]["new_participated"]==0
                                              for k in ("21","22","23","24","opaque")),
                "opaque_zero_native":all(v["opaque"]["correct"]==8 and v["opaque"]["native_forwards"]==0 for v in (a,b)),
                "actual_activation_learning":bool(p["steps"]) and p["final_heads_sha256"]!=p["initial_heads_sha256"],
                "frozen_heads_exact":not f["steps"] and f["initial_heads_sha256"]==f["final_heads_sha256"]}
    require(all(v["initial_heads_sha256"]==grant["initial_heads_sha256"] for v in arms.values()),
            "seven matched arm starting heads")
    report={"contract":CONTRACT,"status":"COMPLETED","measurement_pass":True,
            "assimilation_pass":all(scientific.values()),"scientific":scientific,"grant_sha256":_hash(grant),
            "arms":{k:{j:v[j] for j in ("held","actual","final_heads_sha256","final_experiment_sha256")}
                    |{"local_steps":len(v["steps"])} for k,v in arms.items()},
            "actual_experiment_episodes":512,"actual_population_episodes":0,
            "admission_authorized":False,"persistent_runtime_changed":False}
    return report,arms
