"""Selective participation on heterogeneous support requirements.

The shared impulse is a generic hashed histogram of port-leading symbols,
not a semantic encoder, expert ID, competence label, oracle or dispatcher.
Constant impulse is a matched negative control. Native weights stay frozen.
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
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.reachability_protocol import decode,structural_signature,bfs_oracle,closure_oracle
from vibeweights.reachability_counterfactual import _draw
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports,unpack_ports
from vibeweights.native_resources import plan_native_resources
from vibeweights.native_work_budget import exact_test_budget as work,normalize as normalize_work,POLICY_V2
from vibeweights.native_buffer_budget import plan as buffer_plan,normalize as normalize_buffers,POLICY_V3
from vibeweights.native_application import NativeApplication
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_wsp_cooperation import TRANSPORT,receipt,fixtures as mixed,original_data,cf_data,direct_data,learning_data
from probe_graph_full_reproduction import fixtures as reproduced
from probe_graph_local_participation import fixtures as prior_participation

SEED=149001
CATEGORIES=("both","graph","parity","neither")
SPLITS={"practice":24,"holdout":8,"length_ood":8,"structure_ood":8}
POLICIES=("magnitude-v1","directional-v1")
IMPULSES=("constant","leading-symbol-histogram")
WIDTH=33
def require(ok,why):
    if not ok:raise ContractError(why)
def target(parts):
    out=[]
    for p in parts:
        if p[0]==13:
            y=closure_oracle(p[1:]);require(y==bfs_oracle(p[1:]),"independent graph oracles")
            out.append(2.*y-1.)
        elif all(v in (0,1) for v in p):out.append(2.*(sum(p)%2)-1.)
        else:out.append(0.)
    return tuple(out)
@memoized_fixture
def fixtures(*,seed=SEED,exclude_structures=(),exclude_parity=(),practice_counts=None):
    seen={r["structure"] for f in (original_data,cf_data,direct_data,learning_data) for r in f()["rows"]}
    seen.update(s for row in mixed() for s in row["structures"])
    seen.update(r["structure"] for r in reproduced()[0])
    seen.update(s for row in prior_participation()[0] for s in row["structures"])
    seen.update(exclude_structures)
    prior=len(seen);rng=random.Random(seed);rows=[];parity_seen=set(exclude_parity);unknown_counter=100
    def parity():
        for _ in range(20000):
            bits=tuple(rng.randrange(2) for _ in range(rng.randrange(5,12)))
            if bits not in parity_seen:parity_seen.add(bits);return list(bits)
        raise ContractError("parity fixture exhaustion")
    def unknown():
        nonlocal unknown_counter
        unknown_counter+=1
        return [99,unknown_counter,rng.randrange(100,999)]
    for sp,count in SPLITS.items():
        local=[]
        for cat in CATEGORIES:
            goal=practice_counts[cat] if sp=='practice' and practice_counts is not None else count
            made=0
            for _ in range(20000):
                if made==goal:break
                sig=[]
                if cat in ("both","graph"):
                    pair=_draw(rng,"holdout" if sp=="practice" else sp)
                    if pair is None:continue
                    sig=[structural_signature(*decode(p)[:2]) for p,y in pair]
                    if len(set(sig))!=2 or set(sig)&seen or any(len(p)>62 for p,y in pair):continue
                    parts=[list(graph_part(p)) for p,y in pair]
                    # Reserve enough for any third port before drawing it.
                    if sum(len(p)+1 for p in parts)+12>128:continue
                    parts.append(parity() if cat=="both" else unknown())
                elif cat=="parity":parts=[parity(),parity(),unknown()]
                else:parts=[unknown(),unknown(),unknown()]
                shift=made%3;parts=parts[shift:]+parts[:shift];pack_ports(parts)
                seen.update(sig);local.append({"split":sp,"category":cat,"episode":f"{sp}-{cat}-{made:03d}",
                    "parts":parts,"expected":list(target(parts)),"structures":sig});made+=1
            require(made==goal,"selective fixtures")
        rng.shuffle(local);rows.extend(local)
    require(len({s for row in rows for s in row["structures"]})==sum(len(row["structures"]) for row in rows),"graph uniqueness")
    require(len({_hash(row["parts"]) for row in rows})==len(rows),"episode uniqueness")
    return rows,prior

def impulse(payload,kind):
    if kind=="constant":return [1.]
    if kind!="leading-symbol-histogram":raise ContractError("impulse mode")
    # Same transform for all numeric symbols; no special graph/parity tests.
    bins=[0.]*32
    for p in unpack_ports(payload,3):bins[int(_hash(["leading-symbol-v1",p[0]])[:8],16)%32]+=1./3
    x=torch.tensor([1.,*bins],dtype=torch.float32)
    return (x/x.norm()).tolist()
class Verifier:
    def __init__(self):self.target=None
    def set(self,parts):self.target=target(parts)
    def __call__(self,v):
        # Empty unsupported tasks never release a fabricated answer.
        good=sum(x==y and y!=0 for x,y in zip(v,self.target))
        wrong=sum(x!=0 and x!=y for x,y in zip(v,self.target))
        return any(self.target) and v==self.target,(good-wrong)/3.

def budgets(pop,rows):
    owners=sorted(pop.cores);w={"contract":POLICY_V2,"core_calls":len(owners),"readout_macs":0,"native":{}}
    b={"contract":POLICY_V3,"devices":{}}
    for row in rows:
        p=pack_ports(row["parts"]);wi=work(pop,p,owners)
        bi=buffer_plan(pop,p,owners,policy=POLICY_V3)
        w["readout_macs"]=max(w["readout_macs"],wi["readout_macs"])
        for src,counts in wi["native"].items():
            counts={"dense_macs":0,**counts}
            caps=w["native"].setdefault(src,dict.fromkeys(counts,0))
            for k,v in counts.items():caps[k]=max(caps[k],v)
        for d,counts in bi["max_per_named_buffer"].items():
            caps=b["devices"].setdefault(d,dict.fromkeys(counts,0))
            for k,v in counts.items():caps[k]=max(caps[k],v)
    return normalize_work(w),normalize_buffers(b)
def need(cat):
    return {"both":{"g","w"},"graph":{"g"},"parity":{"w"},"neither":set()}[cat]
def observe(rr,row):
    expected=tuple(row["expected"]);wanted=need(row["category"]);members=set(rr["members"])
    correct=(rr["verified"] and tuple(rr["released"])==expected) if wanted else (not rr["verified"] and rr["released"] is None)
    return {"correct":bool(correct),"exact_members":members==wanted,
        "unnecessary":len(members-wanted),"missing":len(wanted-members),
        "members":rr["members"],"scores":rr["scores"],"self_activated":rr["self_activated"],"events":rr["events"],
        "contributions":rr["contributions"],"core_calls":rr["core_calls"],"verified":rr["verified"]}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    trainrows=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]!="practice"]
    require(len(trainrows)==len(held)==96,"matched exposure counts")
    pin=stage(root/"g",id="g",seed=144001,mode="trained",examples=teacher_examples())
    db=Cooperation(root/"population.sqlite");results={};diagnostics={}
    try:
        for mode in IMPULSES:
            for policy in POLICIES:
                session=mode+"-"+policy;g=GraphNativeCore(root/"g",expected_sha256=pin,count=3)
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
                    rr=pop.run(session,row["episode"],impulse(p,mode),p,v,oracle_id="selective",all_active=True,learn=True,recall=False,
                        native_work_budget=wb,native_buffer_budget=bb)
                    require(observe(rr,row)["correct"],"all-active practice")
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
                results[session]={"arms":arms,"frozen_heads":frozen,"material":pop.identities,"owned_weight_bytes":cap}
                diagnostics[session]=obs;g.release_weights();w._kernel.release_weights()
        gates={}
        for name,value in results.items():
            for arm,c in value["arms"].items():
                gates[name+"/"+arm]={"correct_all":all(v["correct"]==v["cases"] for v in c.values()),
                    "exact_members_all":all(v["exact_members"]==v["cases"] for v in c.values()),
                    "no_unsupported_release":c["neither"]["verified"]==0}
        report={"status":"COMPLETED","contract":"graph-selective-participation-v1","dataset_sha256":_hash(rows),
            "diagnostics_sha256":_hash(diagnostics),"prior_excluded_structures":prior,"new_graphs":192,"practice":96,"held":96,
            "results":results,"gates":gates,"scope":"explicit transport; shared leading-symbol histogram is a hand-supplied feature, not learned semantics; no native weight learning"}
        _write(root/"diagnostics.json",diagnostics);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=="__main__":main()
