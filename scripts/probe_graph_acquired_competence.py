"""Fresh teacher-labeled acquisition and teacher-free retained competence."""
import argparse
from vibeweights.fixture_memo import memoized_fixture, fixture_cache
import json
import random
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_protocol import decode,encode,bfs_distances,closure_oracle,structural_signature
from vibeweights.reachability_counterfactual import _draw
from vibeweights.reachability_baselines import relabel,score
from vibeweights.reachability_weights import encode_input
from vibeweights.reachability_learned_gates import stage as parent_stage,LearnedReachability,teacher_examples
from vibeweights.graph_acquired_competence import stage,AcquiredGraph,SEEDS,MODES
from probe_graph_wsp_stitch import fixtures as stitch,original_data,cf_data,direct_data,learning_data,mixed,reproduced,participation,selective
from probe_graph_rare_needed_peer import fresh_fixtures as rare
from probe_graph_two_cycle_evolution import fixtures as evolution
from probe_graph_stratified_replay import fresh_fixtures as stratified

SPLITS=("practice","holdout","length_ood","structure_ood")
SEED=159101
def require(ok,why):
    if not ok:raise ContractError(why)
def label(p):
    n,e,s,t=decode(p);k=len(bfs_distances(n,e,s))
    alt=1+sum(closure_oracle(encode(n,e,s,i)) for i in range(n) if i!=s)
    require(k==alt,"independent majority oracle")
    return int(2*k>n),k

@memoized_fixture
def historical_structures():
    seen={r["structure"] for f in (original_data,cf_data,direct_data,learning_data) for r in f()["rows"]}
    seen.update(s for row in mixed() for s in row["structures"])
    seen.update(r["structure"] for r in reproduced()[0])
    seen.update(s for row in participation()[0] for s in row["structures"])
    old,_=selective()
    new,_=selective(seed=150001,exclude_structures={s for r in old for s in r["structures"]},
        exclude_parity={tuple(p) for r in old for p in r["parts"] if all(v in (0,1) for v in p)})
    seen.update(s for rows in (old,new,rare()[0],evolution()[0],stratified()[0]) for row in rows for s in row["structures"])
    seen.update(r["structure"] for r in stitch()[0])
    return frozenset(seen)

@memoized_fixture
def fixtures(*,seed=SEED,exclude_structures=(),pairs_per_split=24,packed=False):
    seen=set(historical_structures());seen.update(exclude_structures);prior=len(seen);rows=[]
    for sp in SPLITS:
        rng=random.Random(int(_hash([seed,sp])[:16],16));made=0
        # Balanced boundary pairs: below/at half vs immediately above half,
        # same graph size, source/target/degrees and exactly one edge swap.
        for _ in range(60000):
            if made==pairs_per_split:break
            pair=_draw(rng,"holdout" if sp=="practice" else sp)
            if pair is None:continue
            if packed and (any(len(p)>62 for p,_ in pair) or sum(len(p)+2 for p,_ in pair)+8>128):continue
            n=decode(pair[0][0])[0]
            # Fast screening only; independently verify every admitted row.
            counts=[len(bfs_distances(*decode(p)[:3])) for p,_ in pair]
            if set(counts)!={n//2,n//2+1}:continue
            sig=[structural_signature(*decode(p)[:2]) for p,_ in pair]
            if len(set(sig))!=2 or set(sig)&seen:continue
            y=[label(p) for p,_ in pair]
            require([k for _,k in y]==counts,"majority screen/oracle agreement")
            key=_hash(sorted(_hash(p) for p,_ in pair));seen.update(sig)
            for (p,reach),s,(majority,k) in zip(pair,sig,y):
                rows.append({"split":sp,"structure":s,"pair_id":key,"payload":list(p),"expected":majority,
                    "reachability":reach,"reachable_count":k})
            made+=1
        require(made==pairs_per_split,"majority boundary fixture exhaustion")
    require(len(rows)==8*pairs_per_split,"majority case count");return rows,prior

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--phase",choices=("train","evaluate"),required=True);a=parser.parse_args()
    root=a.output.resolve();torch.set_num_threads(2)
    if a.phase=="train":
        root.mkdir(parents=True,exist_ok=False)
        with fixture_cache():
            rows,prior=fixtures()
        practice=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]!="practice"]
        teacher={"rows":practice};_write(root/"teacher.json",teacher);_write(root/"held.json",held)
        p=parent_stage(root/"parent",id="parent",seed=144001,mode="trained",examples=teacher_examples())
        parent=LearnedReachability(root/"parent",expected_sha256=p)
        x=torch.stack([encode_input(r["payload"]) for r in practice]);y=[r["expected"] for r in practice]
        pins={}
        for seed in SEEDS:
            for mode in MODES:
                name=f"{mode}-{seed}"
                pins[name]=stage(root/name,parent,id=name,seed=seed,mode=mode,teacher_x=x,teacher_y=y,teacher_sha256=_hash(teacher))
        parent.assert_live()
        _write(root/"stage.json",{"parent":p,"pins":pins,"prior_excluded_structures":prior,"teacher_sha256":_hash(teacher),"held_sha256":_hash(held)})
        return
    require(not (root/"teacher.json").exists() and not (root/"parent").exists(),"teacher/parent material must be outside inference root")
    staged=json.loads((root/"stage.json").read_text());rows=json.loads((root/"held.json").read_text())
    require(len(rows)==144 and _hash(rows)==staged["held_sha256"],"held pin")
    x=torch.stack([encode_input(r["payload"]) for r in rows])
    q=torch.stack([encode_input(relabel(r["payload"],seed=SEED,graph_id=r["pair_id"])) for r in rows])
    reach=[r["reachability"] for r in rows];expected=[r["expected"] for r in rows]
    predictions={};results={};gates={}
    for name,pin in staged["pins"].items():
        c=AcquiredGraph(root/name,expected_sha256=pin);c.assert_live()
        pred=c.predict(x,task="majority");rel=c.predict(q,task="majority")
        old=c.predict(x);old_rel=c.predict(q);short=c.predict(x,task="majority",steps=1)
        require(old==old_rel==reach,"old competence retention")
        results[name]={"majority":score(rows,pred,rel,pair_key="pair_id"),"old_retention":sum(a==b for a,b in zip(old,reach)),
            "one_step_correct":sum(a==b for a,b in zip(short,expected)),"weight_bytes":c.m["weight_bytes"],
            "learned_coefficients":{k:v.tolist() for k,v in c.t.items() if k.startswith("majority.")}}
        predictions[name]={"majority":pred,"relabel":rel,"old":old,"one_step":short};c.assert_live()
    for seed in SEEDS:
        t=results[f"trained-{seed}"];i=results[f"initial-{seed}"];s=results[f"shuffled-{seed}"]
        gates[str(seed)]={"new_exact":t["majority"]["correct"]==t["majority"]["relabel_correct"]==144,
            "old_exact":t["old_retention"]==144,"above_initial":t["majority"]["correct"]>i["majority"]["correct"],
            "above_wrong_teacher":t["majority"]["correct"]>s["majority"]["correct"],"recurrence_needed":t["one_step_correct"]<144}
    report={"status":"COMPLETED","contract":"graph-acquired-competence-experiment-v1","held_cases":144,
        "teacher_cases":48,"prior_excluded_structures":staged["prior_excluded_structures"],"teacher_sha256":staged["teacher_sha256"],
        "dataset_sha256":_hash(rows),"prediction_sha256":_hash(predictions),"results":results,"gates":gates,
        "acquisition_pass":all(all(v.values()) for v in gates.values()),"teacher_and_parent_files_absent":True,
        "scope":"supplied permutation invariant count feature topology, 3 learned coefficients, independent full material, no general learning or automatic admission claim"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))
if __name__=="__main__":main()
