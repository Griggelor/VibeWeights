"""Qualified additive lifecycle: redundant archive, rare protection, cold diagnostic.

Actual independently trained and qualified graph materials. No forced
learning groups or task-to-owner mapping. Selection is a separate trusted
host action; all known graph competencies are included in every suite.
"""
import argparse
import json
import random
import shutil
from pathlib import Path
import torch

from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.graph_native_qualification import qualify,extend_qualified_population,expected
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_application import NativeApplication
from vibeweights.native_selection_budget import evaluate_native_selection
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.native_resources import plan_native_resources
from vibeweights.social_selection import _source,apply_selection
from vibeweights.social_revisions import history
from vibeweights.majority_curriculum import draw_rows
from vibeweights.continual_graph_experiment import draw_second
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_qualified_growth import (fixtures as growth_fixtures,reserve,impulse,require,refuse,receipt,
    head_rows,Verifier,CONTINUAL_DATA,CONTINUAL_PRED,TASKS,WIDTH,TRANSPORT,budgets,DISCOVERY_PIN)
from probe_graph_social_serial_discovery import fixtures as discovery_fixtures,prior_exclusions

CONTRACT="qualified-native-archive-lifecycle-v1"
GROWTH_PIN="53861fbffe7c7e6519584936275132471c36ec10daa213c72955ca9ebdfbc3dc"
POLICY="exact-alternatives-v1"


def fixtures(*,return_seen=False):
    with fixture_cache():
        growth,excluded=growth_fixtures(return_seen=True)
        require(_hash(growth)==GROWTH_PIN,"lifecycle exact dev174 corpus")
        seen=set(excluded)
    require(len(seen)==6458,"lifecycle historical boundary")
    plan=(("holdout",8,4),("holdout",10,4),("structure_ood",9,4))
    a=draw_rows(seen,plan,seed=177101,max_payload=48);seen.update(r["structure"] for r in a)
    b=draw_second(seen,seed=177101,plan=plan,max_payload=48);seen.update(r["structure"] for r in b)
    rng=random.Random(177001);used={tuple(r["parts"][0]) for phase in ("initial","old_held","practice","held")
        for r in growth[phase] if r["family"]=="parity"}
    def parity(count):
        result=[]
        for lead in (0,1):
            for _ in range(count//2):
                while True:
                    p=[lead,*[rng.randrange(2) for _ in range(rng.randrange(7,12))]]
                    if tuple(p) not in used:used.add(tuple(p));break
                result.append({"family":"parity","parts":[p,[99],[99]],"expected":[float(2*(sum(p)%2)-1),0.,0.]})
        rng.shuffle(result);return result
    out={"qualification":[r["payload"] for r in a+b],"initial":parity(32)}
    for phase,num,seed,parity_count in (
        ("first",4,177102,0),("redundancy",8,177112,0),("common",0,177122,320),
        ("archive",4,177132,8),("protect",4,177142,8),("diagnostic",4,177152,8),("held",4,177162,8)):
        rows=[]
        for j,t in enumerate(TASKS):
            if not num:continue
            plan=(("holdout",8,num//2),("structure_ood",9,num-num//2))
            graphs=(draw_second if t=="second" else draw_rows)(seen,seed=seed+j,plan=plan,max_payload=48)
            seen.update(r["structure"] for r in graphs)
            for r in graphs:
                p=r["payload"];rows.append({"family":t,"parts":[list(graph_part(p,task=t)),[99],[99]],
                    "expected":[expected(p)[t],0.,0.],"structure":r["structure"]})
        rows.extend(parity(parity_count));rng.shuffle(rows);out[phase]=rows
    require(len(seen)==6674 and len(out["qualification"])==48,"lifecycle exact graph allocation")
    return (out,frozenset(seen)) if return_seen else out


def evaluate_cases(rows):
    # Independent verifier closures, not a mutable target across cases.
    cases=[]
    for i,r in enumerate(rows):
        v=Verifier();v.set(r);p=pack_ports(r["parts"])
        cases.append({"family":r["family"],"impulse":impulse(p),"payload":p,"oracle":v,"oracle_id":"lifecycle","seed":i})
    return cases


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True);parser.add_argument("--continual",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);parser.add_argument("--reactivation-registry",action="store_true");args=parser.parse_args()
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=False);source=args.continual.resolve();torch.set_num_threads(2)
    require(not (source/"parents").exists() and not (source/"teacher").exists(),"lifecycle parent/teacher absence")
    prior=json.loads((source/"report.json").read_text());stage=json.loads((source/"stage.json").read_text())
    require(prior["two_cycle_pass"] and prior["dataset_sha256"]==CONTINUAL_DATA and prior["prediction_sha256"]==CONTINUAL_PRED,
        "lifecycle dev165 exact reproduction")
    names=("165101-trained-159001","165102-trained-159002")
    for name in names:shutil.copytree(source/name,root/name)
    wsp=root/"wsp"
    for name in ("LICENSE","weights/networks/parity.json","weights/networks/parity.npz"):
        dest=wsp/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(args.wsp_source/name,dest)
    print("lifecycle fixture reconstruction started",flush=True)
    data=fixtures();_write(root/"fixtures.json",data)
    print("lifecycle fixture reconstruction completed",_hash(data),flush=True)
    db=Cooperation(root/"population.sqlite");v=Verifier();session="lifecycle";records=[];results={};gates={}
    try:
        w=LoopedPortCore("w",LoopedParityCore(wsp,device="cpu"),count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
        g,h=[GraphNativeCore(root/name,expected_sha256=stage["pins"][name],count=3) for name in names]
        require(g.material_sha256!=h.material_sha256 and g.id!=h.id,"lifecycle independent material")
        def population(cores):
            return SocialPopulation(db,cores,width=WIDTH,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1",
                reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1",
                impulse_source_sha256=_hash(["growth-leading-symbol-v1",WIDTH]))
        pop=population([w]);future=population([w,g,h])
        rows=[r for k,rs in data.items() if k!="qualification" for r in rs];wb,bb=budgets(future,rows)
        oldcap=w._kernel.required_weight_bytes;firstcap=oldcap+g.required_weight_bytes;cap=firstcap+h.required_weight_bytes
        first=data["initial"][0];v.set(first);p=pack_ports(first["parts"])
        require(pop.run(session,"genesis",impulse(p),p,v,oracle_id="lifecycle",learn=False,recall=False,all_active=True)["verified"],
            "lifecycle genesis")
        def learn(phase,*,shots=0,policy="additive-v1"):
            print("lifecycle learning",phase,flush=True)
            for i,row in enumerate(data[phase]):
                ep=f"{phase}-{i}";p=pack_ports(row["parts"]);v.set(row)
                rr=pop.run(session,ep,impulse(p),p,v,oracle_id="lifecycle",learn=True,recall=False,
                    shots=shots,empty_shots=0 if shots else 1,seed=int(_hash(["lifecycle-v1",ep])[:16],16)%2**63,
                    proposal_policy=policy,native_work_budget=wb,native_buffer_budget=bb)
                records.append({"phase":phase,"episode":ep,"receipt_sha256":receipt(db,session,ep)[1]})
        learn("initial")
        proofs={}
        for owner,limit,phase in ((g,firstcap,"first"),(h,cap,"redundancy")):
            before=head_rows(db,session);pin=_hash(pop.spec)
            owner.assert_live();proof=qualify(db,session,owner,data["qualification"]);owner.release_weights()
            require(proof["record"]["qualified"],"lifecycle independent qualification")
            proofs[owner.id]=proof["sha256"]
            pop=extend_qualified_population(pop,session,owner,expected_sha256=pin,weight_budget_bytes=limit)
            require(head_rows(db,session)==before and pop._head(session,owner.id,"")[1:]==(0,""),"lifecycle preserved heads at growth")
            learn(phase,shots=1 if phase=="redundancy" else 0,policy=POLICY if phase=="redundancy" else "additive-v1")
        learn("common")
        require(len(history(db.db,session))==3,"lifecycle exact additive ancestry")
        def app(limit):
            return NativeApplication(pop,session,oracle=v,oracle_id="lifecycle",weight_budgets={"cpu":limit},work_budget=wb,buffer_budget=bb)
        def resident():return plan_native_resources(pop,session)["devices"]["cpu"]["resident_bytes"]
        def select(owner,phase,limit):
            print("lifecycle selection",phase,owner,flush=True)
            return evaluate_native_selection(pop,session,owner,evaluate_cases(data[phase]),dependencies_clear=True,
                weight_budget_bytes=limit,work_budget=wb,buffer_budget=bb,proposal_policy=POLICY,recall=False)
        app(cap).prepare();require(resident()==cap,"lifecycle initial residency")
        frozen=head_rows(db,session);start=_source(pop,session)
        refuse(lambda:select(h.id,"archive",cap-1),"weight budget exceeded")
        require(_source(pop,session)==start and resident()==cap,"lifecycle archive cap refusal")
        red=select(h.id,"archive",cap)["report"]
        results["redundant"]={k:red[k] for k in ("id","proposed","reason","metrics","families","retention_policy")}
        gates["redundant_archive"]=red["proposed"]=="ARCHIVED"
        gates["all_families_covered"]=set(red["families"])==set(TASKS)|{"parity"} and all(
            x["included_verified"]==x["excluded_verified"]==x["cases"] for x in red["families"].values())
        gates["selection_frozen"]=head_rows(db,session)==frozen and _source(pop,session)==start
        if gates["redundant_archive"] and gates["all_families_covered"]:
            state=apply_selection(pop,session,red["id"],expected_revision=0)
            require(state["archived"]==[h.id],"lifecycle archive transition")
            reduced=app(firstcap);reduced.prepare()
            require(resident()==firstcap and h.resident_weight_bytes()==0 and (h.root/"weights.safetensors").exists(),
                "lifecycle actual release and retained material")
            results["owned_bytes"]={"before":cap,"archived":firstcap,"freed":h.required_weight_bytes}
            gates["archive_material_retained"]=True
            # The retained graph expert is now necessary and has low exposure
            # relative to the common parity workload. All acquired families
            # remain explicitly represented in independent retention evidence.
            protect=select(g.id,"protect",firstcap)["report"]
            results["necessary"]={k:protect[k] for k in ("id","proposed","reason","metrics","families","retention_policy")}
            gates["rare_protected"]=protect["proposed"]=="LOW_ACTIVE_IMPORTANT" and all(
                protect["families"][t]["regressions"]==protect["families"][t]["cases"] for t in TASKS)
            if gates["rare_protected"]:
                state=apply_selection(pop,session,protect["id"],expected_revision=1)
                require(state["archived"]==[h.id] and state["important"]==[g.id],"lifecycle rare retained")
            # Refuse the archived target under the smaller production budget,
            # then temporarily reconstruct under an explicitly larger cap.
            before=_source(pop,session)
            refuse(lambda:select(h.id,"diagnostic",firstcap),"weight budget exceeded")
            require(h.resident_weight_bytes()==0 and _source(pop,session)==before,"lifecycle cold target cap refusal")
            check=select(h.id,"diagnostic",cap);rr=check["report"]
            require(check["temporary_owner"]==h.id and check["residency_restored"] and h.resident_weight_bytes()==0
                and resident()==firstcap and _source(pop,session)==before,"lifecycle temporary target release")
            results["archived_diagnostic"]={k:rr[k] for k in ("id","proposed","reason","metrics","families")}
            gates["no_unjustified_reactivation"]=rr["proposed"]=="ARCHIVED"
            gates["temporary_release"]=True
            counts={}
            for i,row in enumerate(data["held"]):
                v.set(row);ep=f"held-{i}";p=pack_ports(row["parts"])
                res=reduced.run(ep,impulse(p),row["parts"],recall=False);rec,sha=receipt(db,session,ep)
                wanted=["w"] if row["family"]=="parity" else [g.id]
                s=counts.setdefault(row["family"],{"cases":0,"joint":0})
                s["cases"]+=1;s["joint"]+=res["verified"] and res["output"]==row["expected"] and rec["members"]==wanted
                require(h.id not in rec["scores"] and not rec["updates"] and not rec["shot_ids"],"lifecycle frozen archive held")
                records.append({"phase":"held","episode":ep,"receipt_sha256":sha})
            results["held"]=counts
            gates["retained_held_exact"]=all(s["joint"]==s["cases"] for s in counts.values())
            require(head_rows(db,session)==frozen,"lifecycle head preservation")
            reg=save_registered_checkpoint(reduced,material_root=root,verifier_sha256="7"*64)
            for c in (g,h):c.release_weights()
            w._kernel.release_weights()
            restored=restore_registered_checkpoint(db,session,reg,material_root=root,oracle=v,oracle_id="lifecycle",verifier_sha256="7"*64)
            restored.prepare()
            require(restored.population.cores[h.id].resident_weight_bytes()==0,"lifecycle restored archived cold")
            last=data["held"][-1];v.set(last);before=v.calls;old=restored.run("held-31",impulse(pack_ports(last["parts"])),last["parts"],recall=False)
            require(old["historical"] and old["receipt_sha256"]==records[-1]["receipt_sha256"] and v.calls==before,
                "lifecycle exact replay")
            fresh=restored.run("fresh",impulse(pack_ports(last["parts"])),last["parts"],recall=False)
            gates["cold_registry_replay"]=fresh["verified"] and fresh["output"]==last["expected"]
            results["registry"]=reg
            # Extra continuation pin after the actual fresh validation.
            if args.reactivation_registry:
                (root/"reactivation-registry.txt").write_text(save_registered_checkpoint(restored,material_root=root,verifier_sha256="7"*64),encoding="ascii")
        else:
            for k in ("archive_material_retained","rare_protected","no_unjustified_reactivation","temporary_release",
                "retained_held_exact","cold_registry_replay"):gates[k]=False
        report={"status":"COMPLETED","contract":CONTRACT,"prior":6458,"new_graphs":216,"qualification":48,
            "dataset_sha256":_hash(data),"records_sha256":_hash(records),"qualification_pins":proofs,
            "results":results,"gates":gates,"lifecycle_pass":all(gates.values()),
            "scope":"trusted independent qualification and selection; actual redundant archive, rare retention, bounded cold diagnostic, no demonstrated beneficial reactivation or autonomous selection"}
        _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()


if __name__=="__main__":main()
