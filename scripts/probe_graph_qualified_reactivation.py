"""Actual reactivation after a temporary externally changed verifier objective.

The archived neural weights and local heads remain immutable. The live
owner experiences real negative feedback, never a fabricated head edit.
Restoring the original objective may favor the archived alternative.
This is a controlled experiential recovery test, not new skill acquisition,
nor a claim that reactivation beats further learning in every environment.
"""
import argparse
import json
import random
from pathlib import Path
import torch

from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.native_material_registry import restore_registered_checkpoint,save_registered_checkpoint
from vibeweights.native_selection_budget import evaluate_native_selection
from vibeweights.native_selection_transition import authorize_native_transition
from vibeweights.native_application import NativeApplication
from vibeweights.native_resources import plan_native_resources
from vibeweights.social_selection import _source
from vibeweights.fragment_multiport import pack_ports
from vibeweights.graph_native_core import graph_part
from vibeweights.graph_native_qualification import expected
from vibeweights.majority_curriculum import draw_rows
from vibeweights.continual_graph_experiment import draw_second
from vibeweights.fixture_memo import fixture_cache
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_qualified_growth import (require,refuse,head_rows,receipt,Verifier,impulse,TASKS,budgets)
from probe_graph_qualified_lifecycle import fixtures as lifecycle_fixtures,evaluate_cases,POLICY

CONTRACT="qualified-native-experiential-reactivation-v1"
LIFECYCLE_PIN="51516c993117c4d7ea322c84d06a48eb7f3ae1fa883115cb4550b4b626b4fe5f"
RECORDS_PIN="42e70860063fb3762536032254e115c602470347b6a080da614e5be173b30734"


def fixtures(*,return_seen=False):
    with fixture_cache():
        old,prior=lifecycle_fixtures(return_seen=True)
        require(_hash(old)==LIFECYCLE_PIN and len(prior)==6674,"reactivation exact dev177 corpus")
        seen=set(prior)
    # Reserve dev179's exact planned 64-structure cohort regardless of its
    # eventual scientific outcome, avoiding parallel candidate overlap.
    reserve=draw_rows(seen,(("holdout",9,12),("structure_ood",9,12),("holdout",10,8)),
        seed=179101,max_payload=126)
    seen.update(r["structure"] for r in reserve);require(len(seen)==6738,"reactivation dev179 reservation")
    rng=random.Random(180001)
    used={tuple(r["parts"][0]) for k,rs in old.items() if k!="qualification" for r in rs if r["family"]=="parity"}
    def parity(count):
        result=[]
        for lead in (0,1):
            for _ in range(count//2):
                while True:
                    p=[lead,*[rng.randrange(2) for _ in range(rng.randrange(7,12))]]
                    if tuple(p) not in used:used.add(tuple(p));break
                result.append({"family":"parity","parts":[p,[99],[99]],"expected":[float(2*(sum(p)%2)-1),0.,0.]})
        return result
    out={}
    for phase,num,seed,parity_count in (
        ("reversed",12,180101,16),("reversed_check",4,180111,8),
        ("restored_check",4,180121,8),("held",8,180131,16),("relearn",8,180141,16)):
        rows=[]
        for j,t in enumerate(TASKS):
            plan=(("holdout",8,num//2),("structure_ood",9,num-num//2))
            graphs=(draw_second if t=="second" else draw_rows)(seen,seed=seed+j,plan=plan,max_payload=48)
            seen.update(r["structure"] for r in graphs)
            for r in graphs:
                p=r["payload"];y=expected(p)[t]
                if phase.startswith("reversed"):y=-y
                rows.append({"family":t,"parts":[list(graph_part(p,task=t)),[99],[99]],
                    "expected":[y,0.,0.],"structure":r["structure"]})
        rows.extend(parity(parity_count));rng.shuffle(rows);out[phase]=rows
    require(len(seen)==6954 and len(out["reversed"])==88 and len(out["held"])==64,"reactivation fresh allocation")
    return (out,frozenset(seen)) if return_seen else out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True);parser.add_argument("--lifecycle",type=Path,required=True)
    args=parser.parse_args();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    source=args.lifecycle.resolve();torch.set_num_threads(2)
    prior=json.loads((source/"report.json").read_text())
    require(prior["lifecycle_pass"] and prior["dataset_sha256"]==LIFECYCLE_PIN and prior["records_sha256"]==RECORDS_PIN,
        "reactivation exact measured archive lifecycle")
    print("reactivation fixtures started",flush=True);data=fixtures();_write(root/"fixtures.json",data)
    print("reactivation fixtures completed",_hash(data),flush=True)
    db=Cooperation(source/"population.sqlite");session="lifecycle";v=Verifier();gates={};results={};records=[]
    try:
        # Exact prior actual checkpoint was taken before the last fresh
        # validation episode. Recreate a fresh checkpoint from the current
        # population using the same pinned material registry descriptors.
        # The lifecycle probe supplies an exact post-validation checkpoint
        # as a separate sidecar (not part of its original evidence report).
        pin=(source/"reactivation-registry.txt").read_text().strip()
        app=restore_registered_checkpoint(db,session,pin,material_root=source,oracle=v,oracle_id="lifecycle",verifier_sha256="7"*64)
        app.prepare();pop=app.population
        archived=_source(pop,session)["residency"]["archived"]
        require(len(archived)==1,"reactivation one archived candidate")
        h=pop.cores[archived[0]]
        g=next(c for k,c in pop.cores.items() if k!="w" and k!=h.id)
        firstcap=prior["results"]["owned_bytes"]["archived"];cap=prior["results"]["owned_bytes"]["before"]
        require(h.resident_weight_bytes()==0 and g.resident_weight_bytes()==g.required_weight_bytes,
            "reactivation source residency")
        rows=[r for rs in data.values() for r in rs];wb,bb=budgets(pop,rows)
        def handle(limit):
            return NativeApplication(pop,session,oracle=v,oracle_id="lifecycle",weight_budgets={"cpu":limit},work_budget=wb,buffer_budget=bb)
        before_heads=head_rows(db,session)
        def candidate_heads():return [row for row in head_rows(db,session) if row[1]==h.id]
        old_candidate=candidate_heads()
        def run(phase,i,row,*,learn=False):
            p=pack_ports(row["parts"]);v.set(row);ep=f"react-{phase}-{i}"
            rr=pop.run(session,ep,impulse(p),p,v,oracle_id="lifecycle",learn=learn,recall=False,
                seed=int(_hash(["reactivation-v1",phase,i])[:16],16)%2**63,
                proposal_policy=POLICY,native_work_budget=wb,native_buffer_budget=bb)
            require(h.id not in rr["scores"] and not rr["shot_ids"],"reactivation archived owner isolated")
            records.append({"phase":phase,"episode":ep,"receipt_sha256":receipt(db,session,ep)[1]})
            return rr
        print("reactivation actual reversed objective exposure",flush=True)
        for i,row in enumerate(data["reversed"]):run("reversed",i,row,learn=True)
        gates["actual_experience_changes"]=head_rows(db,session)!=before_heads
        gates["archived_experience_unchanged"]=candidate_heads()==old_candidate
        require(h.resident_weight_bytes()==0,"reactivation remains cold")
        def select(phase):
            print("reactivation selection",phase,flush=True)
            return evaluate_native_selection(pop,session,h.id,evaluate_cases(data[phase]),dependencies_clear=True,
                weight_budget_bytes=cap,work_budget=wb,buffer_budget=bb,proposal_policy=POLICY,recall=False)["report"]
        rev=_source(pop,session)["residency"]["revision"]
        frozen=head_rows(db,session);boundary=_source(pop,session)
        wrong=select("reversed_check")
        results["reversed"]={k:wrong[k] for k in ("id","proposed","reason","families")}
        gates["no_benefit_under_reversed_objective"]=wrong["proposed"]=="ARCHIVED"
        require(h.resident_weight_bytes()==0 and _source(pop,session)==boundary,"reactivation wrong-objective diagnostic cold")
        restored=select("restored_check")
        results["restored"]={k:restored[k] for k in ("id","proposed","reason","families")}
        families=restored["families"]
        gates["actual_verified_gain"]=restored["reason"]=="REACTIVATE_VERIFIED_BENEFIT" and all(
            families[t]["included_verified"]==families[t]["cases"] and families[t]["regressions"]==families[t]["cases"]
            and not families[t]["improvements"] for t in TASKS)
        gates["parity_preserved"]=families["parity"]["included_verified"]==families["parity"]["excluded_verified"]==8
        gates["diagnostic_frozen"]=head_rows(db,session)==frozen and _source(pop,session)==boundary and h.resident_weight_bytes()==0
        # Matched post-reversal alternative: actual additional natural
        # learning in an independent snapshot, without reactivation. The
        # already fixed held set is never used for learning or selection.
        # This is descriptive comparison, not a superiority gate.
        print("reactivation separate relearning control",flush=True)
        control=Cooperation(root/"relearning.sqlite")
        try:
            db.db.backup(control.db)
            cp=SocialPopulation(control,pop.cores.values(),width=pop.width,credit_policy=pop.credit_policy,
                self_credit_policy=pop.self_credit_policy,reference_abi=pop.reference_abi,
                experimental_policy=pop.experimental_policy,impulse_source_sha256=pop.impulse_source_sha256)
            require(cp.spec==pop.spec and _source(cp,session)==boundary,"reactivation matched control")
            crecords=[];cost=0;learn_correct=0;counts={}
            for phase in ("relearn","held"):
                for i,row in enumerate(data[phase]):
                    v.set(row);p=pack_ports(row["parts"]);ep=f"control-{phase}-{i}"
                    rr=cp.run(session,ep,impulse(p),p,v,oracle_id="lifecycle",learn=phase=="relearn",
                        recall=False,empty_shots=1 if phase=="relearn" else 0,
                        seed=int(_hash(["reactivation-control-v1",phase,i])[:16],16)%2**63,
                        proposal_policy=POLICY,native_work_budget=wb,native_buffer_budget=bb)
                    require(h.id not in rr["scores"] and not rr["historical"],"reactivation control archived cold")
                    correct=rr["verified"] and rr["released"]==row["expected"]
                    crecords.append({"phase":phase,"episode":ep,"receipt_sha256":receipt(control,session,ep)[1]})
                    if phase=="relearn":cost+=rr["core_calls"];learn_correct+=correct
                    else:
                        require(not rr["updates"] and not rr["shot_ids"],"reactivation control held frozen")
                        s=counts.setdefault(row["family"],{"cases":0,"correct":0})
                        s["cases"]+=1;s["correct"]+=correct
            _write(root/"control-records.json",crecords)
            results["relearning_control"]={"learning_cases":len(data["relearn"]),"learning_correct":learn_correct,
                "learning_core_calls":cost,"held":counts,"records_sha256":_hash(crecords)}
            require(_source(pop,session)==boundary and head_rows(db,session)==frozen and h.resident_weight_bytes()==0,
                "reactivation control did not change production")
        finally:control.close()
        if gates["actual_verified_gain"] and gates["parity_preserved"] and gates["no_benefit_under_reversed_objective"]:
            refuse(lambda:authorize_native_transition(pop,session,restored["id"],expected_revision=rev,weight_budget_bytes=cap-1),
                "projected weight budget exceeded")
            require(_source(pop,session)==boundary and h.resident_weight_bytes()==0,"reactivation production refusal atomic")
            result=authorize_native_transition(pop,session,restored["id"],expected_revision=rev,weight_budget_bytes=cap)
            require(result["projected_required_bytes"]==cap and result["state"]["archived"]==[] and h.resident_weight_bytes()==0,
                "reactivation exact logical authorization")
            gates["production_cap_refused"]=True
            full=handle(cap);full.prepare()
            gates["actual_residency_restored"]=h.resident_weight_bytes()==h.required_weight_bytes and plan_native_resources(pop,session)["devices"]["cpu"]["resident_bytes"]==cap
            results["transition"]=result;counts={}
            for i,row in enumerate(data["held"]):
                v.set(row);ep=f"react-held-{i}";p=pack_ports(row["parts"])
                res=full.run(ep,impulse(p),row["parts"],recall=False);rr,sha=receipt(db,session,ep)
                wanted=["w"] if row["family"]=="parity" else [h.id]
                s=counts.setdefault(row["family"],{"cases":0,"joint":0})
                s["cases"]+=1;s["joint"]+=res["verified"] and res["output"]==row["expected"] and rr["members"]==wanted
                require(not rr["updates"] and not rr["shot_ids"],"reactivation frozen held")
                records.append({"phase":"held","episode":ep,"receipt_sha256":sha})
            results["held"]=counts
            gates["natural_held"]=all(s["joint"]==s["cases"] for s in counts.values())
            require(head_rows(db,session)==frozen,"reactivation no head reset or rewrite")
            registry=save_registered_checkpoint(full,material_root=source,verifier_sha256="7"*64)
            for c in (g,h):c.release_weights()
            pop.cores["w"]._kernel.release_weights()
            final=restore_registered_checkpoint(db,session,registry,material_root=source,oracle=v,oracle_id="lifecycle",verifier_sha256="7"*64)
            final.prepare();last=data["held"][-1];v.set(last);before=v.calls
            old=final.run("react-held-63",impulse(pack_ports(last["parts"])),last["parts"],recall=False)
            replay_ok=old["historical"] and old["receipt_sha256"]==records[-1]["receipt_sha256"] and v.calls==before
            fresh=final.run("react-fresh",impulse(pack_ports(last["parts"])),last["parts"],recall=False)
            gates["registry_replay"]=replay_ok and v.calls>before and fresh["verified"] and fresh["output"]==last["expected"]
            results["registry"]=registry
        else:
            for k in ("production_cap_refused","actual_residency_restored","natural_held","registry_replay"):gates[k]=False
        report={"status":"COMPLETED","contract":CONTRACT,"prior":6738,"new_graphs":216,
            "dataset_sha256":_hash(data),"records_sha256":_hash(records),"results":results,"gates":gates,
            "reactivation_pass":all(gates.values()),
            "scope":"controlled temporary verifier reversal and restoration, actual experience-based reactivation, not superiority over retraining or new skill acquisition"}
        _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()


if __name__=="__main__":main()
