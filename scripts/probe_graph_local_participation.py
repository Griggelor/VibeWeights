"""Fresh matched local participation controls, no new cognitive mechanism.

Compare existing magnitude/directional activation credit and recall off/on.
All training is local social heads; graph and WSP materials are frozen.
The prior dev146 negative gate is not reinterpreted as a successful run.
"""
import argparse
from vibeweights.fixture_memo import memoized_fixture
import json
import random
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,SELF_THRESHOLD,INVITE_THRESHOLD,ACCEPT_THRESHOLD
from vibeweights.graph_native_core import GraphNativeCore,graph_part
from vibeweights.reachability_weights import stage
from vibeweights.reachability_learned_gates import stage as train,teacher_examples
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.reachability_counterfactual import _draw
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources
from vibeweights.native_application import NativeApplication
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_wsp_cooperation import (TRANSPORT,VERIFIER,SPLITS,Verifier,expected,receipt,aggregate_budgets,
    verify_receipt,assess_receipt,fixtures as old_mixed,original_data,cf_data,direct_data,learning_data)
from probe_graph_full_reproduction import fixtures as reproduction_data

SEED=148001
POLICIES=("magnitude-v1","directional-v1")
def require(ok,why):
    if not ok:raise ContractError(why)
@memoized_fixture
def fixtures():
    seen={r["structure"] for f in (original_data,cf_data,direct_data,learning_data) for r in f()["rows"]}
    seen.update(s for row in old_mixed() for s in row["structures"])
    seen.update(r["structure"] for r in reproduction_data()[0]);prior=len(seen)
    rng=random.Random(SEED);rows=[]
    for sp,count in SPLITS.items():
        made=0
        for _ in range(20000):
            if made==count:break
            pair=_draw(rng,"holdout" if sp=="practice" else sp)
            if pair is None:continue
            sig=[structural_signature(*decode(p)[:2]) for p,y in pair]
            if len(set(sig))!=2 or set(sig)&seen or any(len(p)>62 for p,y in pair):continue
            bits=[rng.randrange(2) for _ in range(4+made%5)]
            parts=[list(graph_part(p)) for p,y in pair]+[bits]
            shift=made%3;parts=parts[shift:]+parts[:shift]
            if sum(len(p)+1 for p in parts)>128:continue
            seen.update(sig);rows.append({"split":sp,"episode":f"{sp}-{made:03d}","parts":parts,
                "expected":list(expected(parts)),"structures":sig})
            made+=1
        require(made==count,"fresh participation fixtures")
    return rows,prior

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True)
    a=parser.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    rows,prior=fixtures();require(len(rows)==60 and len({s for row in rows for s in row["structures"]})==120,"fixture counts")
    _write(root/"fixtures.json",rows)
    db=Cooperation(root/"population.sqlite");results={};diagnostics={}
    try:
        for kind in ("direct","trained"):
            name=f"g-{kind}";material=root/name
            pin=stage(material,id=name) if kind=="direct" else train(material,id=name,seed=144001,mode="trained",examples=teacher_examples())
            results[kind]={};diagnostics[kind]={}
            for policy in POLICIES:
                session=f"{kind}-{policy}";g=GraphNativeCore(material,expected_sha256=pin,count=3)
                w=LoopedPortCore("w",LoopedParityCore(a.wsp_source,device="cpu"),count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
                pop=SocialPopulation(db,[g,w],width=1,credit_policy="isolated-activation-v2",self_credit_policy=policy,
                    impulse_source_sha256=TRANSPORT,reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
                v=Verifier();first=rows[0];v.set(first["parts"])
                init=pop.run(session,"genesis",[1.],pack_ports(first["parts"]),v,oracle_id="mixed",all_active=True,learn=False,recall=False)
                verify_receipt(init,first["parts"],name,"w")
                cap=plan_native_resources(pop,session)["devices"]["cpu"]["required_bytes"];wb,bb=aggregate_budgets(pop,rows)
                app=NativeApplication(pop,session,oracle=v,oracle_id="mixed",weight_budgets={"cpu":cap},
                    work_budget=wb,buffer_budget=bb,diagnostic_all_active=False)
                app.prepare()
                for row in rows[:SPLITS["practice"]]:
                    v.set(row["parts"])
                    q=pop.run(session,row["episode"],[1.],pack_ports(row["parts"]),v,oracle_id="mixed",
                        all_active=True,learn=True,recall=False,native_work_budget=wb,native_buffer_budget=bb)
                    verify_receipt(q,row["parts"],name,"w")
                head_sha=_source(pop,session)["heads_sha256"]
                heads={}
                for owner in sorted(pop.cores):
                    for peer in ("",*(p for p in sorted(pop.cores) if p!=owner)):
                        weights,rev,sha=pop._head(session,owner,peer)
                        heads[owner+":"+peer]={"score":float(weights[0]),"revision":rev,"sha256":sha}
                counters={mode:{"verified":{sp:0 for sp in SPLITS if sp!="practice"},
                    "jointly_necessary":{sp:0 for sp in SPLITS if sp!="practice"},
                    "self_activated":{name:0,"w":0},"members":{name:0,"w":0},"invite_events":0,
                    "peer_join_events":0,"core_calls":0} for mode in ("recall_off","recall_on")}
                held=[]
                for idx,row in enumerate(rows[SPLITS["practice"]:]):
                    v.set(row["parts"]);pair={}
                    # Counterbalance observation order; frozen heads and no
                    # shots/retrieval beyond the existing local invitations.
                    for recall in ((False,True) if idx%2==0 else (True,False)):
                        mode="recall_on" if recall else "recall_off";ep=mode+"-"+row["episode"]
                        response=app.run(ep,[1.],row["parts"],learn=False,recall=recall)
                        rr=receipt(db,session,ep);obs=assess_receipt(rr,row["parts"],name,"w")
                        require(response["verified"]==obs["verified"] and rr["shot_ids"]==[] and rr["updates"]==[],"frozen intervention")
                        obs.update(scores=rr["scores"],self_activated=rr["self_activated"],events=rr["events"],core_calls=rr["core_calls"])
                        pair[mode]=obs;c=counters[mode];sp=row["split"]
                        c["verified"][sp]+=int(obs["verified"]);c["jointly_necessary"][sp]+=int(obs["jointly_necessary"])
                        for owner in obs["self_activated"]:c["self_activated"][owner]+=1
                        for owner in obs["members"]:c["members"][owner]+=1
                        c["invite_events"]+=sum(e["kind"]=="INVITE" for e in rr["events"])
                        c["peer_join_events"]+=sum(e["kind"]=="JOIN" and e["peer"] is not None for e in rr["events"])
                        c["core_calls"]+=rr["core_calls"]
                    require(pair["recall_off"]["scores"]==pair["recall_on"]["scores"] and pair["recall_off"]["self_activated"]==pair["recall_on"]["self_activated"],"matched activation state")
                    held.append({"episode":row["episode"],"split":row["split"],"arms":pair})
                require(_source(pop,session)["heads_sha256"]==head_sha,"held head state changed")
                results[kind][policy]={"arms":counters,"heads":heads,"frozen_heads_sha256":head_sha,"owned_weight_bytes":cap,
                    "identities":pop.identities}
                diagnostics[kind][policy]=held
                g.release_weights();w._kernel.release_weights()
        def complete(arm):
            return sum(arm["verified"].values())==36 and sum(arm["jointly_necessary"].values())==36
        gates={}
        for kind,rs in results.items():
            mo=rs["magnitude-v1"]["arms"];di=rs["directional-v1"]["arms"]
            gates[kind]={"magnitude_no_recall_negative":sum(mo["recall_off"]["verified"].values())==0,
                "magnitude_recall_full":complete(mo["recall_on"]),
                "magnitude_recall_invitation_causal":mo["recall_on"]["peer_join_events"]==36 and mo["recall_off"]["invite_events"]==0,
                "directional_both_full":complete(di["recall_off"]) and complete(di["recall_on"]),
                "directional_no_recall_both_self_activate":all(n==36 for n in di["recall_off"]["self_activated"].values())}
        report={"status":"COMPLETED","contract":"graph-local-participation-v1","dataset_sha256":_hash(rows),
            "diagnostics_sha256":_hash(diagnostics),"prior_excluded_structures":prior,"unique_graphs":120,"practice_episodes":24,
            "held_episodes":36,"thresholds":{"self":SELF_THRESHOLD,"invite":INVITE_THRESHOLD,"accept":ACCEPT_THRESHOLD},
            "results":results,"gates":gates,"hypotheses_supported":all(all(v.values()) for v in gates.values()),
            "scope":"supplied transport and constant impulse; existing local policies, no new training of native weights, no task-dependent routing, no autonomous competence acquisition"}
        _write(root/"diagnostics.json",diagnostics);_write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
if __name__=="__main__":main()
