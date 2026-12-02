"""Fixed real-token Q4 material roundtrip, isolated from population learning."""
import argparse
import json
import shutil
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore
from vibeweights.q4_material import stage_q4_block,load_q4_block,quantize_span
from vibeweights.execution_device import resolve_device

TEXTS=("The water is cold.","A train crosses the bridge at sunrise.",
       "If every red object is round, what follows?",
       "010011010101","Ein kleiner Test für die numerische Darstellung.",
       "A short paragraph with punctuation: one, two; three.")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--device",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();d=resolve_device(a.device);torch.set_num_threads(2)
    a.output.mkdir(parents=True,exist_ok=False)
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    from vibeweights.factory import digest
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    if digest(src/"tokenizer.json")!="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539":
        raise ContractError("Q4 tokenizer pin")
    extract(src,a.output/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    cpu=FragmentStore(a.output/"fragments",device="cpu");store=FragmentStore(a.output/"fragments",device=d)
    root=a.output/"q4";identity=stage_q4_block(cpu,0,root)
    tok=Tokenizer.from_file(str(src/"tokenizer.json"))
    tokens=[tok.encode(x,add_special_tokens=False).ids for x in TEXTS]
    e=store._load(store.manifest["embedding"])["weight"].to(d,dtype=torch.float32)
    inputs=[torch.nn.functional.embedding(torch.tensor([x],device=d),e) for x in tokens];del e
    fp=store.load_span(0,1);reference=[fp.forward(x) for x in inputs];del fp
    original=quantize_span(store.load_span(0,1));expected=[original.forward(x) for x in inputs];del original
    # Temporarily remove original block from the isolated working tree: a
    # quantized reload must not require original FP32 material.
    path=store.root/(store.manifest["blocks"][0]["sha256"]+".safetensors")
    hold=a.output/"original-block.hold";path.rename(hold)
    try:
        reloaded=load_q4_block(store,0,root,expected_sha256=identity)
        values=[reloaded.forward(x) for x in inputs]
        if not all(torch.equal(x,y) for x,y in zip(expected,values)):raise ContractError("Q4 material exact replay")
        del reloaded
        try:load_q4_block(store,0,root,expected_sha256="0"*64)
        except ContractError:pass
        else:raise ContractError("Q4 wrong identity accepted")
        # Independent copied archive for deliberate corruption, leave original intact.
        bad=a.output/"tampered";shutil.copytree(root,bad)
        with (bad/"block.safetensors").open("r+b") as f:
            f.seek(-1,2);v=f.read(1);f.seek(-1,2);f.write(bytes([v[0]^1]))
        try:load_q4_block(store,0,bad,expected_sha256=identity)
        except ContractError:pass
        else:raise ContractError("Q4 tampered material accepted")
        shutil.rmtree(bad)
    finally:hold.rename(path)
    rows=[]
    for t,ref,y in zip(tokens,reference,values):
        delta=(y-ref).double()
        rows.append({"tokens":len(t),"relative_rms_delta":float(delta.square().mean().sqrt()/ref.double().square().mean().sqrt()),
                     "max_abs_delta":float(delta.abs().max())})
    report={"status":"COMPLETED","device":str(d),"model_revision":REVISION,"artifact_sha256":identity,
            "manifest":json.loads((root/"manifest.json").read_text())["manifest"],"exact_reload":True,
            "original_block_absent_on_reload":True,"wrong_identity_rejected":True,"tamper_rejected":True,"cases":rows,
            "scope":"isolated approximate Q4 block real-token diagnostics; not population competence or GPU acceptance"}
    (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
