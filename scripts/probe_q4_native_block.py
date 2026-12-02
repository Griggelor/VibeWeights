"""One real Qwen decoder block, fixed hidden-input diagnostics, no admission."""
import argparse
import json
from pathlib import Path
from time import perf_counter
import torch
from vibeweights.abi import ContractError
from vibeweights.execution_device import resolve_device
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore
from vibeweights.q4_linear import Q4Linear,GROUP,TILE

def timed(fn,device):
    if device.type=="cuda":torch.cuda.synchronize(device)
    start=perf_counter();value=fn()
    if device.type=="cuda":torch.cuda.synchronize(device)
    return value,perf_counter()-start

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();d=resolve_device(a.device);torch.set_num_threads(2)
    a.output.mkdir(parents=True,exist_ok=False)
    from huggingface_hub import snapshot_download
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE"]))
    extract(src,a.output/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(a.output/"fragments",device=d,max_tokens=128)
    span=store.load_span(0,1);layer=span.layers[0]
    rng=torch.Generator().manual_seed(122002)
    inputs=[torch.randn((1,n,store.config.hidden_size),generator=rng).to(d) for n in (1,5,17,31)]
    original_bytes=sum(t.numel()*t.element_size() for t in layer.parameters())
    original=[timed(lambda:span.forward(x),d) for x in inputs]
    rows=[]
    for name,module in list(layer.named_modules()):
        if type(module) is not torch.nn.Linear:continue
        parent,_,key=name.rpartition(".")
        target=layer.get_submodule(parent) if parent else layer
        q=Q4Linear.from_linear(module,device=d)
        # Verify fixed quantizer's per-group reconstruction error on original weights.
        w=module.weight.detach().cpu();err=0.
        for start in range(0,q.out_features,TILE):
            end=min(start+TILE,q.out_features)
            a0=q.tile_weight(start,end).cpu();delta=(a0-w[start:end]).abs()
            scale=q.scales[start:end].cpu().repeat_interleave(GROUP,dim=1)
            if not (delta<=scale*.5+1e-6).all():raise ContractError("Q4 reconstruction error bound")
            err=max(err,float(delta.max()))
        rows.append({"module":name,"shape":list(w.shape),"original_bytes":sum(t.numel()*t.element_size() for t in module.parameters()),
                     "packed_payload_bytes":q.payload_bytes(),"max_abs_weight_error":err})
        setattr(target,key,q)
    del module,w,q,a0,delta,scale
    if len(rows)!=7 or any(type(m) is torch.nn.Linear for m in layer.modules()):raise ContractError("Qwen linear coverage")
    remaining=sum(t.numel()*t.element_size() for t in layer.parameters())
    qbytes=sum(m.payload_bytes() for m in layer.modules() if type(m) is Q4Linear)+remaining
    results=[]
    for x,(ref,dt) in zip(inputs,original):
        y,qt=timed(lambda:span.forward(x),d)
        if y.device!=d or y.shape!=ref.shape or not torch.isfinite(y).all():raise ContractError("Q4 hidden output")
        diff=(y-ref).double()
        rms=float(diff.square().mean().sqrt());ref_rms=float(ref.double().square().mean().sqrt())
        results.append({"tokens":x.shape[1],"max_abs_delta":float(diff.abs().max()),"rms_delta":rms,
                        "relative_rms_delta":rms/max(ref_rms,1e-30),"fp32_seconds":dt,"q4_seconds":qt})
    if qbytes>=original_bytes:raise ContractError("Q4 owned payload reduction")
    report={"status":"COMPLETED","device":str(d),"model_revision":REVISION,"block":0,"group":GROUP,"tile":TILE,
            "original_parameter_bytes":original_bytes,"q4_parameter_and_packed_bytes":qbytes,"remaining_fp32_parameter_bytes":remaining,
            "payload_reduction_fraction":1-qbytes/original_bytes,"linear_modules":rows,"cases":results,
            "scope":"isolated approximate Q4 block, fixed synthetic hidden inputs; no social/semantic admission, fused-kernel speed or physical GPU/UMA proof"}
    (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
