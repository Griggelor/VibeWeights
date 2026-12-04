"""Matched fresh invitation feedback controls with existing local policies."""
import argparse
from vibeweights.fixture_memo import memoized_fixture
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

from probe_graph_wsp_stitch import fixtures as stitch_fixtures
from collections import Counter
from vibeweights.social_head_replay import POLICY as RIDGE,STRATIFIED_POLICY
from probe_graph_rare_needed_peer import fresh_fixtures as rare_fixtures
from probe_graph_two_cycle_evolution import fixtures as evolution_fixtures

PEER_POLICIES=("legacy-v1","verified-redundant-cost-v1")
HEAD_POLICIES=("online-sgd-v1",RIDGE,STRATIFIED_POLICY)
POLICIES=("directional-v1",)
ORDERS=("interleaved","rare-first")
PRACTICE={"both":6,"graph":78,"parity":6,"neither":6}

@memoized_fixture
def fresh_fixtures():
    old,_=fixtures()
    require(_hash(old)=="ef61f03da8eeda7736e4756c389474605f282f426d314530fb37ecf4984c5762","dev149 pin")
    def structures(rows):return {s for r in rows for s in r["structures"]}
    def parity(rows):return {tuple(p) for r in rows for p in r["parts"] if all(v in (0,1) for v in p)}
    previous,_=fixtures(seed=150001,exclude_structures=structures(old),exclude_parity=parity(old))
    require(_hash(previous)=="33b5dc3733c19b1cc41d5b221add737c87d841d68e1b0b9c7b3a1cb993ca8a37","dev150 pin")
    stitch,_=stitch_fixtures()
    require(_hash(stitch)=="bf6815ab8d93649593009552e90e3a46901e14069cfbf334ead82619c6bf4413","dev152 pin")
    rare,_=rare_fixtures()
    require(_hash(rare)=="347a66c74dc24ee4aeca7b02f4e206aa6b8582d4c62650150d8cc85142d0ca82","dev153 pin")
    evolution,_=evolution_fixtures()
    rows,prior=fixtures(seed=155001,exclude_structures=structures(old)|structures(previous)|structures(rare)|structures(evolution)|{r["structure"] for r in stitch},
        exclude_parity=parity(old)|parity(previous)|parity(rare),practice_counts=PRACTICE)
    require(Counter(r["category"] for r in rows if r["split"]=="practice")==PRACTICE,"rare exposure count")
    return rows,prior

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fresh_fixtures()
    _write(root/"fixtures.json",rows)
    trainrows=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]!="practice"]
    require(len(trainrows)==len(held)==96,"matched exposure counts")
    pin=stage(root/"g",id="g",seed=144001,mode="trained",examples=teacher_examples())
    db=Cooperation(root/"population.sqlite");results={};diagnostics={}
    try:
        mode="leading-symbol-histogram"
        for order in ORDERS:
          practice=trainrows if order=="interleaved" else sorted(trainrows,key=lambda r:r["category"]=="graph")
          for head_policy in HEAD_POLICIES:
            for peer_policy in PEER_POLICIES:
                policy="directional-v1"
                session=order+"-"+head_policy+"-"+peer_policy;g=GraphNativeCore(root/"g",expected_sha256=pin,count=3)
                w=LoopedPortCore("w",LoopedParityCore(a.wsp_source,device="cpu"),count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
                pop=SocialPopulation(db,[g,w],width=1 if mode=="constant" else WIDTH,
                    credit_policy="isolated-activation-v2",self_credit_policy=policy,head_policy=head_policy,
                    impulse_source_sha256=_hash(["selective-impulse-v1",mode]),reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
                v=Verifier();first=practice[0];v.set(first["parts"]);p=pack_ports(first["parts"])
                init=pop.run(session,"genesis",impulse(p,mode),p,v,oracle_id="selective",all_active=True,learn=False,recall=False)
                require(observe(init,first)["correct"],"all-active baseline")
                cap=plan_native_resources(pop,session)["devices"]["cpu"]["required_bytes"];wb,bb=budgets(pop,rows)
                app=NativeApplication(pop,session,oracle=v,oracle_id="selective",weight_budgets={"cpu":cap},
                    work_budget=wb,buffer_budget=bb,diagnostic_all_active=False);app.prepare()
                for row in practice:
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
        for order in ORDERS:
            for head_policy in HEAD_POLICIES:
                require(all(results[order+"-"+head_policy+"-"+p]["self_weights"]==results[order+"-"+head_policy+"-legacy-v1"]["self_weights"] for p in PEER_POLICIES),"peer policy altered self head")
        gates={}
        for name,value in results.items():
            for arm,c in value["arms"].items():
                gates[name+"/"+arm]={"correct_all":all(v["correct"]==v["cases"] for v in c.values()),
                    "exact_members_all":all(v["exact_members"]==v["cases"] for v in c.values()),
                    "no_unsupported_release":c["neither"]["verified"]==0,
                    "rare_needed_preserved":c["both"]["correct"]==c["both"]["cases"] and c["parity"]["correct"]==c["parity"]["cases"]}
        report={"status":"COMPLETED","contract":"graph-stratified-local-replay-v1","dataset_sha256":_hash(rows),
            "diagnostics_sha256":_hash(diagnostics),"prior_excluded_structures":prior,"new_graphs":sum(len(r["structures"]) for r in rows),"practice_counts":PRACTICE,"orders":list(ORDERS),"head_policies":list(HEAD_POLICIES),"practice":96,"held":96,
            "results":results,"gates":gates,"scope":"rare partner exposure, bounded local reward-sign replay vs legacy methods, no changed thresholds or native weights; balanced fresh held cases, no automatic promotion"}
        _write(root/"diagnostics.json",diagnostics);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=="__main__":main()
