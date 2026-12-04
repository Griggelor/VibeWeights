"""Managed three-owner population: reachability, parity, serial composition."""
import argparse
import json
import random
from time import perf_counter
from vibeweights.fixture_memo import fixture_cache
import shutil
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.graph_wsp_serial import GraphWspSerialCore,serial_part
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.reachability_protocol import closure_oracle
from vibeweights.graph_wsp_stitch import stage as bridge_stage
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_work_budget import exact_test_budget
from vibeweights.native_buffer_budget import GRAPH_WORKSPACE
from vibeweights.native_application import NativeApplication
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_acquired_competence import fixtures as acquired
from probe_graph_wsp_stitch import label
from probe_graph_selective_participation import budgets,require
from probe_graph_wsp_cooperation import receipt,TRANSPORT

def fixtures():
    start=perf_counter()
    with fixture_cache():
        old,old_prior=acquired()
        require(old_prior==3114,"dev159 historical exclusion count")
        require(_hash({"rows":[r for r in old if r["split"]=="practice"]})==
            "6859b67a81c0e6fed17c5530f1fb2065cf1bf9bb826fbf0dbf4546b011497f24","dev159 historical teacher pin")
        require(_hash([r for r in old if r["split"]!="practice"])==
            "5d06a0b66010bd6fac3c59739a2a79a9d92fda9710593e48122d5040198241d7","dev159 historical held pin")
        print(f"historical fixture reconstruction: {perf_counter()-start:.3f}s",flush=True)
        rows,prior=acquired(seed=160101,exclude_structures={r["structure"] for r in old},pairs_per_split=8,packed=True)
    require(prior==3114+192,"dev160 historical exclusion count")
    print(f"all fixture generation: {perf_counter()-start:.3f}s",flush=True)
    rng=random.Random(160001);out=[]
    for i in range(0,len(rows),2):
        a,b=rows[i:i+2];require(a["pair_id"]==b["pair_id"],"serial pair")
        bits=[rng.randrange(2) for _ in range(7)]
        parts=[list(graph_part(a["payload"])),list(serial_part(b["payload"])),bits]
        expected=[2.*closure_oracle(a["payload"])-1.,2.*label(b["payload"])[1]-1.,2.*(sum(bits)%2)-1.]
        shift=(i//2)%3;parts=parts[shift:]+parts[:shift];expected=expected[shift:]+expected[:shift]
        pack_ports(parts);out.append({"episode":f"{a['split']}-{i//2}","split":a["split"],"parts":parts,
            "expected":expected,"structures":[a["structure"],b["structure"]]})
    return out,prior

class Verifier:
    def __init__(self):self.target=();self.calls=0
    def set(self,r):self.target=tuple(r["expected"])
    def __call__(self,v):
        self.calls+=1
        return v==self.target,sum(a==b for a,b in zip(v,self.target))/3.

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    # Copy only previously pinned source files into the trusted registry root.
    wsp_root=root/"wsp"
    for name in ("weights/networks/parity.json","weights/networks/parity.npz","LICENSE"):
        dst=wsp_root/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.wsp_source/name,dst)
    pin=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    receiver=LoopedParityCore(wsp_root,device="cpu")
    bp=bridge_stage(root/"bridge",receiver,"paired")
    g=GraphNativeCore(root/"graph",expected_sha256=pin,count=3)
    w=LoopedPortCore("w",receiver,count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
    c=GraphWspSerialCore("s",root/"graph",graph_sha256=pin,wsp_root=wsp_root,bridge_root=root/"bridge",bridge_sha256=bp,count=3)
    require(c.resident_weight_bytes()==0,"serial cold constructor")
    print("materials prepared; generating fixtures",flush=True)
    rows,prior=fixtures();require(len(rows)==32,"serial episode count");_write(root/"fixtures.json",rows)
    print("fixtures persisted; starting genesis",flush=True)
    db=Cooperation(root/"population.sqlite");v=Verifier()
    try:
        pop=SocialPopulation(db,[g,w,c],width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1",
            impulse_source_sha256=TRANSPORT,reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        first=rows[0];v.set(first);p=pack_ports(first["parts"])
        init=pop.run("mixed","genesis",[1.],p,v,oracle_id="serial",all_active=True,learn=False,recall=False)
        require(init["verified"],"serial genesis")
        cap=plan_native_resources(pop,"mixed")["devices"]["cpu"]["required_bytes"]
        require(cap==g.required_weight_bytes+receiver.required_weight_bytes+c.required_weight_bytes,"private full weights")
        for owner in (g,w,c):
            if owner is w:receiver.release_weights()
            else:owner.release_weights()
        try:prepare_native_resources(pop,"mixed",budgets={"cpu":cap-1})
        except ContractError:pass
        else:raise ContractError("serial weight cap refusal")
        require(g.resident_weight_bytes()==receiver.parameter_bytes()==c.resident_weight_bytes()==0,"budget refused before load")
        print("genesis and weight refusal passed; planning budgets",flush=True)
        wb,bb=budgets(pop,rows)
        app=NativeApplication(pop,"mixed",oracle=v,oracle_id="serial",weight_budgets={"cpu":cap},work_budget=wb,buffer_budget=bb)
        app.prepare()
        for row in rows[:8]:
            v.set(row)
            rr=pop.run("mixed",row["episode"],[1.],pack_ports(row["parts"]),v,oracle_id="serial",all_active=True,learn=True,recall=False,
                native_work_budget=wb,native_buffer_budget=bb)
            require(rr["verified"],"serial practice")
        print("eight forced practice episodes verified",flush=True)
        before=_source(pop,"mixed");n=v.calls
        # Exact per-case cap-1 refuses before verifier or history mutation.
        work=exact_test_budget(pop,p,sorted(pop.cores));work["native"][bp]["dense_macs"]-=1
        try:pop.run("mixed","bad-work",[1.],p,v,oracle_id="serial",all_active=True,learn=False,recall=False,native_work_budget=work)
        except ContractError:pass
        else:raise ContractError("serial work cap refusal")
        require(_source(pop,"mixed")==before and v.calls==n,"work refusal side effect")
        held=[]
        for row in rows[8:]:
            v.set(row);res=app.run(row["episode"],[1.],row["parts"],learn=False,recall=False);rr=receipt(db,"mixed",row["episode"])
            require(res["verified"]==(res["output"] is not None),"serial release integrity")
            if res["verified"]:
                require(res["output"]==row["expected"],"serial unsupported release")
            joint=bool(res["verified"] and rr["members"]==["g","s","w"] and
                set(rr["marginal"])=={"g","s","w"} and all(z>0 for z in rr["marginal"].values()))
            held.append({"episode":row["episode"],"receipt_sha256":res["receipt_sha256"],"contributions":rr["contributions"],
                "marginal":rr["marginal"],"core_calls":rr["core_calls"],"verified":res["verified"],
                "jointly_necessary":joint,"members":rr["members"]})
            _write(root/"held.json",held)
            print(f"held {len(held)}/24 verified={res['verified']} joint={joint}",flush=True)
        require(_source(pop,"mixed")["heads_sha256"]==before["heads_sha256"],"frozen heads")
        registry=save_registered_checkpoint(app,material_root=root,verifier_sha256="6"*64)
        g.release_weights();receiver.release_weights();c.release_weights()
        restored=restore_registered_checkpoint(db,"mixed",registry,material_root=root,oracle=v,oracle_id="serial",verifier_sha256="6"*64)
        require(restored._resource_plan()["devices"]["cpu"]["resident_bytes"]==0,"serial cold registry")
        restored.prepare();last=rows[-1];v.set(last);n=v.calls
        res=restored.run(last["episode"],[1.],last["parts"],learn=False,recall=False)
        require(res["historical"] and res["receipt_sha256"]==held[-1]["receipt_sha256"] and v.calls==n,"serial historical replay")
        fresh=restored.run("fresh",[1.],last["parts"],learn=False,recall=False)
        require(fresh["verified"]==held[-1]["verified"] and
            receipt(db,"mixed","fresh")["contributions"]==held[-1]["contributions"],"serial fresh restart")
        verified=sum(r["verified"] for r in held)
        joint=sum(r["jointly_necessary"] for r in held)
        report={"status":"COMPLETED","contract":"managed-graph-wsp-serial-v1","dataset_sha256":_hash(rows),
            "held_sha256":_hash(held),"prior_excluded_structures":prior,"new_graphs":64,"practice":8,"held_verified":verified,
            "held_jointly_necessary":joint,"owned_weight_bytes":cap,"serial_weight_bytes":c.required_weight_bytes,
            "registry":registry,"exact_historical_replay":True,"fresh_verified":fresh["verified"],
            "serial_pass":verified==joint==24 and fresh["verified"],"work_budget":wb,"buffer_budget":bb,
            "scope":"three social owners, one fixed serial composite with two private kernels, no dynamic serial peer routing"}
        _write(root/"held.json",held);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=="__main__":main()
