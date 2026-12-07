"""dev214 second skill: actual parent-bound material training, then held qualification.

Stage and qualification run in separate CI jobs. Selection is fixed using
teacher results only; held negatives remain evidence. No population episode
or admission is fabricated from isolated native expert inference.
"""
import argparse,json
from pathlib import Path
import torch
import torch.nn.functional as F

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import LearningApplication,schedule_for
from vibeweights.serial_persistent_perception_revision import PerceptionRevision
from vibeweights.serial_second_skill import teacher,checker
from vibeweights.serial_second_readout import (SecondSkillCandidate,stage,SEEDS,SOURCES,MODES,MAX_CHILD_BYTES,ADDED_BYTES)
from vibeweights.graph_full_reproduction import architecture
from vibeweights.serial_variation_qualification import _FrozenKernel
from vibeweights.reachability_weights import encode_input
from vibeweights.graph_acquired_competence import pooled_features
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.factory import digest
from vibeweights.majority_curriculum import audit_rows
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require
from probe_graph_serial_opportunity import verifier
from probe_graph_serial_persistent_plasticity import read_plan,schedule_rows
from probe_graph_serial_second_skill import audit as audit_second,exclusion

COHORT="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"
FRESH="1ceefa9a1cba9eba1f7ae7d98415b2cb3699e604a3df743f32dc02307f913b6d"
LEARNING="dc4099da19a405523910a636a7514dafa28f87f6f161f5165c211d2cec411a94"
CHECKPOINT="a9b7bc317573678116a32ff18b26bedd82b05294051442214b57ccc7edd87c33"
INGRESS="3d3bf04ce00ade2e053359e0b13c7b07db0705cb6eb4bf161d5e86003dbb704d"
REVISION="44f1fd103227c0c473afc28e7bd3066df2baf137f354aed387bdf7976fbbfa1c"
TEACHER="f218f3cf687ec5f402011e3ae4a0ce7f287f2b31f39b266e104d34eb83ecba82"
HELD="1519d3c8693e111e8501d84f4a820420fde97ca7a50b8f4a22143b0ceb9e7af7"
SECOND="048df26f574b7b7996ae81d94fc0324bddabe12fb995c84c332ccfb24237c922"
EXCLUDED="f8a85109e527816486459bd4bee753f6224b5a60bd8e1b2cf21cf4962cc79368"
LAYOUT=(("holdout",8,4),("holdout",11,4))


def cohorts(root):
    data={s:load(root,s+".json") for s in ("teacher","held")}
    pins=load(root,"pins.json");excluded=load(root,"excluded.json")
    require(pins["teacher_sha256"]==TEACHER==_hash(data["teacher"]) and pins["held_sha256"]==HELD==_hash(data["held"])
            and pins["data_sha256"]==SECOND==_hash(data) and pins["excluded_sha256"]==EXCLUDED==_hash(excluded)
            and len(excluded)==8410 and len(set(excluded))==8410,"second acquisition exact preregistered cohort")
    audit_second(data,excluded)
    return data,excluded


def select(candidates):
    # Fixed order, selected before any held native prediction. Do not select
    # another material on the basis of eventual held outcomes.
    eligible=[]
    for source in SOURCES:
        for seed in SEEDS:
            prefix=f"{source}-{seed}-"
            t,i,r=(candidates[prefix+m]["manifest"]["fit"] for m in MODES)
            if (t["teacher_correct"]==48 and t["teacher_state_retained"]==48
                    and t["teacher_correct"]-i["teacher_correct"]>=8 and r["teacher_correct"]<=24
                    and t["final_sha256"]!=t["initial_sha256"]):
                eligible.append(prefix+"trained")
    return eligible[0] if eligible else None


def stage_all(a):
    torch.set_num_threads(2)
    require((a.key,a.arm)==("paired-redundant-archive-a","clone-trained"),"second acquisition canonical actual source")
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


    summary=load(a.plasticity,"report.json");learned=load(a.learned,"report.json")
    require(summary["contract"]=="persistent-fresh-plasticity-probe-v1" and summary["status"]=="COMPLETED"
            and summary["measurement_pass"] and summary["retention_pass"] and summary["arms"]==16
            and summary["new_native_episodes"]==1792 and summary["actual_head_updates"]==128
            and summary["cohort_sha256"]==FRESH and not summary["new_skill_claimed"]
            and all(x["retention_pass"] for arms in summary["results"].values() for x in arms.values())
            and summary["results"][key][arm]["arms"]["plastic"]==learned
            and learned["learning_sha256"]==LEARNING==_hash(learned["learning"])
            and learned["checkpoints"]["held"]==CHECKPOINT and learned["head_updates"]==16
            and learned["boundary"]["new_episodes"]==112 and learned["boundary"]["learning_episodes"]==56,
            "perception revision exact actual dev210 learned proof")
    data,cohort=read_plan(a.fresh,a.prior)
    planned=schedule_rows(data,"plastic")
    require(cohort["data_sha256"]==FRESH and learned["learning"]["schedule"]==schedule_for(planned),
            "perception revision exact actual schedule")
    mapping={x["episode"]:r for x,r in zip(planned,data["practice"]+data["held"])}
    verifier_pin=_hash(["dev210-independent-graph-verifier",FRESH])
    require(verifier_pin==learned["learning"]["verifier_sha256"],"perception revision actual verifier pin")
    def score(ep,payload):
        r=mapping[ep];require(payload==r["payload"],"perception revision exact historical payload")
        return verifier(r)
    old_ingress=load(a.ingress,"report.json");raw=load(a.ingress,"fixtures.json");payloads=load(a.ingress,"inputs.json")
    excluded=set(load(a.fresh,"excluded.json"))
    excluded.update(r["structure"] for rows in data.values() for r in rows if r["structure"] is not None)
    audit_rows(raw,excluded,LAYOUT)
    expected=[[24,*r["payload"]] for r in raw]
    expected+=expected[:2]+[[25,211000+i] for i in range(8)]+[[98,211100]]
    require(len(excluded)==8394 and old_ingress["ingress_pass"] and len(old_ingress["gates"])==17
            and all(old_ingress["gates"].values()) and old_ingress["plan_sha256"]==INGRESS==_hash(old_ingress["plan"])
            and old_ingress["fixture_sha256"]==_hash(raw) and payloads==expected
            and old_ingress["plan"]["inputs_sha256"]==_hash(payloads),"perception revision exact actual ingress evidence")

    second,ex=cohorts(a.second)
    require(ex==sorted(exclusion(a.prior,a.fresh,a.ingress)),"second acquisition complete exclusions")
    revision_report=load(a.perception,"report.json")
    require(revision_report["revision_pass"] and len(revision_report["gates"])==16 and all(revision_report["gates"].values())
            and revision_report["revision_sha256"]==REVISION==_hash(revision_report["revision"])
            and revision_report["revision"]["prior_checkpoint_sha256"]==CHECKPOINT
            and revision_report["revision"]["new_symbol"]==24 and revision_report["revision"]["new_slot"]==16,
            "second acquisition exact actual perception revision")
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite");source_store=Cooperation(a.learned/"live.sqlite")
    revision_store=Cooperation(a.perception/"live.sqlite");app=None
    try:
        stores=(original,audit,baseline,source_store,revision_store);before=tuple(map(dbpin,stores))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        app=LearningApplication.restore(source_store,prior,expected_learning_sha256=LEARNING,
                expected_checkpoint_sha256=CHECKPOINT,verifier_sha256=verifier_pin,verifier=score)
        view=PerceptionRevision(revision_store,app,payloads,expected_revision_sha256=REVISION)
        require(view.event==revision_report["revision"] and app._boundary==learned["boundary"],"second acquisition exact learned lineage")
        # Host chooses one parent for this pilot, on actual local positive
        # evidence, not a claim of autonomous bids from all five owners.
        local=[]
        for i,row in enumerate(data["held"]):
            if row["family"]!="23":continue
            rr=app.replay(f"dev210-held-{i}")
            r=rr["receipt"]
            require(r["verified"] and r["released"]==[row["expected"]] and "learned" in r["self_activated"]
                    and r["serial_causal"]["independent_competence"]["learned"]
                    and r["serial_causal"]["participation_credit"]["learned"]==1.,
                    "second acquisition parent actual local competence")
            local.append([r["episode"],rr["receipt_sha256"]])
        require(len(local)==16,"second acquisition actual parent evidence")
        # Independent teaching availability on observed ingress. These
        # previously observed structures are never training/held examples.
        observed=[p for p in payloads if p[0]==24]
        distinct={_hash(p):p for p in observed}
        require(len(distinct)==16 and all(teacher(p) in (0,1) and checker(p,teacher(p)) and not checker(p,1-teacher(p))
                                       for p in distinct.values()) and teacher([25,211000]) is None,
                "second acquisition verified teacher availability")
        # Allocate the real old population under its existing frozen
        # checkpoint. No population.run or new episode on revised ABI.
        require(app.prepare()["resident_bytes"]==792212,"second acquisition actual five materials")
        parent=app._child;parent.assert_live()
        parent_pin=_pin(parent.t);parent_sha=parent.sha
        support=[]
        for row in second["teacher"]:
            p=row["payload"]
            zero={o:peer.cost(p) for o,peer in app._pop.cores.items()}
            contributions={o:peer.resolve(None,None,p) for o,peer in app._pop.cores.items()}
            require(all(c["native_forwards"]==0 for c in zero.values())
                    and all(v==(0.,0,0) for v in contributions.values()),"second acquisition old isolated unsupported transport")
            support.append({"payload_sha256":_hash(p),"cost":zero,"contributions":contributions})
        authority={"contract":"second-skill-host-staging-v1","perception_revision_sha256":REVISION,
                   "source_checkpoint_sha256":CHECKPOINT,"current_heads_sha256":view.event["current_heads_sha256"],
                   "parent":"learned","parent_sha256":parent_sha,"parent_local_evidence_sha256":_hash(local),
                   "teacher_sha256":TEACHER,"held_sha256":HELD,"max_candidates":18,"max_child_bytes":MAX_CHILD_BYTES,
                   "native_population_execution_authorized":False,"admission_authorized":False}
        auth=_hash(authority);candidates={}
        for src in SOURCES:
            for seed in SEEDS:
                for mode in MODES:
                    name=f"{src}-{seed}-{mode}"
                    candidates[name]=stage(parent,a.output/"candidates"/name,second["teacher"],teacher_sha256=TEACHER,
                            perception_revision_sha256=REVISION,authority_sha256=auth,source_mode=src,seed=seed,mode=mode,
                            weight_budget_bytes=MAX_CHILD_BYTES)
        chosen=select(candidates)
        # Seal selection and exact material identity BEFORE held reference.
        sealed={"authority":authority,"authority_sha256":auth,"candidates":candidates,"selected":chosen,
                "selection_basis":"teacher-only fixed clone/mutation and seed order"}
        seal=_hash(sealed);_write(a.output/"sealed.json",sealed)
        old=[r for r in data["held"] if r["structure"] is not None]
        require(len(old)==48,"second acquisition old held coverage")
        combined=[r["payload"][1:] for r in second["held"]+old]
        with torch.no_grad():
            x=torch.stack([encode_input(p) for p in combined]);shapes,_=architecture(parent.m["architecture"])
            state=_FrozenKernel({k:parent.t[k] for k in shapes},parent.m["architecture"]).forward(x)
            majority=(F.linear(pooled_features(state,x,pooling="active-mean-v1"),parent.t["majority.w"],parent.t["majority.b"]).flatten()>0).long()
        reference={"raw_payloads":combined,"states":state.tolist(),"majority":majority.tolist(),
                   "old_rows_sha256":_hash(old),"new_held_sha256":HELD,"seal_sha256":seal}
        _write(a.output/"reference.json",reference)
        parent.assert_live();require(_pin(parent.t)==parent_pin and app.release()["resident_bytes"]==0,
                "second acquisition exact parent and release")
        view._check()
        require(tuple(map(dbpin,stores))==before,"second acquisition immutable all actual stores")
        report={"contract":"second-skill-staging-probe-v1","status":"COMPLETED","measurement_pass":True,
                "perception_revision_sha256":REVISION,"source_checkpoint_sha256":CHECKPOINT,
                "seal_sha256":seal,"reference_sha256":_hash(reference),"candidate_count":len(candidates),
                "selected":chosen,"teacher_only_selection":True,"parent_local_receipts":local,
                "teacher_available":len(distinct),"old_isolated_unsupported_cases":len(support),"old_support_sha256":_hash(support),
                "parent_tensor_sha256":parent_pin,"source_stores_unchanged":True,"population_episodes":0,
                "native_material_training":True,"admission_authorized":False}
        _write(a.output/"old-support.json",support);_write(a.output/"stage-report.json",report)
        print(json.dumps(report,indent=2))
    finally:
        if app is not None:app._release_material()
        for h in stores:h.close()


def qualify(a):
    torch.set_num_threads(2)
    data,_=cohorts(a.second)
    seal=load(a.staged,"sealed.json");ref=load(a.staged,"reference.json");stage_report=load(a.staged,"stage-report.json")
    require(stage_report["measurement_pass"] and stage_report["candidate_count"]==18
            and stage_report["seal_sha256"]==_hash(seal)==ref["seal_sha256"]
            and stage_report["reference_sha256"]==_hash(ref) and seal["selected"]==select(seal["candidates"])
            and seal["authority_sha256"]==_hash(seal["authority"])
            and seal["authority"]["perception_revision_sha256"]==REVISION
            and seal["authority"]["teacher_sha256"]==TEACHER and seal["authority"]["held_sha256"]==HELD
            and ref["raw_payloads"][:48]==[r["payload"][1:] for r in data["held"]]
            and len(ref["raw_payloads"])==len(ref["states"])==len(ref["majority"])==96,
            "second qualification exact sealed stage and held alignment")
    results={}
    for name in sorted(seal["candidates"]):
        c=seal["candidates"][name];m=c["manifest"]
        require(name==f"{m['source_mode']}-{m['seed']}-{m['mode']}" and c["sha256"]==_hash(m)
                and m["authority_sha256"]==seal["authority_sha256"] and m["teacher_sha256"]==TEACHER
                and m["parent_sha256"]==seal["authority"]["parent_sha256"],"second qualification exact candidate identity")
        child=SecondSkillCandidate(a.staged/"candidates"/name,expected_sha256=c["sha256"],weight_budget_bytes=MAX_CHILD_BYTES)
        require(child.m==m and child.predict([25,1]) is None,"second qualification independent owned material")
        actual=child.evaluate_raw(ref["raw_payloads"])
        scores=actual["predictions"][:48]
        correct=[checker(r["payload"],y) for r,y in zip(data["held"],scores)]
        require(all(ok==(y==r["expected"]) for r,y,ok in zip(data["held"],scores,correct)),
                "second qualification independent external checker")
        state_retained=sum(x==y for x,y in zip(actual["states"],ref["states"]))
        old_majority=sum(x==y for x,y in zip(actual["majority"][48:],ref["majority"][48:]))
        results[name]={"sha256":c["sha256"],"teacher_correct":m["fit"]["teacher_correct"],
                       "held_correct":sum(correct),"by_stratum":{str(n)+":"+str(loop):sum(ok for r,ok in zip(data["held"],correct)
                                if r["size"]==n and r["cyclic"]==loop) for n,loop in ((11,False),(12,False),(9,True))},
                       "native_graph_cases":96,"state_retained":state_retained,"old_majority_retained":old_majority,
                       "predictions":scores,"actual_sha256":_hash(actual),"weight_bytes":m["weight_bytes"]}
        child.t.clear()
    chosen=seal["selected"];gates={}
    if chosen is not None:
        prefix=chosen.removesuffix("trained");t,i,r=(results[prefix+m] for m in MODES)
        gates={"teacher_exact":t["teacher_correct"]==48,"held_exact":t["held_correct"]==48,
               "initial_gain":t["held_correct"]-i["held_correct"]>=8,"wrong_teacher_control":r["held_correct"]<=24,
               "all_strata_exact":all(v==16 for v in t["by_stratum"].values()),
               "inherited_state_retained":t["state_retained"]==96,"old_majority_retained":t["old_majority_retained"]==48}
    else:gates={"teacher_only_eligible_candidate":False}
    report={"contract":"second-skill-native-qualification-v1","status":"COMPLETED","measurement_pass":True,
            "qualification_pass":all(gates.values()),"gates":gates,"selected":chosen,"seal_sha256":_hash(seal),
            "perception_revision_sha256":REVISION,"held_sha256":HELD,"results":results,
            "actual_isolated_graph_cases":18*96,"population_episodes":0,"admission_authorized":False,
            "scope":"single canonical source, independent native child material, no population admission"}
    a.output.mkdir(parents=True,exist_ok=False);_write(a.output/"report.json",report)
    print(json.dumps(report,indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    s=sub.add_parser("stage")
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","learned","plasticity","ingress",
              "perception","second","output"):s.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","continuation-pin","checkpoint-pin"):s.add_argument("--"+n,required=True)
    q=sub.add_parser("qualify")
    for n in ("staged","second","output"):q.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();{"stage":stage_all,"qualify":qualify}[a.command](a)

if __name__=="__main__":main()
