"""Fresh formal composition: latent reachability -> published parity weights."""
import argparse
from vibeweights.fixture_memo import memoized_fixture
import json
import random
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_weights import stage,ReachabilityWeights,encode_input
from vibeweights.reachability_learned_gates import stage as train,LearnedReachability,teacher_examples
from vibeweights.reachability_protocol import decode,encode,bfs_distances,closure_oracle,structural_signature
from vibeweights.reachability_counterfactual import _draw
from vibeweights.reachability_baselines import relabel
from vibeweights.looped_wsp import LoopedParityCore
from vibeweights.graph_wsp_stitch import stage as bridge_stage,Stitch,MODES
from probe_graph_selective_participation import fixtures as selective
from probe_graph_local_participation import fixtures as participation
from probe_graph_full_reproduction import fixtures as reproduced
from probe_graph_wsp_cooperation import fixtures as mixed,original_data,cf_data,direct_data,learning_data

SEED=152001
SPLITS=("holdout","length_ood","structure_ood")
def require(ok,why):
    if not ok:raise ContractError(why)
def label(payload):
    n,e,s,t=decode(payload)
    reachable=bfs_distances(n,e,s)
    bits=[int(i in reachable) for i in range(n)]
    check=[int(i==s or closure_oracle(encode(n,e,s,i))) for i in range(n)]
    require(bits==check,"independent reachability state oracles")
    return bits,sum(bits)%2
@memoized_fixture
def fixtures():
    seen={r["structure"] for f in (original_data,cf_data,direct_data,learning_data) for r in f()["rows"]}
    seen.update(s for row in mixed() for s in row["structures"])
    seen.update(r["structure"] for r in reproduced()[0])
    seen.update(s for row in participation()[0] for s in row["structures"])
    old,_=selective()
    new,_=selective(seed=150001,exclude_structures={s for r in old for s in r["structures"]},
        exclude_parity={tuple(p) for r in old for p in r["parts"] if all(v in (0,1) for v in p)})
    seen.update(s for rows in (old,new) for row in rows for s in row["structures"]);prior=len(seen)
    rows=[]
    for sp in SPLITS:
        rng=random.Random(int(_hash([SEED,sp])[:16],16));counts={(parity,odd):0 for parity in (0,1) for odd in (0,1)}
        for _ in range(30000):
            if all(v==12 for v in counts.values()):break
            pair=_draw(rng,sp)
            if pair is None:continue
            for p,_ in pair:
                n,e,s,t=decode(p);sig=structural_signature(n,e)
                if sig in seen:continue
                bits,y=label(p);key=(y,n%2)
                if counts[key]==12:continue
                counts[key]+=1;seen.add(sig)
                rows.append({"split":sp,"structure":sig,"payload":list(p),"expected_state":bits,"expected":y})
        require(all(v==12 for v in counts.values()),"balanced stitch fixtures")
    require(len(rows)==144,"stitch cases")
    return rows,prior
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--wsp-source",type=Path,required=True);a=parser.parse_args()
    root=a.output.resolve();root.mkdir(parents=True,exist_ok=False);torch.set_num_threads(2)
    d=ReachabilityWeights(root/"direct",expected_sha256=stage(root/"direct",id="direct"))
    t=LearnedReachability(root/"trained",expected_sha256=train(root/"trained",id="trained",seed=144001,mode="trained",examples=teacher_examples()))
    receiver=LoopedParityCore(a.wsp_source,device="cpu")
    # Freeze all 4 bridge arms before generating any graph data.
    pins={m:bridge_stage(root/m,receiver,m) for m in MODES}
    bridges={m:Stitch(root/m,expected_sha256=p,receiver=receiver) for m,p in pins.items()}
    rows,prior=fixtures();_write(root/"fixtures.json",rows)
    predictions={};results={};source_checks={};work={"receiver_block_calls":0,"receiver_attention_pairs":0}
    for kind,core in (("direct",d),("trained",t)):
        names=(*MODES,"one_step","zero_source","zero_receiver_loops","oracle_tokens")
        records={name:[] for name in names}
        for row in rows:
            p=row["payload"];q=relabel(p,seed=SEED,graph_id=row["structure"])
            pair={name:[] for name in names}
            for payload in (p,q):
                n,*_=decode(payload);bits,y=label(payload);require(y==row["expected"],"permutation parity")
                x=encode_input(payload).unsqueeze(0)
                state=core.forward(x,return_state=True)[0,:n];short=core.forward(x,steps=1,return_state=True)[0,:n]
                require(state.tolist()==bits,"native latent state exact")
                reference=receiver.forward([2,*bits]);require(reference["id"]==y,"oracle token receiver reference")
                pair["oracle_tokens"].append(reference["id"])
                for name in names[:-1]:
                    b=bridges[name] if name in MODES else bridges["paired"]
                    src=short if name=="one_step" else torch.zeros_like(state) if name=="zero_source" else state
                    activation=b.forward(src)
                    result=receiver.forward_embeddings(activation,loops=0 if name=="zero_receiver_loops" else None)
                    if name=="paired":
                        require(result["id"]==reference["id"] and (result["logits"]==reference["logits"]).all(),"activation stitch exact reference logits")
                        work["receiver_block_calls"]+=result["block_calls"];work["receiver_attention_pairs"]+=result["attention_pairs"]
                    pair[name].append(result["id"])
            for name in names:records[name].append(pair[name])
        results[kind]={};predictions[kind]=records
        for name,values in records.items():
            results[kind][name]={}
            for sp in SPLITS:
                idx=[i for i,row in enumerate(rows) if row["split"]==sp]
                results[kind][name][sp]={"cases":len(idx),"original_correct":sum(values[i][0]==rows[i]["expected"] for i in idx),
                    "relabel_correct":sum(values[i][1]==rows[i]["expected"] for i in idx),
                    "both_correct":sum(values[i]==[rows[i]["expected"]]*2 for i in idx)}
        source_checks[kind]=True;core.assert_live()
    for b in bridges.values():b.assert_live()
    receiver.assert_live()
    # Gate scientific success explicitly; control failures are retained.
    gates={}
    for kind,record in predictions.items():
        target=[[r["expected"]]*2 for r in rows]
        gates[kind]={"paired_exact":record["paired"]==target,"one_step_not_exact":record["one_step"]!=target,
            "zero_source_not_exact":record["zero_source"]!=target,"zero_receiver_not_exact":record["zero_receiver_loops"]!=target,
            "swapped_odd_fails":all(v==[1-r["expected"]]*2 for r,v in zip(rows,record["swapped"]) if decode(r["payload"])[0]%2),
            "swapped_even_retains":all(v==[r["expected"]]*2 for r,v in zip(rows,record["swapped"]) if not decode(r["payload"])[0]%2),
            "zero_bridge_not_exact":record["zero"]!=target}
    report={"status":"COMPLETED","contract":"graph-wsp-latent-stitch-experiment-v1","cases":144,"prior_excluded_structures":prior,
        "anchor_count":2,"bridge_parameters":12,"graph_training_examples":0,"pins":pins,"dataset_sha256":_hash(rows),
        "prediction_sha256":_hash(predictions),"results":results,"source_checks":source_checks,"gates":gates,
        "stitch_pass":all(all(v.values()) for v in gates.values()),"workload":work,
        "scope":"supplied scalar-state semantics and two embedding anchors; activation-level functional composition, not general latent transfer"}
    _write(root/"predictions.json",predictions);_write(root/"report.json",report);print(json.dumps(report,indent=2))
if __name__=="__main__":main()
