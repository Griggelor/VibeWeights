"""Two actual local full-material birth cycles and independent selection.

Neutral birth lottery, explicit host execution of the chosen request,
separate selection fixtures and final retention, matched zero-birth arm.
This is a bounded lifecycle experiment, not automatic production evolution.
"""
import argparse
from vibeweights.fixture_memo import memoized_fixture
import json
import random
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_proposals import POLICY as PROPOSAL
from vibeweights.social_selection import _source,evaluate_selection,apply_selection,ARCHIVED
from vibeweights.local_reproduction import plan_generation,stage_request,GRAPH_MODE
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_weights import stage
from vibeweights.reachability_learned_gates import stage as train,teacher_examples
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.reachability_counterfactual import _draw
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_application import NativeApplication
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_selective_participation import (fixtures as selective, target,budgets,Verifier,require)
from probe_graph_rare_needed_peer import fresh_fixtures as rare
from probe_graph_wsp_stitch import fixtures as stitch
from probe_graph_wsp_cooperation import fixtures as mixed,original_data,cf_data,direct_data,learning_data
from probe_graph_full_reproduction import fixtures as reproduced
from probe_graph_local_participation import fixtures as participation

SEEDS=(154001,154002)
FAMILIES=("holdout","length_ood","structure_ood")
VERIFIER=_hash({"contract":"graph-two-cycle-evolution-v1","oracle":"independent-bfs-warshall-signed-ports"})
@memoized_fixture
def fixtures():
    seen={r["structure"] for f in (original_data,cf_data,direct_data,learning_data) for r in f()["rows"]}
    seen.update(s for row in mixed() for s in row["structures"])
    seen.update(r["structure"] for r in reproduced()[0])
    seen.update(s for row in participation()[0] for s in row["structures"])
    old,_=selective()
    new,_=selective(seed=150001,exclude_structures={s for r in old for s in r["structures"]},
        exclude_parity={tuple(p) for r in old for p in r["parts"] if all(v in (0,1) for v in p)})
    seen.update(s for rows in (old,new,rare()[0]) for row in rows for s in row["structures"])
    seen.update(r["structure"] for r in stitch()[0]);prior=len(seen)
    rng=random.Random(154101);rows=[]
    def draw(split,family,count):
        made=0
        for _ in range(30000):
            if made==count:break
            pair=_draw(rng,family)
            if pair is None:continue
            sig=[structural_signature(*decode(p)[:2]) for p,y in pair]
            if len(set(sig))!=2 or set(sig)&seen or any(len(p)>62 for p,y in pair):continue
            parts=[list(graph_part(p)) for p,y in pair]+[[99,154000+len(rows)]]
            if sum(len(p)+1 for p in parts)>128:continue
            shift=made%3;parts=parts[shift:]+parts[:shift]
            pack_ports(parts);seen.update(sig)
            rows.append({"episode":f"{split}-{family}-{made:03d}","split":split,"family":family,
                "parts":parts,"expected":list(target(parts)),"structures":sig})
            made+=1
        require(made==count,"two-cycle fixture exhaustion")
    draw("genesis","holdout",1)
    for cycle in (1,2):
        draw(f"pre-{cycle}","holdout",8);draw(f"post-{cycle}","holdout",8)
        for family in FAMILIES:draw(f"selection-{cycle}",family,4)
    for family in FAMILIES:draw("final",family,8)
    require(len(rows)==81 and len({s for row in rows for s in row["structures"]})==162,"fixture coverage")
    return rows,prior

def run_history(root,db,kind,seed,arm,rows,pin):
    session=f"{kind}-{seed}-{arm}";material=root/kind
    parent=GraphNativeCore(material,expected_sha256=pin,count=3)
    pop=SocialPopulation(db,[parent],width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1",
        impulse_source_sha256=VERIFIER,reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
    cap=3*parent.required_weight_bytes
    v=Verifier();v.set(rows[0]["parts"])
    init=pop.run(session,"genesis",[1.],pack_ports(rows[0]["parts"]),v,oracle_id="evolution",
        all_active=True,recall=False,learn=False,proposal_policy=PROPOSAL)
    require(init["verified"],"parent genesis")
    def prepare():
        wb,bb=budgets(pop,rows)
        prepare_native_resources(pop,session,budgets={"cpu":cap})
        return wb,bb
    def execute(row,*,learn,all_active,episode=None):
        v.set(row["parts"])
        return pop.run(session,episode or row["episode"],[1.],pack_ports(row["parts"]),v,oracle_id="evolution",
            all_active=all_active,recall=False,learn=learn,proposal_policy=PROPOSAL,
            native_work_budget=wb,native_buffer_budget=bb)
    wb,bb=prepare();boundary="genesis";cycles=[]
    for cycle in (1,2):
        pre=[r for r in rows if r["split"]==f"pre-{cycle}"]
        post=[r for r in rows if r["split"]==f"post-{cycle}"]
        for row in pre:execute(row,learn=True,all_active=True)
        plan=plan_generation(pop,session,after_episode=boundary,oracle_id="evolution",seed=seed+cycle,max_births=1,full_graph=True)
        require(len(plan["chosen"])==1,"one eligible neutral birth")
        record={"cycle":cycle,"plan":plan,"birth":None,"selection":None}
        if arm=="birth":
            rid=plan["chosen"][0];before=_source(pop,session)
            heads=pop.db.execute("SELECT * FROM social_heads_v1 WHERE session=?",(session,)).fetchall()
            staged=stage_request(pop,plan,rid,root/session/rid)
            require(staged["request"]["mode"]==GRAPH_MODE and _source(pop,session)==before,"local staging evidence")
            child=GraphNativeCore(root/session/rid,expected_sha256=staged["material_sha256"],count=3)
            pop=pop.extend(session,[child],expected_sha=_hash(pop.spec))
            require(pop.db.execute("SELECT * FROM social_heads_v1 WHERE session=?",(session,)).fetchall()==heads and pop._head(session,rid,"")[1]==0,
                "neutral admission")
            record["birth"]={"id":rid,"parent":staged["manifest"]["parent"]["owner"],
                "material_sha256":staged["material_sha256"],"changed":sum(m["changed"] for m in staged["manifest"]["metrics"].values()),
                "elements":sum(m["elements"] for m in staged["manifest"]["metrics"].values())}
            require(record["birth"]["changed"]>0,"full material changed")
            wb,bb=prepare()
        for row in post:execute(row,learn=True,all_active=True)
        boundary=post[-1]["episode"]
        if arm=="birth":
            cases=[]
            for row in rows:
                if row["split"]!=f"selection-{cycle}":continue
                q=Verifier();q.set(row["parts"])
                cases.append({"family":row["family"],"impulse":[1.],"payload":pack_ports(row["parts"]),
                    "oracle":q,"oracle_id":"evolution","seed":seed})
            before=_source(pop,session)
            report=evaluate_selection(pop,session,rid,cases,dependencies_clear=True,proposal_policy=PROPOSAL,recall=False)
            require(_source(pop,session)==before,"independent selection altered live history")
            # Only the newly born child may be archived in this bounded
            # experiment. The original parent is explicitly protected.
            if report["proposed"]==ARCHIVED:
                apply_selection(pop,session,report["id"],expected_revision=(before["residency"] or {}).get("revision",0))
            record["selection"]={"report_id":report["id"],"old":report["old"],"proposed":report["proposed"],
                "reason":report["reason"],"families":report["families"],"metrics":report["metrics"],
                "residency":_source(pop,session)["residency"]}
            wb,bb=prepare()
        cycles.append(record)
    held=[r for r in rows if r["split"]=="final"];frozen=_source(pop,session)["heads_sha256"]
    outcomes=[]
    for row in held:
        rr=execute(row,learn=False,all_active=False)
        require(not rr["updates"] and not rr["shot_ids"],"frozen final")
        outcomes.append({"episode":row["episode"],"family":row["family"],"verified":rr["verified"],
            "core_calls":rr["core_calls"],"evaluated_members":rr.get("evaluated_members",rr["members"]),
            "candidate":rr["candidate"],"released":rr["released"]})
    require(_source(pop,session)["heads_sha256"]==frozen,"final head state changed")
    if arm=="control":require(all(x["verified"] for x in outcomes),"parent-only control")
    # Independent isolated competence, including archived material. This
    # diagnostic is after final population outcomes and never updates heads.
    independent={}
    for owner,c in sorted(pop.cores.items()):
        c.assert_live();predictions=[]
        for row in held:
            y=c.contribute(pack_ports(row["parts"]))
            predictions.append(list(y))
        independent[owner]={"correct":sum(p==row["expected"] for p,row in zip(predictions,held)),
            "predictions":predictions,"material_sha256":c.material_sha256}
        c.assert_live();c.release_weights()
    require(independent["parent"]["correct"]==len(held) and parent.material_sha256==pin,"parent retention")
    wb,bb=prepare()
    # Existing checkpoint is for the material topology. The diagnostic uses
    # explicit population proposal policy, not the additive app.run default.
    app=NativeApplication(pop,session,oracle=v,oracle_id="evolution",weight_budgets={"cpu":cap},work_budget=wb,buffer_budget=bb)
    registry=save_registered_checkpoint(app,material_root=root,verifier_sha256=VERIFIER)
    before=_source(pop,session);last=held[-1];v.set(last["parts"])
    for c in pop.cores.values():c.release_weights()
    restored=restore_registered_checkpoint(db,session,registry,material_root=root,oracle=v,oracle_id="evolution",verifier_sha256=VERIFIER)
    require(restored._resource_plan()["devices"]["cpu"]["resident_bytes"]==0 and _source(restored.population,session)==before,
        "cold registry identity")
    restored.prepare();pop=restored.population
    replay=execute(last,learn=False,all_active=False)
    require(replay["historical"] and replay["verified"]==outcomes[-1]["verified"] and replay["released"]==outcomes[-1]["released"],
        "historical final replay")
    # Re-execution uses new episode ticket, so compare correctness and
    # contributions rather than require same alternative representative.
    fresh=execute(last,learn=False,all_active=False,episode="restart-fresh")
    for c in pop.cores.values():c.release_weights()
    return {"cycles":cycles,"final":outcomes,"independent":independent,"registry":registry,
        "historical_replay":True,"fresh_same_input_verified":fresh["verified"],"frozen_heads_sha256":frozen,
        "retained_weight_bytes":plan_native_resources(pop,session)["devices"]["cpu"]["required_bytes"],
        "residency":before["residency"]}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    root=parser.parse_args().output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    pins={"direct":stage(root/"direct",id="parent"),"trained":train(root/"trained",id="parent",seed=144001,mode="trained",examples=teacher_examples())}
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    db=Cooperation(root/"population.sqlite");histories={};summary={}
    try:
        for kind,pin in pins.items():
            summary[kind]={}
            for seed in SEEDS:
                k=str(seed);summary[kind][k]={}
                for arm in ("control","birth"):
                    h=run_history(root,db,kind,seed,arm,rows,pin);histories[f"{kind}-{seed}-{arm}"]=h
                    summary[kind][k][arm]={"correct":sum(x["verified"] for x in h["final"]),
                        "calls":sum(x["core_calls"] for x in h["final"]),"individual_correct":{k:x["correct"] for k,x in h["independent"].items()},
                        "births":[c["birth"] for c in h["cycles"] if c["birth"]],"selection":[c["selection"] for c in h["cycles"] if c["selection"]],
                        "retained_weight_bytes":h["retained_weight_bytes"],"historical_replay":h["historical_replay"],
                        "fresh_same_input_verified":h["fresh_same_input_verified"]}
        report={"status":"COMPLETED","contract":"graph-two-cycle-evolution-v1","dataset_sha256":_hash(rows),
            "histories_sha256":_hash(histories),"prior_excluded_structures":prior,"new_graphs":162,
            "practice_per_history":32,"selection_per_birth_history":24,"final_per_history":24,"results":summary,
            "scope":"two neutral birth cycles, selected parent may be original or descendant; host explicitly applies only new-child archive; bounded independent selection and retention, not competence gain or automatic application lifecycle"}
        _write(root/"histories.json",histories);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=="__main__":main()
