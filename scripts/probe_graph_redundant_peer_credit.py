"""Matched fresh invitation feedback controls with existing local policies."""
import argparse
import json
from pathlib import Path
import torch
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources
from vibeweights.native_application import NativeApplication
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_selective_participation import (fixtures,require,impulse,Verifier,budgets,observe,receipt,TRANSPORT,WIDTH,POLICIES,CATEGORIES)

PEER_POLICIES=("legacy-v1","verified-redundant-neutral-v1","verified-redundant-cost-v1")
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    old,_=fixtures()
    rows,prior=fixtures(seed=150001,exclude_structures={s for r in old for s in r["structures"]},
        exclude_parity={tuple(p) for r in old for p in r["parts"] if all(v in (0,1) for v in p)})
    require(_hash(old)=="ef61f03da8eeda7736e4756c389474605f282f426d314530fb37ecf4984c5762","original fixture pin")
    _write(root/"fixtures.json",rows)
    trainrows=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]!="practice"]
    require(len(trainrows)==len(held)==96,"matched exposure counts")
    pin=stage(root/"g",id="g",seed=144001,mode="trained",examples=teacher_examples())
    db=Cooperation(root/"population.sqlite");results={};diagnostics={}
    try:
        mode="leading-symbol-histogram"
        for peer_policy in PEER_POLICIES:
            for policy in POLICIES:
                session=peer_policy+"-"+policy;g=GraphNativeCore(root/"g",expected_sha256=pin,count=3)
                w=LoopedPortCore("w",LoopedParityCore(a.wsp_source,device="cpu"),count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
                pop=SocialPopulation(db,[g,w],width=1 if mode=="constant" else WIDTH,
                    credit_policy="isolated-activation-v2",self_credit_policy=policy,
                    impulse_source_sha256=_hash(["selective-impulse-v1",mode]),reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
                v=Verifier();first=trainrows[0];v.set(first["parts"]);p=pack_ports(first["parts"])
                init=pop.run(session,"genesis",impulse(p,mode),p,v,oracle_id="selective",all_active=True,learn=False,recall=False)
                require(observe(init,first)["correct"],"all-active baseline")
                cap=plan_native_resources(pop,session)["devices"]["cpu"]["required_bytes"];wb,bb=budgets(pop,rows)
                app=NativeApplication(pop,session,oracle=v,oracle_id="selective",weight_budgets={"cpu":cap},
                    work_budget=wb,buffer_budget=bb,diagnostic_all_active=False);app.prepare()
                for row in trainrows:
                    v.set(row["parts"]);p=pack_ports(row["parts"])
                    rr=pop.run(session,row["episode"],impulse(p,mode),p,v,oracle_id="selective",all_active=True,learn=True,recall=False,peer_credit_policy=peer_policy,
                        native_work_budget=wb,native_buffer_budget=bb)
                    require(observe(rr,row)["correct"],"all-active practice")
                # Self head coefficients must match for all three peer policies.
                self_weights={owner:pop._head(session,owner,"")[0].tolist() for owner in sorted(pop.cores)}
                frozen=_source(pop,session)["heads_sha256"]
                arms={k:{cat:dict.fromkeys(("cases","correct","exact_members","unnecessary","missing","core_calls","verified"),0)
                      for cat in CATEGORIES} for k in ("off","on","forced")}
                obs=[]
                for idx,row in enumerate(held):
                    p=pack_ports(row["parts"]);x=impulse(p,mode);v.set(row["parts"]);record={"episode":row["episode"],"category":row["category"],"split":row["split"],"arms":{}}
                    for arm in (("off","on","forced") if idx%2==0 else ("on","off","forced")):
                        ep=arm+"-"+row["episode"]
                        if arm=="forced":
                            rr=pop.run(session,ep,x,p,v,oracle_id="selective",all_active=True,learn=False,recall=False,
                                native_work_budget=wb,native_buffer_budget=bb)
                        else:
                            app.run(ep,x,row["parts"],learn=False,recall=arm=="on");rr=receipt(db,session,ep)
                        require(rr["updates"]==[] and rr["shot_ids"]==[],"frozen intervention")
                        q=observe(rr,row);record["arms"][arm]=q;c=arms[arm][row["category"]];c["cases"]+=1
                        for k in ("correct","exact_members","unnecessary","missing","core_calls","verified"):c[k]+=int(q[k])
                    require(record["arms"]["off"]["scores"]==record["arms"]["on"]["scores"],"matched activation scores")
                    require(record["arms"]["forced"]["correct"],"frozen competence control")
                    obs.append(record)
                require(_source(pop,session)["heads_sha256"]==frozen,"held heads changed")
                results[session]={"arms":arms,"frozen_heads":frozen,"material":pop.identities,"self_weights":self_weights,"owned_weight_bytes":cap}
                diagnostics[session]=obs;g.release_weights();w._kernel.release_weights()
        for policy in POLICIES:
            require(all(results[p+"-"+policy]["self_weights"]==results["legacy-v1-"+policy]["self_weights"] for p in PEER_POLICIES),"peer policy altered self head")
        gates={}
        for name,value in results.items():
            for arm,c in value["arms"].items():
                gates[name+"/"+arm]={"correct_all":all(v["correct"]==v["cases"] for v in c.values()),
                    "exact_members_all":all(v["exact_members"]==v["cases"] for v in c.values()),
                    "no_unsupported_release":c["neither"]["verified"]==0}
        report={"status":"COMPLETED","contract":"graph-redundant-peer-credit-v1","dataset_sha256":_hash(rows),
            "diagnostics_sha256":_hash(diagnostics),"prior_excluded_structures":prior,"new_graphs":192,"practice":96,"held":96,
            "results":results,"gates":gates,"scope":"fixed new balanced public fixtures, invitation feedback only, unchanged self head coefficients; no semantic transfer or automatic policy promotion"}
        _write(root/"diagnostics.json",diagnostics);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=="__main__":main()
