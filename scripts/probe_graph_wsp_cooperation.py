"""Bounded mixed graph/parity competence: actual recurrent weights and journal.

One fixed shared transport, distinct compatible port content, no learned
semantic translation. All-active evidence before local head practice, then
frozen natural selection and separate-process cold restart. No Qwen claim.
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
from vibeweights.reachability_weights import stage
from vibeweights.reachability_learned_gates import stage as train,teacher_examples
from vibeweights.reachability_protocol import decode,closure_oracle,bfs_oracle,encode,structural_signature
from vibeweights.reachability_learning_evaluation import generate as learning_data
from vibeweights.reachability_direct_evaluation import generate as direct_data
from vibeweights.reachability_counterfactual import generate as cf_data,_draw
from vibeweights.reachability_protocol import generate as original_data
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.looped_wsp_social import LoopedPortCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources
from vibeweights.native_work_budget import exact_test_budget as work
from vibeweights.native_buffer_budget import exact_test_budget as buffers
from vibeweights.native_application import NativeApplication
from vibeweights.native_material_registry import save_registered_checkpoint,restore_registered_checkpoint
from vibeweights.social_selection import _source
from vibeweights.qwen3_fragments import _hash,_write

SEED=146001
TRANSPORT=_hash({"contract":"mixed-graph-parity-numeric-v1","graph_tag":13,"parity_alphabet":[0,1]})
VERIFIER=_hash({"contract":"independent-graph-closure-and-parity-v1","transport":TRANSPORT})
SPLITS={"practice":24,"holdout":12,"length_ood":12,"structure_ood":12}

def require(ok,why):
    if not ok:raise ContractError(why)
@memoized_fixture
def fixtures():
    seen={r["structure"] for f in (original_data,cf_data,direct_data,learning_data) for r in f()["rows"]}
    rng=random.Random(SEED);rows=[]
    for split,count in SPLITS.items():
        made=0
        for _ in range(20000):
            if made==count:break
            pair=_draw(rng,"holdout" if split=="practice" else split)
            if pair is None:continue
            sig=[structural_signature(*decode(p)[:2]) for p,y in pair]
            if len(set(sig))!=2 or set(sig)&seen or any(len(p)>62 for p,y in pair):continue
            bits=[rng.randrange(2) for _ in range(4+made%5)]
            # Keep both degree-matched graphs and one parity task in a single
            # episode. Rotate ports without communicating a preferred port.
            parts=[list(graph_part(p)) for p,y in pair]+[bits]
            shift=made%3;parts=parts[shift:]+parts[:shift]
            if sum(len(p)+1 for p in parts)>128:continue
            seen.update(sig);rows.append({"split":split,"episode":f"{split}-{made:03d}","parts":parts,
                                          "expected":list(expected(parts)),"structures":sig})
            made+=1
        require(made==count,"mixed fixture generation exhausted")
    return rows

def expected(parts):
    out=[]
    for p in parts:
        if p[0]==13:
            y=closure_oracle(p[1:]);require(y==bfs_oracle(p[1:]),"independent graph oracles")
        else:
            require(all(v in (0,1) for v in p),"parity transport");y=sum(p)%2
        out.append(2.*y-1.)
    return tuple(out)

class Verifier:
    def __init__(self):self.target=None;self.calls=0
    def set(self,parts):self.target=expected(parts)
    def __call__(self,v):
        self.calls+=1
        return v==self.target,sum(x==y for x,y in zip(v,self.target))/3

def receipt(db,session,ep):
    raw,sha=db.db.execute("SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?",(session,ep)).fetchone()
    r=json.loads(raw);require(_hash(r)==sha,"mixed receipt pin");return r

def aggregate_budgets(pop,rows):
    owners=sorted(pop.cores);w=None;b=None
    for row in rows:
        p=pack_ports(row["parts"]);wi=work(pop,p,owners);bi=buffers(pop,p,owners)
        if w is None:w=wi;b=bi;continue
        require(w["contract"]==wi["contract"] and b["contract"]==bi["contract"],"mixed budget version")
        w["core_calls"]=max(w["core_calls"],wi["core_calls"]);w["readout_macs"]=max(w["readout_macs"],wi["readout_macs"])
        for src,counts in wi["native"].items():
            caps=w["native"].setdefault(src,dict.fromkeys(counts,0))
            for k,v in counts.items():caps[k]=max(caps[k],v)
        for d,counts in bi["devices"].items():
            caps=b["devices"].setdefault(d,dict.fromkeys(counts,0))
            for k,v in counts.items():caps[k]=max(caps[k],v)
    return w,b

def assess_receipt(r,parts,graph_id,parity_id):
    target=expected(parts)
    verified=r["verified"] and tuple(r["released"])==target
    g=r["contributions"].get(graph_id,[0.]*3);w=r["contributions"].get(parity_id,[0.]*3)
    compatible=all((g[i],w[i])==((target[i],0.) if p[0]==13 else (0.,target[i])) for i,p in enumerate(parts))
    joint=verified and compatible and set(r["contributions"])=={graph_id,parity_id} and all(v>0 for v in r["marginal"].values())
    return {"verified":bool(verified),"jointly_necessary":bool(joint),"members":r["members"],"contributions":r["contributions"],"marginal":r["marginal"]}

def verify_receipt(r,parts,graph_id,parity_id):
    target=expected(parts)
    require(r["verified"] and tuple(r["released"])==target,"mixed verified release")
    require(set(r["contributions"])=={graph_id,parity_id},"mixed both actual contributors")
    for i,p in enumerate(parts):
        g=r["contributions"][graph_id][i];w=r["contributions"][parity_id][i]
        require((g,w)==((target[i],0.) if p[0]==13 else (0.,target[i])),"mixed native contributions")
    require(all(v>0 for v in r["marginal"].values()),"both locally necessary")
    require(not r["isolated_activation"]["solo"][graph_id]["verified"] and not r["isolated_activation"]["solo"][parity_id]["verified"],"no single solver")

def save(root,wsp):
    root.mkdir(parents=True,exist_ok=False);rows=fixtures()
    require(len(rows)==60 and len({s for row in rows for s in row["structures"]})==120,"mixed independent fixtures")
    _write(root/"fixtures.json",rows)
    db=Cooperation(root/"population.sqlite")
    info={"contract":"graph-wsp-restart-v1","dataset_sha256":_hash(rows),"transport":TRANSPORT,"verifier":VERIFIER,"arms":{}}
    try:
        # Distinct populations, matched episodes, DIRECT vs learned. No shared
        # social history; no teacher used after materialization.
        for mode in ("direct","trained"):
            name=f"g-{mode}";material=root/name
            pin=stage(material,id=name) if mode=="direct" else train(material,id=name,seed=144001,mode="trained",examples=teacher_examples())
            g=GraphNativeCore(material,expected_sha256=pin,count=3)
            w=LoopedPortCore("w",LoopedParityCore(wsp,device="cpu"),count=3,alphabet=(0,1),transport_sha256=TRANSPORT)
            pop=SocialPopulation(db,[g,w],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256=TRANSPORT,
                reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
            verifier=Verifier();first=rows[0];verifier.set(first["parts"])
            r=pop.run(mode,"genesis",[1.],pack_ports(first["parts"]),verifier,oracle_id="mixed",all_active=True,learn=False,recall=False)
            verify_receipt(r,first["parts"],name,"w")
            caps=plan_native_resources(pop,mode)["devices"]["cpu"]["required_bytes"];wb,bb=aggregate_budgets(pop,rows)
            app=NativeApplication(pop,mode,oracle=verifier,oracle_id="mixed",weight_budgets={"cpu":caps},work_budget=wb,buffer_budget=bb,diagnostic_all_active=False)
            app.prepare()
            # Explicit matched exposure; only local social heads learn.
            for row in rows[:SPLITS["practice"]]:
                verifier.set(row["parts"])
                r=pop.run(mode,row["episode"],[1.],pack_ports(row["parts"]),verifier,oracle_id="mixed",all_active=True,
                    learn=True,recall=False,native_work_budget=wb,native_buffer_budget=bb)
                verify_receipt(r,row["parts"],name,"w")
            frozen=_source(pop,mode)["heads_sha256"];counts={sp:0 for sp in SPLITS if sp!="practice"}
            jointly=dict(counts);forced=dict(counts);held=[]
            last=None
            for row in rows[SPLITS["practice"]:]:
                verifier.set(row["parts"])
                response=app.run(row["episode"],[1.],row["parts"],learn=False,recall=False)
                r=receipt(db,mode,row["episode"]);obs=assess_receipt(r,row["parts"],name,"w")
                counts[row["split"]]+=int(obs["verified"]);jointly[row["split"]]+=int(obs["jointly_necessary"])
                # Frozen forced counterpart distinguishes native competence
                # from local participation failure; not a rescue of the gate.
                control=pop.run(mode,"forced-"+row["episode"],[1.],pack_ports(row["parts"]),verifier,oracle_id="mixed",all_active=True,
                    learn=False,recall=False,native_work_budget=wb,native_buffer_budget=bb)
                verify_receipt(control,row["parts"],name,"w");forced[row["split"]]+=1
                held.append({"episode":row["episode"],"split":row["split"],"natural":obs,"forced":assess_receipt(control,row["parts"],name,"w")})
                last=response
            require(_source(pop,mode)["heads_sha256"]==frozen,"held heads changed")
            registry=save_registered_checkpoint(app,material_root=root.parent,verifier_sha256=VERIFIER)
            info["arms"][mode]={"registry":registry,"response":last,"source":_source(pop,mode),"counts":counts,"jointly":jointly,"forced":forced,"held":held,
                "owned_weight_bytes":caps,"identities":pop.identities,"graph_material":pin,"verifier_calls":verifier.calls,
                "receipt":receipt(db,mode,rows[-1]["episode"])}
            g.release_weights();w._kernel.release_weights()
        _write(root/"registry.json",info)
        print(json.dumps({k:{x:y for x,y in v.items() if x!="receipt"} for k,v in info["arms"].items()},indent=2))
    finally:db.close()

def restore(root):
    rows=json.loads((root/"fixtures.json").read_text());info=json.loads((root/"registry.json").read_text())
    require(info["dataset_sha256"]==_hash(rows) and rows==fixtures(),"mixed fixture pin")
    db=Cooperation(root/"population.sqlite");results={}
    try:
        for mode,saved in info["arms"].items():
            v=Verifier();v.set(rows[-1]["parts"])
            app=restore_registered_checkpoint(db,mode,saved["registry"],material_root=root.parent,oracle=v,oracle_id="mixed",verifier_sha256=VERIFIER)
            require(app.population.identities==saved["identities"] and app._resource_plan()["devices"]["cpu"]["resident_bytes"]==0,"mixed cold identity")
            require(_source(app.population,mode)==saved["source"],"mixed restored journal")
            app.prepare()
            replay=app.run(rows[-1]["episode"],[1.],rows[-1]["parts"],learn=False,recall=False)
            require(replay["historical"] and replay["receipt_sha256"]==saved["response"]["receipt_sha256"] and v.calls==0,"mixed historical replay")
            # Deliberate same input fresh episode, not another independent holdout.
            new=app.run("restart-fresh",[1.],rows[-1]["parts"],learn=False,recall=False)
            r=receipt(db,mode,"restart-fresh")
            require(new["verified"]==saved["response"]["verified"] and r["contributions"]==saved["receipt"]["contributions"] and v.calls>0,"mixed fresh restart")
            results[mode]={"held_verified":saved["counts"],"held_jointly_necessary":saved["jointly"],"forced_verified":saved["forced"],"owned_weight_bytes":saved["owned_weight_bytes"],
                "registry":saved["registry"],"exact_historical_replay":True,"fresh_same_input_verified":new["verified"],"fresh_same_input_matches":True,"new_verifier_calls":v.calls}
        report={"status":"COMPLETED","mixed_reference_pass":all(sum(r["held_verified"].values())==36 and sum(r["held_jointly_necessary"].values())==36 for r in results.values()),"dataset_sha256":info["dataset_sha256"],"practice_episodes":24,"held_episodes":36,
            "unique_graphs":120,"results":results,"scope":"explicit transport complementarity and local head practice; not semantic latent transfer or autonomous acquisition"}
        _write(root/"report.json",report);print(json.dumps(report,indent=2))
    finally:db.close()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--phase",choices=("save","restore"),required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--wsp-source",type=Path)
    a=p.parse_args();torch.set_num_threads(2)
    if a.phase=="save":require(a.wsp_source is not None,"WSP source");save(a.output.resolve(),a.wsp_source.resolve())
    else:restore(a.output.resolve())
if __name__=="__main__":main()
