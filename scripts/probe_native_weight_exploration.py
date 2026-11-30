"""Real pinned Qwen3 CPU block, same native input and architecture."""
import argparse
import json
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,_write
from vibeweights.blind_fragment import BlindNativePool
from vibeweights.native_weight_exploration import NativeBlockVariant,restore_native_variant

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
    cases=[torch.randn(1,n,pool.store.config.hidden_size,generator=torch.Generator().manual_seed(91000+n))
           for n in (1,5,17,31)]
    def original(x):return pool._span(4,6).forward(pool._span(0,2).forward(x))
    expected=[original(x) for x in cases];old={k:id(v) for k,v in pool.blocks.items()}
    clone=NativeBlockVariant(pool,plan,seed=91004,rate=0.)
    variant=NativeBlockVariant(pool,plan,seed=91004)
    if clone.index!=variant.index or clone.private_bytes()!=0:raise ContractError("native matched block")
    y=[variant.forward(x) for x in cases]
    rows=[{"tokens":x.shape[1],"clone_exact":torch.equal(clone.forward(x),b),
           "parent_exact":torch.equal(original(x),b),"changed":not torch.equal(a,b),
           "max_abs_delta":float((a-b).abs().max())} for x,a,b in zip(cases,y,expected)]
    if not all(r["clone_exact"] and r["parent_exact"] and r["changed"] for r in rows):
        raise ContractError("native mutation numeric evidence")
    if any(id(pool.blocks[k])!=v for k,v in old.items()):raise ContractError("native shared objects changed")
    recipe=variant.recipe;sha=variant.recipe_sha256;sharing=variant.sharing_report()
    _write(root/"recipe.json",{"recipe":recipe,"sha256":sha})
    variant.close()
    if variant.private_bytes():raise ContractError("native private reference not released")
    restored=restore_native_variant(pool,recipe,expected_sha256=sha)
    if not all(torch.equal(restored.forward(x),a) for x,a in zip(cases,y)):
        raise ContractError("native mutation restore parity")
    restored.close();clone.close()
    result={"status":"COMPLETED","recipe_sha256":sha,"recipe":recipe,"cases":rows,
        "sharing":sharing,"restore_exact":True,"private_released":True,
        "scope":"actual pinned Qwen3 native decoder weights and numeric inputs; no semantic competence, no physical GPU"}
    _write(root/"report.json",result);print(json.dumps(result,indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
