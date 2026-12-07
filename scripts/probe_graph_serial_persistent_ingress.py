"""dev211 first cold ingress preflight on an actual fully learned dev209 store.

Use a separate research fixture disjoint from all pinned dev210 structures.
No new native execution, no training or teacher labels, no runtime changes.
The next acquisition experiment must anchor to measured dev210 plastic
checkpoints when available; this is a technical pilot, not that admission.
"""
import argparse,json
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import LearningApplication
from vibeweights.serial_persistent_ingress import plan_ingress
from vibeweights.serial_perception_migration import encode
from vibeweights.majority_curriculum import draw_rows,audit_rows
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_opportunity import verifier
from probe_graph_serial_persistent_plasticity import read_plan

COHORT="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"
FRESH="1ceefa9a1cba9eba1f7ae7d98415b2cb3699e604a3df743f32dc02307f913b6d"
LEARNING="0a36e1d979d8be05fa4c3b7e5fc78f6bd3e031d3fbeb7bf2060075e483193e06"
CHECKPOINT="0d2893da17a00d3d8648dd45715eb0ff78a45260aef5ab8d14b5382b671a1e81"
LAYOUT=(("holdout",8,4),("holdout",11,4))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","learned","output"):
        p.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin"):p.add_argument("--"+n,required=True)
    a=p.parse_args();torch.set_num_threads(2)
    require((a.key,a.arm)==("paired-redundant-archive-a","clone-trained"),"ingress first canonical pilot")
    key,arm=a.key,a.arm;session=key.rsplit("-archive-",1)[0];checkpoint,_=CURRENT_PINS[key]
    fresh,pins=read_cohorts(a.prior)
    retention=load(a.retention,"report.json");prior_report=load(a.continuation,"report.json")
    require(retention["retention_pass"] and retention["new_native_episodes"]==896
            and retention["cohort_sha256"]==pins["cohorts_sha256"]==COHORT
            and prior_report["contract"]=="persistent-continuation-probe-arm-v1"
            and prior_report["source"]==key and prior_report["arm"]==arm and prior_report["continuation_pass"]
            and len(prior_report["gates"])==19 and all(prior_report["gates"].values())
            and prior_report["continuation_sha256"]==a.continuation_pin==_hash(prior_report["continuation"])
            and prior_report["final_checkpoint"]==a.checkpoint_pin
            and prior_report["boundary"]["new_episodes"]==114 and prior_report["prior_episodes"]==112
            and prior_report["continuation"]["prior_checkpoint_sha256"]==retention["results"][key][arm]["checkpoints"]["after"],
            "ingress exact actual dev208 proof")
    aggregate=load(a.continuation_summary,"report.json")
    require(aggregate["contract"]=="persistent-continuation-probe-v1" and aggregate["status"]=="COMPLETED"
            and aggregate["continuation_pass"] and aggregate["arms"]==8 and aggregate["gates_passed"]==152
            and aggregate["committed_native_episodes"]==16 and aggregate["aborted_native_attempts"]==8
            and aggregate["prior_replayed"]==896 and not aggregate["learning_authorized"]
            and len(aggregate["results"])==8 and len({(r["source"],r["arm"]) for r in aggregate["results"]})==8
            and all(r["continuation_pass"] and len(r["gates"])==19 and all(r["gates"].values()) for r in aggregate["results"])
            and [r for r in aggregate["results"] if (r["source"],r["arm"])==(key,arm)]==[prior_report],
            "ingress exact completed eight-arm continuation evidence")
    revision=load(a.revision,"report.json");source=revision["results"][key][arm]
    require(source["event_sha256"]==EVENTS[key][arm]==prior_report["boundary"]["event_sha256"]
            and source["plan_sha256"]==PINS[key][arm],"learning original event pin")
    comparison=load(a.comparison,"report.json")
    require(_hash(comparison)==COMPARISON,"learning original comparison pin")
    grant=prior_report["continuation"]["grant"]
    opts=dict(expected_event_sha256=source["event_sha256"],expected_plan_sha256=source["plan_sha256"],
              expected_grant_sha256=source["grant_sha256"],weight_budget_bytes=FULL_CAP,
              grant=grant,execution_grant_sha256=_hash(grant),oracle_id=grant["oracle_id"],verifier_sha256=grant["verifier_sha256"],
              authorization_sha256=AUTH[key],source_key=key,arm=arm,audit_session="assimilation203",
              comparison=comparison,comparison_sha256=COMPARISON,migrated=load(a.migrated,"report.json"),
              records=load(a.migrated,"records.json"),practice=load(a.cohorts,"practice.json"),held=load(a.cohorts,"held.json"),
              evaluation=load(a.request_evidence,"report.json"),execution=load(a.models/key,"request-execution.json"),
              material_root=(a.source/"serial-admission").resolve(),child_root=a.models/key/arm.split("-")[0]/"trained",
              episode_budget=PER,verifier=lambda row,value:verifier(row)(value),
              expected_continuation_sha256=a.continuation_pin,expected_checkpoint_sha256=a.checkpoint_pin)

    learning=load(a.learning_summary,"report.json")
    require(learning["contract"]=="persistent-online-learning-probe-v1" and learning["status"]=="COMPLETED"
            and learning["learning_pass"] and learning["arms"]==8 and learning["gates_passed"]==184
            and learning["committed_native_episodes"]==48 and learning["learning_episodes"]==16
            and learning["aborted_native_attempts"]==8 and learning["actual_head_updates"]>0
            and not learning["fresh_scientific_holdout_pass"] and not learning["material_training_authorized"]
            and len(learning["results"])==8 and len({(r["source"],r["arm"]) for r in learning["results"]})==8
            and all(r["learning_pass"] and len(r["gates"])==23 and all(r["gates"].values())
                    and r["head_updates"]>0 and r["committed_native_episodes"]==6 and r["learning_episodes"]==2
                    and r["aborted_native_attempts"]==1 for r in learning["results"]),
            "ingress full actual dev209 prerequisite")
    actual_prior=[r for r in learning["results"] if (r["source"],r["arm"])==(key,arm)]
    require(len(actual_prior)==1 and actual_prior[0]["learning"]["prior_checkpoint_sha256"]==a.checkpoint_pin
            and actual_prior[0]["learning"]["prior_continuation_sha256"]==a.continuation_pin
            and actual_prior[0]["boundary"]["prior_boundary"]==prior_report["boundary"],
            "ingress same measured dev208 baseline as dev209")

    learned=load(a.learned,"report.json")
    require(learned==actual_prior[0] and learned["learning_sha256"]==LEARNING
            and _hash(learned["learning"])==LEARNING and learned["final_checkpoint"]==CHECKPOINT,
            "ingress exact actual learned store proof")
    # Restore the actual prior independent diagnostic verifier, not a new
    # teacher or substituted oracle.
    selected=[next(r for r in fresh[phase] if r["family"]==f)
              for phase,f in (("before","23"),("after","23"),("after","21"),("after","22"),("after","23"),("after","opaque"))]
    selected[4]=next(r for r in fresh["after"] if r["family"]=="23" and r["payload"]!=selected[1]["payload"])
    mapping={f"dev209-{i}":r for i,r in enumerate(selected)}
    verifier_pin=_hash(["dev209-independent-diagnostic-verifier",_hash(selected)])
    require(verifier_pin==learned["learning"]["verifier_sha256"],"ingress exact prior verifier")
    def score(ep,payload):
        r=mapping[ep];require(payload==r["payload"],"ingress actual prior diagnostic payload")
        return verifier(r)
    data,cohort=read_plan(a.fresh,a.prior)
    require(cohort["data_sha256"]==FRESH,"ingress exact dev210 cohort")
    excluded=set(load(a.fresh,"excluded.json"))
    excluded.update(r["structure"] for rows in data.values() for r in rows if r["structure"] is not None)
    require(len(excluded)==8394,"ingress exact historical exclusion")
    raw=draw_rows(excluded,LAYOUT,seed=211101,max_payload=126);audit_rows(raw,excluded,LAYOUT)
    payloads=[[24,*r["payload"]] for r in raw]
    payloads+=payloads[:2]+[[25,211000+i] for i in range(8)]+[[98,211100]]
    require(len(raw)==16 and len(payloads)==27,"ingress preregistered input count")
    inputs_pin=_hash(payloads)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite");live=Cooperation(a.learned/"live.sqlite")
    try:
        frozen=tuple(map(dbpin,(original,audit,baseline,live)))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        app=LearningApplication.restore(live,prior,expected_learning_sha256=LEARNING,
                expected_checkpoint_sha256=CHECKPOINT,verifier_sha256=verifier_pin,verifier=score)
        require(app._boundary==learned["boundary"] and app.resources()["resident_bytes"]==0,
                "ingress actual learned cold state")
        registry=app._plan["migration"]["registry"].copy();heads=app._current.copy()
        plan=plan_ingress(app,payloads,expected_checkpoint_sha256=CHECKPOINT,expected_inputs_sha256=inputs_pin,seed=211102)
        require(plan==plan_ingress(app,payloads,expected_checkpoint_sha256=CHECKPOINT,
                                   expected_inputs_sha256=inputs_pin,seed=211102),"ingress deterministic proposal")
        no_cap=plan_ingress(app,payloads,expected_checkpoint_sha256=CHECKPOINT,
                            expected_inputs_sha256=inputs_pin,seed=211102,max_new_symbols=0)
        by={c["context"]:c for c in plan["contexts"]}
        require(len(plan["proposals"])==1,"ingress one proposed neutral slot")
        prop=plan["proposals"][0];new=plan["proposed_registry"]
        gates={"actual_learned_checkpoint":plan["heads_sha256"]==learned["boundary"]["current_heads_sha256"],
               "exact_8394_excluded":len(excluded)==8394,"novel_16":len({r["structure"] for r in raw})==16,
               "unknown_refused":all(r["status"]=="UNKNOWN_REFUSED" for r in plan["observations"][:-1]),
               "duplicate_not_inflated":by[24]["observations"]==18 and by[24]["distinct_payloads"]==16 and by[24]["distinct_compatible_structures"]==16,
               "opaque_not_eligible":by[25]["opaque_observations"]==8 and not by[25]["candidate_for_perception_proposal"],
               "known_not_novel":plan["known_observations"]==1,
               "neutral_new_slot":prop["context"]==24 and all(w[prop["slot"]]==0. for w,_,_,_ in heads.values()),
               "old_slots_exact":all(new[k]==v for k,v in registry.items()) and len(new)==len(registry)+1,
               "capacity_refused":not no_cap["proposals"] and no_cap["proposed_registry"]==registry,
               "wrong_checkpoint_refused":refusal(lambda:plan_ingress(app,payloads,expected_checkpoint_sha256="0"*64,
                    expected_inputs_sha256=inputs_pin,seed=211102),"exact completed learning checkpoint"),
               "wrong_input_refused":refusal(lambda:plan_ingress(app,payloads,expected_checkpoint_sha256=CHECKPOINT,
                    expected_inputs_sha256="0"*64,seed=211102),"explicit input pin"),
               "actual_encoder_unchanged":refusal(lambda:encode(app._plan["migration"]["registry"],payloads[0]),"unknown symbol"),
               "exact_current_heads":app._current==heads and app._plan["migration"]["registry"]==registry,
               "zero_native":plan["native_episodes"]==plan["native_allocations"]==0 and app.resources()["resident_bytes"]==0,
               "all_stores_unchanged":tuple(map(dbpin,(original,audit,baseline,live)))==frozen,
               "no_authority":not any(plan[k] for k in ("learning_authorized","runtime_changed","admission_authorized"))}
        report={"contract":"persistent-ingress-preflight-v1","status":"COMPLETED","source":key,"arm":arm,
                "ingress_pass":all(gates.values()),"gates":gates,"plan":plan,"plan_sha256":_hash(plan),
                "fixture_sha256":_hash(raw),"excluded_sha256":_hash(sorted(excluded)),"excluded_structures":8394,
                "new_structures":16,"native_episodes":0,"native_allocations":0,"learning_authorized":False}
        a.output.mkdir(parents=True,exist_ok=False)
        _write(a.output/"report.json",report);_write(a.output/"fixtures.json",raw);_write(a.output/"inputs.json",payloads)
        print(json.dumps({k:v for k,v in report.items() if k!="plan"},indent=2))
    finally:
        for h in (live,baseline,original,audit):h.close()

if __name__=="__main__":main()
