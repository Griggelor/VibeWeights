"""Materially copy every weight in a real pinned Qwen3 blind expert.

Technical parity and additive admission smoke, not a population-wide
competence experiment. Large material files remain on runner disk; only
the measured report and manifests are uploaded by this workflow.
"""
import argparse
import gc
import json
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_hash,_write
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind
from vibeweights.full_expert_mutation import FullExpertCore,stage_full_expert
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_selection import _source
from vibeweights.fragment_multiport import pack_ports

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();root=args.output.resolve();root.mkdir(parents=True,exist_ok=False)
    from huggingface_hub import snapshot_download
    snapshot=Path(snapshot_download(repo_id=MODEL_ID,revision=REVISION,
        allow_patterns=["config.json","model.safetensors","LICENSE"]))
    extract(snapshot,root/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    pool=BlindNativePool(FragmentStore(root/"fragments",device="cpu",max_tokens=128),separator=1)
    plan=[[0,2],[4,6]]
    stage_blind(pool,root/"parent",id="parent",count=3,plan=plan,seed=93001)
    parent=BlindFragmentCore(pool,root/"parent")
    options=dict(width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
        reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
    oracle=lambda v:(v==(1.,0.,0.),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,0.,0.)))/2))
    cases=[pack_ports([[1,2+i],[4+i,5,6],[7,8+i]]) for i in range(4)]
    db=Cooperation(root/"origin.sqlite")
    try:
        p=SocialPopulation(db,[parent],**options)
        p.run("s","genesis",[1.],cases[0],oracle,oracle_id="technical",all_active=True)
        source=_source(p,"s")
        reference=[pool.features(plan,x,3).clone() for x in cases]
        expected=[parent.contribute(x) for x in cases]
        result={"status":"COMPLETED","source":source,"plan":plan,"parent_sha256":parent.artifact_sha256,
                "variants":{},"scope":"real material Qwen3 block/embedding/readout copy, technical numeric test only"}
        for label,rate in (("clone",0.),("mutation",.05)):
            path=root/label
            m=stage_full_expert(p,"s",path,id="child",seed=93004,rate=rate)
            if m is None:raise ContractError("full real stage")
            trial=Cooperation(root/f"{label}.sqlite")
            try:
                db.db.backup(trial.db)
                q=SocialPopulation(trial,[parent],**options)
                child=FullExpertCore(path,evidence_store=trial)
                before=trial.db.execute("SELECT * FROM social_heads_v1").fetchall()
                q=q.extend("s",[child],expected_sha=_hash(q.spec))
                if trial.db.execute("SELECT * FROM social_heads_v1").fetchall()!=before:
                    raise ContractError("full real admission changed heads")
                actual=[child.pool.features(plan,x,3) for x in cases]
                rows=[{"feature_exact":torch.equal(a,b),"max_abs_delta":float((a-b).abs().max()),
                       "output_equal":child.contribute(x)==v} for a,b,x,v in zip(actual,reference,cases,expected)]
                if not all(r["feature_exact"]==(not bool(rate)) for r in rows):
                    raise ContractError("full real clone/variation parity")
                if not rate and not all(r["output_equal"] for r in rows):
                    raise ContractError("full real clone output parity")
                if child.pool.embedding.data_ptr()==pool.embedding.data_ptr() or any(
                    child.pool.blocks[i] is pool.blocks[i] or any(
                    a.data_ptr()==b.data_ptr() for a,b in zip(child.pool.blocks[i].parameters(),pool.blocks[i].parameters()))
                    for a,b in plan for i in range(a,b)):
                    raise ContractError("full real shared storage")
                held=child.contribute(cases[-1]);private_bytes=child.pool.weight_bytes()+child.adapter_bytes()
                native=child.pool.store.manifest
                disk_bytes=sum(f.stat().st_size for f in path.iterdir() if f.is_file())
                child.pool.trim([]);child.release_adapter()
                if child.pool.weight_bytes() or child.adapter_bytes():raise ContractError("full real release")
                restored=FullExpertCore(path,evidence_store=trial)
                if restored.contribute(cases[-1])!=held or not torch.equal(restored.pool.features(plan,cases[-1],3),actual[-1]):
                    raise ContractError("full real reload")
                restored.pool.trim([]);restored.release_adapter();del restored
                result["variants"][label]={"manifest_sha256":_hash(m),"native_sha256":m["native_sha256"],
                    "tensor_count":len(m["metrics"]),"elements":sum(v["elements"] for v in m["metrics"].values()),
                    "changed":sum(v["changed"] for v in m["metrics"].values()),
                    "relative_delta_min":min(v["relative_delta"] for v in m["metrics"].values()),
                    "relative_delta_max":max(v["relative_delta"] for v in m["metrics"].values()),
                    "private_parameter_bytes":private_bytes,"material_disk_bytes":disk_bytes,
                    "cases":rows,"reload_exact":True,"admission":_source(q,"s"),"parent_aliases":False}
                _write(root/f"{label}-manifest.json",{"manifest":m,"sha256":_hash(m)})
                _write(root/f"{label}-native.json",{"manifest":native,"sha256":_hash(native)})
                del child,q,actual;gc.collect()
            finally:trial.close()
        if _source(p,"s")!=source or any(not torch.equal(pool.features(plan,x,3),v) for x,v in zip(cases,reference)):
            raise ContractError("full real parent changed")
        result["parent_exact"]=True
        _write(root/"report.json",result);print(json.dumps(result,indent=2))
    finally:db.close()
    return 0

if __name__=="__main__":raise SystemExit(main())
