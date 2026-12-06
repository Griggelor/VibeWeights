"""dev210 actual matched fresh local plasticity vs frozen control.

Requires full actual dev209 technical evidence, exact dev208 source artifact
and independently prepared dev210 cohort before any native allocation.
Science negatives are retained; technical completion is not science PASS.
"""
import argparse,json
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.serial_persistent_continuation import ContinuationApplication
from vibeweights.serial_persistent_learning import LearningApplication,plan_learning,commit_learning,schedule_for,STEPS,JOURNAL
from probe_graph_serial_persistent_revision import PINS,COMPARISON,load
from probe_graph_serial_persistent_runtime import EVENTS
from probe_graph_serial_persistent_retention import read_cohorts,record,scientific,summarize
from probe_graph_serial_perception_runtime import CURRENT_PINS,AUTH,PER,FULL_CAP
from probe_graph_serial_selection_readback import dbpin,require,refusal
from probe_graph_serial_opportunity import verifier
from probe_graph_serial_assimilation import preflight_full_group,check_actual_native
from probe_graph_serial_persistent_plasticity import read_plan,schedule_rows,compare_pair,ARMS,SPLITS

COHORT="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"


def measure(a):
    torch.set_num_threads(2)
    require(a.mode in ARMS,"plasticity exact arm")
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
            "plasticity exact actual dev208 proof")
    aggregate=load(a.continuation_summary,"report.json")
    require(aggregate["contract"]=="persistent-continuation-probe-v1" and aggregate["status"]=="COMPLETED"
            and aggregate["continuation_pass"] and aggregate["arms"]==8 and aggregate["gates_passed"]==152
            and aggregate["committed_native_episodes"]==16 and aggregate["aborted_native_attempts"]==8
            and aggregate["prior_replayed"]==896 and not aggregate["learning_authorized"]
            and len(aggregate["results"])==8 and len({(r["source"],r["arm"]) for r in aggregate["results"]})==8
            and all(r["continuation_pass"] and len(r["gates"])==19 and all(r["gates"].values()) for r in aggregate["results"])
            and [r for r in aggregate["results"] if (r["source"],r["arm"])==(key,arm)]==[prior_report],
            "plasticity exact completed eight-arm continuation evidence")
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
            "plasticity full actual dev209 prerequisite")
    actual_prior=[r for r in learning["results"] if (r["source"],r["arm"])==(key,arm)]
    require(len(actual_prior)==1 and actual_prior[0]["learning"]["prior_checkpoint_sha256"]==a.checkpoint_pin
            and actual_prior[0]["learning"]["prior_continuation_sha256"]==a.continuation_pin
            and actual_prior[0]["boundary"]["prior_boundary"]==prior_report["boundary"],
            "plasticity same measured dev208 baseline as dev209")
    data,cohort=read_plan(a.fresh,a.prior)
    require(cohort["data_sha256"]==a.expected_cohort_sha256,"plasticity exact preregistered cohort pin")
    planned=schedule_rows(data,a.mode);schedule=schedule_for(planned)
    mapping={x["episode"]:r for x,r in zip(planned,data["practice"]+data["held"])}
    def score(ep,payload):
        row=mapping[ep];require(payload==row["payload"],"plasticity independent payload binding")
        return verifier(row)
    verifier_pin=_hash(["dev210-independent-graph-verifier",cohort["data_sha256"]])
    a.output.mkdir(parents=True,exist_ok=False)
    original=Cooperation(a.opportunities/f"{key}.sqlite");audit=Cooperation(a.migrated/f"{key}-{arm}.sqlite")
    baseline=Cooperation(a.continuation/"live.sqlite")
    livepath=a.output/"live.sqlite";live=Cooperation(livepath);app=None
    try:
        frozen=tuple(map(dbpin,(original,audit,baseline)))
        prior=ContinuationApplication.restore(baseline,original,audit,session,checkpoint,**opts)
        require(prior.resources()["resident_bytes"]==0 and prior._boundary==prior_report["boundary"],
                "plasticity exact cold continuation")
        baseline.db.backup(live.db)
        event=plan_learning(prior,expected_checkpoint_sha256=a.checkpoint_pin,
                authority_sha256=_hash(["dev210-paired-research-host",key,arm,a.mode,a.checkpoint_pin,_hash(schedule)]),
                verifier_sha256=verifier_pin,oracle_id="persistent210",schedule=schedule)
        plastic=a.mode=="plastic"
        require(event["authorize_learning"] is plastic and event["max_learning_episodes"]==(56 if plastic else 0)
                and event["mutable_owners"]==(["learned"] if plastic else []) and event["max_head_updates"]==(280 if plastic else 0)
                and event["max_new_episodes"]==112 and not event["authorize_material_changes"],
                "plasticity explicit matched arm authority")
        pin=_hash(event);committed=commit_learning(live,prior,event,expected_learning_sha256=pin)
        ropts=dict(expected_learning_sha256=pin,verifier_sha256=verifier_pin,verifier=score)
        def restore(cp):return LearningApplication.restore(live,prior,expected_checkpoint_sha256=cp,**ropts)
        app=restore(committed["checkpoint_sha256"])
        require(app.resources()["resident_bytes"]==0 and app.prepare()["resident_bytes"]==792212,
                "plasticity exact initial cold native material")
        base=app._bases.copy();initial=app._current.copy()
        require(initial==base and app._boundary["new_episodes"]==0,"plasticity exact common initial heads")
        max_plan=preflight_full_group(app._pop,data["practice"]+data["held"])
        actual={};checkpoints={};practice_heads=None;practice_updates=0;restarts=0
        for phase in SPLITS:
            print("plasticity",key,arm,a.mode,phase,flush=True)
            actual[phase]=[]
            for i,row in enumerate(data[phase]):
                spec=planned[SPLITS.index(phase)*56+i]
                result=app.run(spec["episode"],row["payload"],learn=spec["learn"]);rr=result["receipt"]
                require(_hash(rr)==result["receipt_sha256"] and rr["payload"]==row["payload"]
                        and not rr["shot_ids"] and all(u["owner"]=="learned" for u in rr["updates"]),
                        "plasticity actual native receipt")
                check_actual_native(rr["serial_causal"]["actual"])
                if not spec["learn"]:
                    require(not rr["updates"],"plasticity frozen receipt")
                    rec=record(row,result)
                else:
                    rec={"episode":rr["episode"],"receipt_sha256":result["receipt_sha256"],"family":row["family"],
                         "structure":row["structure"],"expected":row["expected"],"released":rr["released"],
                         "verified":rr["verified"],"members":rr["members"],"self_activated":rr["self_activated"],
                         "learned_independent":rr["serial_causal"]["independent_competence"].get("learned",False),
                         "learned_causal":rr["serial_causal"]["participation_credit"].get("learned",0.),
                         "actual":rr["serial_causal"]["actual"]}
                rec["updates"]=rr["updates"];actual[phase].append(rec)
            if phase=="practice":
                practice_heads=app._current.copy();practice_updates=app._boundary["head_updates"]
            else:
                require(app._current==practice_heads and app._boundary["head_updates"]==practice_updates,
                        "plasticity frozen held exact heads")
            require(app._bases==base and all(app._current[k]==initial[k] for k in initial if k[0]!="learned"),
                    "plasticity exact old heads and source bases")
            cp=app.checkpoint();checkpoints[phase]=cp
            saved=app._current.copy()
            require(app.release()["resident_bytes"]==0,"plasticity phase release")
            live.close();live=Cooperation(livepath);app=restore(cp)
            require(app.resources()["resident_bytes"]==0 and app._current==saved,"plasticity actual cold restart exact heads")
            restarts+=1
            if phase=="practice":
                require(app.prepare()["resident_bytes"]==792212,"plasticity restored native material")
        require(app._boundary["new_episodes"]==112 and app._boundary["learning_episodes"]==(56 if plastic else 0)
                and live.db.execute("SELECT COUNT(*) FROM "+JOURNAL).fetchone()[0]==113,
                "plasticity complete actual journal")
        updates=live.db.execute("SELECT record,sha FROM "+STEPS+" ORDER BY rowid").fetchall()
        step_rows=[json.loads(raw) for raw,sha in updates]
        require(len(step_rows)==practice_updates==app._boundary["head_updates"]
                and all(_hash(row)==sha and row["owner"]=="learned" for row,(_,sha) in zip(step_rows,updates)),
                "plasticity exact actual update records")
        change=any(app._current[k][0]!=initial[k][0] and app._current[k][1]>initial[k][1]
                   for k in initial if k[0]=="learned")
        require(plastic or (not step_rows and app._current==initial),"plasticity zero update control")
        # A lack of observed plastic change is a scientific negative, not an
        # excuse to alter the already fixed cohort or activation threshold.
        science=scientific(summarize(actual["held"]))
        science["actual_plastic_change" if plastic else "exact_frozen_control"]=(change and bool(step_rows)) if plastic else (not step_rows and app._current==initial)
        replay=all(app.replay(r["episode"])["receipt_sha256"]==r["receipt_sha256"]
                   for r in (actual["practice"][0],actual["practice"][-1],actual["held"][0],actual["held"][-1]))
        old_receipts=baseline.db.execute("SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid",(session,)).fetchall()
        require(len(old_receipts)==1004,"plasticity exact prior history length")
        old_replay=all(app.replay(ep)["receipt_sha256"]==sha for ep,sha in (old_receipts[0],old_receipts[-1]))
        technical={"actual_112":True,"exact_schedule":True,"old_heads_frozen":True,"held_frozen":True,
                   "cold_restarts":restarts==2,"current_receipts_replayed":replay,"prior_replay":old_replay,
                   "prior_1004_immutable":tuple(map(dbpin,(original,audit,baseline)))==frozen,
                   "bounded_resources":True,"exact_head_lineage":True,"final_cold":app.resources()["resident_bytes"]==0}
        require(all(technical.values()),"plasticity complete technical evidence")
        report={"contract":"persistent-fresh-plasticity-arm-v1","status":"COMPLETED","source":key,"arm":arm,"mode":a.mode,
                "cohort_sha256":cohort["data_sha256"],"prior_checkpoint":a.checkpoint_pin,"prior_continuation":a.continuation_pin,
                "baseline_guard":event["baseline_guard"],"base_heads_sha256":event["base_heads_sha256"],
                "learning":event,"learning_sha256":pin,"checkpoints":checkpoints,"boundary":app._boundary,
                "records_sha256":_hash(actual),"steps_sha256":_hash(step_rows),"head_updates":len(step_rows),
                "max_full_group_plan":max_plan,"technical":technical,"scientific":science,
                "measurement_pass":True,"retention_pass":all(science.values()),"material_training_authorized":False}
        _write(a.output/"records.json",actual);_write(a.output/"steps.json",step_rows);_write(a.output/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k!="learning"},indent=2))
    finally:
        if app is not None:app._release_material()
        for h in (live,original,audit,baseline):h.close()


def compare(a):
    data,pins=read_plan(a.fresh,a.prior)
    require(pins["data_sha256"]==a.expected_cohort_sha256,"plasticity exact compare cohort")
    aggregate={};all_pass=True;total=updates=0
    for key in sorted(CURRENT_PINS):
        aggregate[key]={}
        for arm in ("clone-trained","mutation-trained"):
            reports={};records={}
            for mode in ARMS:
                folder=a.measurements/f"plasticity-{key}-{arm}-{mode}"
                r=load(folder,"report.json");rs=load(folder,"records.json");steps=load(folder,"steps.json")
                require(r["contract"]=="persistent-fresh-plasticity-arm-v1" and r["status"]=="COMPLETED"
                        and (r["source"],r["arm"],r["mode"])==(key,arm,mode)
                        and r["cohort_sha256"]==pins["data_sha256"] and r["records_sha256"]==_hash(rs)
                        and r["steps_sha256"]==_hash(steps) and r["head_updates"]==len(steps)
                        and _hash(r["learning"])==r["learning_sha256"] and r["measurement_pass"]
                        and all(r["technical"].values()) and not r["material_training_authorized"],
                        "plasticity exact measured result identity")
                planned=schedule_rows(data,mode)
                require(r["learning"]["schedule"]==schedule_for(planned),"plasticity exact matched grant schedule")
                for phase in SPLITS:
                    require(len(rs[phase])==56 and all((v["episode"],v["family"],v["structure"],v["expected"])==
                            (planned[SPLITS.index(phase)*56+i]["episode"],x["family"],x["structure"],x["expected"])
                            for i,(v,x) in enumerate(zip(rs[phase],data[phase]))),"plasticity measured exact row alignment")
                require(all(r["scientific"][k]==v for k,v in scientific(summarize(rs["held"])).items())
                        and r["retention_pass"]==all(r["scientific"].values()),"plasticity actual science report integrity")
                require(sum(len(x["updates"]) for x in rs["practice"])==len(steps),"plasticity actual update count")
                reports[mode]=r;records[mode]=rs;total+=112;updates+=len(steps)
            p,f=(reports[m] for m in ARMS)
            require(all(p[k]==f[k] for k in ("baseline_guard","base_heads_sha256","prior_checkpoint","prior_continuation"))
                    and p["learning"]["authorize_learning"] and not f["learning"]["authorize_learning"]
                    and not f["learning"]["mutable_owners"] and f["head_updates"]==0,
                    "plasticity exact same initial state and separate frozen authority")
            matched,science=compare_pair(records["plastic"],records["frozen"])
            passed=p["retention_pass"] and f["retention_pass"] and science["no_frozen_only_correct"]
            all_pass=all_pass and passed
            aggregate[key][arm]={"arms":reports,"matched":matched,"scientific":science,"retention_pass":passed}
    require(total==1792,"plasticity exact actual paired episode count")
    result={"contract":"persistent-fresh-plasticity-probe-v1","status":"COMPLETED","sources":4,"lineages":2,"arms":16,
            "excluded_structures":8298,"new_structures":96,"new_native_episodes":total,"actual_head_updates":updates,
            "cohort_sha256":pins["data_sha256"],"measurement_pass":True,"retention_pass":all_pass,
            "superiority_claimed":False,"new_skill_claimed":False,"results":aggregate}
    a.output.mkdir(parents=True,exist_ok=False);_write(a.output/"report.json",result)
    print(json.dumps({k:v for k,v in result.items() if k!="results"},indent=2))


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    m=sub.add_parser("measure")
    for n in ("source","opportunities","request_evidence","models","cohorts","migrated","comparison","revision",
              "prior","fresh","retention","continuation","continuation_summary","learning_summary","output"):
        m.add_argument("--"+n,type=Path,required=True)
    for n in ("key","arm","mode","continuation-pin","checkpoint-pin","expected-cohort-sha256"):
        m.add_argument("--"+n,required=True)
    c=sub.add_parser("compare")
    for n in ("prior","fresh","measurements","output"):c.add_argument("--"+n,type=Path,required=True)
    c.add_argument("--expected-cohort-sha256",required=True)
    a=p.parse_args();{"measure":measure,"compare":compare}[a.command](a)

if __name__=="__main__":main()
