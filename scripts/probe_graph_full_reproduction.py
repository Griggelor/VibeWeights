"""Fresh bounded full-weight mutation retention; no posthoc selection."""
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
from vibeweights.graph_full_reproduction import stage_graph_expert
from vibeweights.reachability_weights import stage,encode_input
from vibeweights.reachability_learned_gates import stage as train,teacher_examples
from vibeweights.reachability_protocol import generate as original,decode,structural_signature,bfs_oracle,closure_oracle
from vibeweights.reachability_counterfactual import generate as cf,_draw
from vibeweights.reachability_direct_evaluation import generate as direct
from vibeweights.reachability_learning_evaluation import generate as learned
from vibeweights.reachability_baselines import relabel,score
from vibeweights.fragment_multiport import pack_ports
from vibeweights.qwen3_fragments import _hash,_write
from probe_graph_wsp_cooperation import fixtures as mixed

SEEDS=(147001,147002,147003)
SPLITS=("holdout","length_ood","structure_ood")
def require(ok,why):
    if not ok:raise ContractError(why)
@memoized_fixture
def fixtures():
    seen={r["structure"] for f in (original,cf,direct,learned) for r in f()["rows"]}
    seen.update(s for r in mixed() for s in r["structures"]);prior=len(seen);rows=[]
    for sp in SPLITS:
        rng=random.Random(int(_hash(["graph-reproduction-retention-v1",sp,147101])[:16],16));made=0
        for _ in range(20000):
            if made==24:break
            pair=_draw(rng,sp)
            if pair is None:continue
            sig=[structural_signature(*decode(p)[:2]) for p,y in pair]
            if len(set(sig))!=2 or set(sig)&seen:continue
            key=_hash(sorted(_hash(p) for p,y in pair))
            for (p,y),s in zip(pair,sig):
                require(bfs_oracle(p)==closure_oracle(p)==y,"independent labels")
                rows.append({"pair_id":key,"split":sp,"structure":s,"payload":list(p),"expected":y})
            seen.update(sig);made+=1
        require(made==24,"fresh reproduction fixtures")
    return rows,prior
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    root=parser.parse_args().output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    db=Cooperation(root/"population.sqlite");staged={}
    try:
        # Fixed source and seeds staged before new evaluation generated.
        payload=pack_ports([graph_part((3,0,2,2,0,1,1,2)),[0],[1]])
        for kind in ("direct","trained"):
            name=kind+"-parent";p=root/name
            pin=stage(p,id=name) if kind=="direct" else train(p,id=name,seed=144001,mode="trained",examples=teacher_examples())
            parent=GraphNativeCore(p,expected_sha256=pin,count=3)
            pop=SocialPopulation(db,[parent],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
                reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
            pop.run(kind,"genesis",[1.],payload,lambda v:(v==(1.,0.,0.),0.),oracle_id="genesis",all_active=True,learn=False,recall=False)
            staged[kind]={"parent":parent}
            for label,seed,rate in [("clone",SEEDS[0],0.),*((f"mutant-{s}",s,.05) for s in SEEDS)]:
                id=kind+"-"+label;path=root/id
                sha=stage_graph_expert(pop,kind,path,parent_id=name,id=id,seed=seed,rate=rate)
                c=GraphNativeCore(path,expected_sha256=sha,count=3);c.assert_live();staged[kind][label]=c
        rows,prior=fixtures();require(len(rows)==144,"fresh case count")
        p=[r["payload"] for r in rows];q=[relabel(r["payload"],seed=147101,graph_id=r["pair_id"]) for r in rows]
        require(all(closure_oracle(v)==r["expected"] for v,r in zip(q,rows)),"relabel invariant")
        x=torch.stack([encode_input(v) for v in p]);z=torch.stack([encode_input(v) for v in q]);expected=[r["expected"] for r in rows]
        report={};predictions={}
        for kind,cores in staged.items():
            report[kind]={};predictions[kind]={};parent=cores["parent"]
            for name,c in cores.items():
                a=c._kernel.forward(x);b=c._kernel.forward(z)
                preds=[int(v>.5) for v in a.tolist()];rel=[int(v>.5) for v in b.tolist()]
                if name in ("parent","clone"):require(preds==rel==expected,"exact parent/clone competence")
                if name=="clone":
                    require(torch.equal(a,parent._kernel.forward(x)) and torch.equal(b,parent._kernel.forward(z)),"exact clone scores")
                metrics=c._manifest().get("metrics",{})
                report[kind][name]={"scores":{sp:score([r for r in rows if r["split"]==sp],
                    [v for v,r in zip(preds,rows) if r["split"]==sp],[v for v,r in zip(rel,rows) if r["split"]==sp],pair_key="pair_id") for sp in SPLITS},
                    "material_sha256":c.material_sha256,"weights_sha256":c._manifest()["weights_sha256"],
                    "elements":sum(m["elements"] for m in metrics.values()),"changed":sum(m["changed"] for m in metrics.values()),
                    "relative_delta":{k:v["relative_delta"] for k,v in metrics.items()},
                    "full_retention":preds==rel==expected}
                predictions[kind][name]={"original":preds,"relabel":rel}
                c.assert_live()
        result={"status":"COMPLETED","contract":"graph-full-reproduction-retention-v1","cases":len(rows),"pairs":len(rows)//2,
            "prior_excluded_structures":prior,"dataset_sha256":_hash(rows),"prediction_sha256":_hash(predictions),"results":report,
            "scope":"fresh public bounded retention; each fixed seed reported, no promotion or new competence claim"}
        _write(root/"fixtures.json",rows);_write(root/"predictions.json",predictions);_write(root/"report.json",result);print(json.dumps(result,indent=2))
    finally:db.close()
if __name__=="__main__":main()
