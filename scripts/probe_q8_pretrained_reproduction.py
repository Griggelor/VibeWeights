"""Real pinned pretrained Qwen3 material clone/mutation; no competence claim."""
import argparse
import gc
import json
import random
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.q8_reproduction import Q8FullExpertCore,stage_q8_expert
from vibeweights.blind_fragment import BlindFragmentCore,stage_blind,FEATURE_SEGMENTS
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_selection import _source
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_buffer_budget import exact_test_budget as buffers
from vibeweights.native_work_budget import exact_test_budget as work
from vibeweights.scoped_memory import ScopedMemory
from vibeweights.factory import digest

PLAN=[[0,1],[8,9]]
SEED=137001

def require(ok,why):
    if not ok:raise ContractError(why)
def cold(core):
    core.release_adapter();core.pool.trim([]);gc.collect()
    require(core.adapter_bytes()==core.pool.weight_bytes()==0,"cold owned payload")
def file_pins(core):
    root=core.pool.store.root
    entry=core.pool.store.manifest["embedding"]
    return {"embedding":digest(root/(entry["sha256"]+".safetensors")),
            "adapter":digest(core.root/"adapter.safetensors"),
            **{str(i):digest(p/"block.safetensors") for i,(p,_,_) in core.pool._materials.items()}}
def evaluate(core,cases):
    return [(core.pool.features(core.m["plan"],p,core.output_width,core.feature_mode).clone(),core.contribute(p)) for p,_ in cases]
def exact(a,b):
    return len(a)==len(b) and all(torch.equal(x,y) and u==v for (x,u),(y,v) in zip(a,b))
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args();root=a.output.resolve();root.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);start=perf_counter();memory=ScopedMemory("cpu")
    from huggingface_hub import snapshot_download
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE"]))
    memory.measure("extract_original",lambda:extract(src,root/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16]))
    store=FragmentStore(root/"fragments",device="cpu",max_tokens=128)
    indices=[i for a,b in PLAN for i in range(a,b)]
    pins=memory.measure("stage_parent_q8",lambda:{i:(root/"q8"/str(i),stage_q8_block(store,i,root/"q8"/str(i))) for i in indices})
    (root/"original-blocks").mkdir()
    for i in indices:
        path=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")
        path.rename(root/"original-blocks"/path.name)
    pool=Q8NativePool(store,separator=1,materials=pins)
    stage_blind(pool,root/"parent",id="parent",count=3,plan=PLAN,seed=SEED,feature_mode=FEATURE_SEGMENTS)
    parent=BlindFragmentCore(pool,root/"parent")
    rng=random.Random(SEED);cases=[]
    for i in range(8):
        parts=[[rng.randrange(2) for _ in range(3+(i+j)%5)] for j in range(3)]
        cases.append((pack_ports(parts),tuple(float(2*(sum(p)%2)-1) for p in parts)))
    db=Cooperation(root/"population.sqlite")
    try:
        p=SocialPopulation(db,[parent],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        def oracle(value):
            expected=cases[0][1]
            return value==expected,max(-1.,1.-sum(abs(x-y) for x,y in zip(value,expected))/3)
        p.run("s","init",[1.],cases[0][0],oracle,oracle_id="parity",all_active=True,learn=False)
        original=memory.measure("parent_reference",lambda:evaluate(parent,cases))
        original_pins=file_pins(parent);parent_identity=parent.artifact_sha256
        source=_source(p,"s");cold(parent)
        clone_m=memory.measure("stage_full_clone",lambda:stage_q8_expert(p,"s",root/"clone",id="clone",seed=SEED,rate=0.))
        cold(parent)
        mutant_m=memory.measure("stage_full_mutation",lambda:stage_q8_expert(p,"s",root/"mutant",id="mutant",seed=SEED))
        cold(parent)
        require(_source(p,"s")==source and file_pins(parent)==original_pins and parent.artifact_sha256==parent_identity,"parent material/history changed")
        clone=Q8FullExpertCore(root/"clone",evidence_store=db)
        mutant=Q8FullExpertCore(root/"mutant",evidence_store=db)
        c=memory.measure("clone_cold_execution",lambda:evaluate(clone,cases))
        require(exact(original,c),"pretrained clone exact feature/output equality")
        require(all(file_pins(clone)[str(i)]==original_pins[str(i)] for i in indices)
                and all(v["relative_delta"]==0 and v["changed"]==0 for v in clone_m["metrics"].values()),"clone packed/value equality")
        cold(clone)
        m=memory.measure("mutant_cold_execution",lambda:evaluate(mutant,cases))
        require(all(not torch.equal(x,y) for (x,_),(y,_) in zip(original,m)),"pretrained mutated features")
        require(set(clone_m["metrics"])==set(mutant_m["metrics"]) and all(v["changed"]>0 for v in mutant_m["metrics"].values()),"complete logical tensor mutation")
        # No competence inference from changed outputs: blind seeded readout.
        require(exact(original,memory.measure("parent_recheck",lambda:evaluate(parent,cases))),"parent changed after reproduction")
        cold(parent);cold(mutant)
        heads=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        p=p.extend("s",[mutant],expected_sha=_hash(p.spec))
        require(db.db.execute("SELECT * FROM social_heads_v1").fetchall()==heads,"child inherited heads")
        cap=plan_native_resources(p,"s")["devices"]["cpu"]["required_bytes"]
        memory.measure("managed_prepare",lambda:prepare_native_resources(p,"s",budgets={"cpu":cap}))
        payload=cases[0][0];owners=sorted(p.cores)
        receipt=p.run("s","after",[1.],payload,oracle,oracle_id="parity",all_active=True,learn=False,
                      native_work_budget=work(p,payload,owners),native_buffer_budget=buffers(p,payload,owners))
        require(set(receipt["contributions"])==set(owners),"managed child invocation")
        cold(parent);cold(mutant)
        # Entire parent load path unavailable, including original embedding and packed files.
        store.root.rename(root/"hidden-parent-store")
        (root/"q8").rename(root/"hidden-parent-q8")
        (root/"parent").rename(root/"hidden-parent-adapter")
        reloaded=Q8FullExpertCore(root/"mutant",evidence_store=db)
        require(exact(m,memory.measure("independent_child_reload",lambda:evaluate(reloaded,cases))),"original-free child exact reload")
        cold(reloaded)
        metrics=mutant_m["metrics"]
        report={"status":"COMPLETED","source":store.manifest["source"],"plan":PLAN,"cases":len(cases),
            "clone_exact":True,"clone_packed_bytes_exact":True,"parent_unchanged":True,
            "all_logical_tensors_changed":True,"logical_tensor_count":len(metrics),
            "logical_elements":sum(v["elements"] for v in metrics.values()),
            "changed_elements":sum(v["changed"] for v in metrics.values()),
            "max_requantization_error":max(v["quantization_error"] for v in metrics.values()),
            "min_realized_delta":min(v["relative_delta"] for v in metrics.values()),
            "max_realized_delta":max(v["relative_delta"] for v in metrics.values()),
            "changed_feature_cases":len(cases),"changed_contribution_cases":sum(x[1]!=y[1] for x,y in zip(original,m)),
            "independent_exact_reload":True,"additive_neutral_admission":True,"managed_weight_bytes":cap,
            "budgeted_child_execution":True,"verified":receipt["verified"],"clone_manifest_sha256":_hash(clone_m),
            "mutant_manifest_sha256":_hash(mutant_m),"memory":memory.report(),"elapsed_seconds":perf_counter()-start,
            "scope":"pretrained material reproduction, not learned competence or physical UMA cap"}
        _write(root/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("source","memory")},indent=2))
        print(json.dumps({"memory_phases":[{"name":v["name"],"seconds":v["elapsed_seconds"],
               "lifetime_peak_rss_bytes":v["host_after"]["process_lifetime_peak_resident_bytes"]} for v in report["memory"]["phases"]]},indent=2))
    finally:db.close()
if __name__=="__main__":main()
