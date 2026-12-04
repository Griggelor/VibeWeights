"""Actual frozen pair qualification and consent with three independent receivers.

This is a fixed four-owner technical ABI experiment, not population growth.
No autonomous archive, selection or new competence claim.
"""
import argparse,json,random
from pathlib import Path
import torch
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_serial import FOUR_POLICY,diagnostic_budget,subsets
from vibeweights.social_serial_context import ContextGraphPeer,ContextWspPeer,impulse
from vibeweights.graph_native_core import GraphNativeCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.reachability_learned_gates import stage,teacher_examples
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.fixture_memo import fixture_cache
from probe_graph_managed_serial import fixtures as managed_fixtures,require,refuse
from probe_graph_social_serial_context import Verifier
from collections import defaultdict

CONTRACT="serial-four-owner-abi-evidence-v1"

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    # Technical re-execution of the previously pinned qualification cohort,
    # not a new held scientific dataset. No overlap claim.
    old=managed_fixtures()
    require(_hash(old)=="a7b01b0de34475f1bf12bb40be7b86cc58dcdabce7490377d3c71db449c5ca2e","four exact dev172 corpus")
    rows=old["qualification"]+[{"payload":[98,181000+i],"expected":None,"family":"unsupported","size":0} for i in range(8)]
    _write(root/"fixtures.json",rows)
    gp=stage(root/"graph",id="g",seed=144001,mode="trained",examples=teacher_examples())
    g=GraphNativeCore(root/"graph",expected_sha256=gp,count=3);g.assert_live()
    db=Cooperation(root/"social.sqlite");v=Verifier();records=[];results={};gates={}
    try:
        # Counterbalance both the sole complementary receiver and the
        # duplicated capability. Each kernel and bridge owns its tensors.
        for order,paired,swapped in (("paired-redundant",("a","b"),("z",)),("swapped-redundant",("z",),("a","b"))):
            cores=[ContextGraphPeer("g",g)];receivers=[]
            for peer in sorted((*paired,*swapped)):
                w=LoopedParityCore(a.wsp_source,device="cpu");mode="paired" if peer in paired else "swapped"
                path=root/f"{order}-{peer}";pin=bridge_stage(path,w,mode)
                b=Stitch(path,expected_sha256=pin,receiver=w);receivers.append((w,b))
                cores.append(ContextWspPeer(peer,w,b))
            pop=SocialPopulation(db,cores,width=32,credit_policy=FOUR_POLICY,
                impulse_source_sha256=_hash(["four-owner-abi-v1","histogram"]))
            owners=sorted(pop.cores)
            def run(row,ep,*,learn=False,budget=None):
                v.set(row);p=row["payload"]
                return pop.run(order,ep,impulse(p,"histogram"),p,v,oracle_id="four-abi",learn=learn,
                    all_active=True,recall=False,serial_budget=diagnostic_budget(pop,p,owners) if budget is None else budget)
            p=rows[0];cap=diagnostic_budget(pop,p["payload"],owners);before=v.calls
            refuse(lambda:run(p,"cap",budget={**cap,"subsets":15}),"aggregate budget")
            require(v.calls==before and not db.db.execute("SELECT 1 FROM social_population_v1 WHERE session=?",(order,)).fetchone(),
                "four preflight rollback")
            pair_ok=True;actual=0;counts={}
            for i,row in enumerate(rows):
                rr=run(row,f"qual-{i}");attempts=rr["serial_causal"]["attempts"]
                require([tuple(x["members"]) for x in attempts]==list(subsets(owners,limit=4)),"four actual complete interventions")
                require(not rr["updates"] and not rr["shot_ids"],"four frozen qualification")
                desired=set(paired if row["family"]=="reachable" else swapped) if row["expected"] is not None else set()
                for peer in (*paired,*swapped):
                    pair=next(x for x in attempts if x["members"]==sorted(["g",peer]))
                    pair_ok &= pair["assessment"]["verified"]==(peer in desired)
                    if peer in desired:pair_ok &= pair["candidate"]==[row["expected"]]
                if row["expected"] is None:require(rr["serial_causal"]["actual"]["native_forwards"]==0,"four unsupported no native")
                actual+=rr["serial_causal"]["actual"]["native_forwards"]
                for peer in desired:counts[peer]=counts.get(peer,0)+1
                records.append({"session":order,"episode":rr["episode"],"receipt_sha256":_hash({k:v for k,v in rr.items() if k!="historical"})})
            before=v.calls;again=run(rows[-1],f"qual-{len(rows)-1}")
            require(again["historical"] and v.calls==before,"four historical replay no oracle")
            require(not db.db.execute("SELECT 1 FROM social_heads_v1 WHERE session=?",(order,)).fetchone(),"four no learning")
            gates[order]={"actual_pair_qualification":bool(pair_ok),"complete_actual_interventions":True,
                "cap_refusal":True,"frozen_replay":True,"unsupported_no_native_work":True}
            results[order]={"receiver_verified_cases":counts,"actual_native_forwards":actual,"cases":len(rows)}
            for w,b in receivers:w.release_weights();b.t.clear()
    finally:db.close();g.release_weights()
    report={"status":"COMPLETED","contract":CONTRACT,"cases":len(rows),"assignments":2,
        "new_graphs":0,"dataset_sha256":_hash(rows),"records_sha256":_hash(records),
        "results":results,"gates":gates,"four_abi_pass":all(all(g.values()) for g in gates.values()),
        "scope":"technical frozen fixed four-owner reference, historical qualification cohort, not managed growth or autonomous selection"}
    _write(root/"records.json",records);_write(root/"report.json",report);print(json.dumps(report,indent=2))

if __name__=="__main__":main()
