"""Fixed real-token Q8 vs FP32, with independent staging and original-free reload.

The first six cases match dev123; the eight newer cases are diagnostics,
not an independent competence holdout. No Q4 tuning or population admission.
"""
import argparse
import json
import shutil
from pathlib import Path
from statistics import median
from time import perf_counter
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore,DecoderSpan
from vibeweights.q8_material import stage_q8_block,load_q8_block,quantize_span
from vibeweights.q8_linear import Q8Linear,GROUP,TILE
from vibeweights.execution_device import resolve_device
from vibeweights.factory import digest
from probe_q4_material import TEXTS as MATCHED

NEW=("An owl watches the field at dusk.","All squares are rectangles, but not conversely.",
     "100101110011001","Ein Buch liegt neben der Lampe.","What is the next integer after nineteen?",
     "List the first four even positive integers.","Ice melts when heated.","9137 - 2816 =")
PLANS=((0,1),(0,3),(8,11))

def measured(span,x,d):
    y=span.forward(x);times=[]
    for _ in range(3):
        if d.type=="cuda":torch.cuda.synchronize(d)
        t=perf_counter();other=span.forward(x)
        if d.type=="cuda":torch.cuda.synchronize(d)
        times.append(perf_counter()-t)
        if not torch.equal(y,other):raise ContractError("Q8 same-device repeat")
    return y,median(times)

def assemble(store,roots,ids,a,b):
    layers=[]
    for i in range(a,b):layers.extend(load_q8_block(store,i,roots[i],expected_sha256=ids[i]).layers)
    return DecoderSpan(store.config,layers,a,b,store.device,store.max_tokens)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--device",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();d=resolve_device(a.device);torch.set_num_threads(2);a.output.mkdir(parents=True,exist_ok=False)
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    if digest(src/"tokenizer.json")!="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539":raise ContractError("Q8 tokenizer pin")
    extract(src,a.output/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    cpu=FragmentStore(a.output/"fragments",device="cpu");store=FragmentStore(cpu.root,device=d)
    tok=Tokenizer.from_file(str(src/"tokenizer.json"));tokens=[tok.encode(x,add_special_tokens=False).ids for x in (*MATCHED,*NEW)]
    e=store._load(store.manifest["embedding"])["weight"].to(d,dtype=torch.float32)
    inputs=[torch.nn.functional.embedding(torch.tensor([t],device=d),e) for t in tokens];del e
    indices=sorted({i for start,stop in PLANS for i in range(start,stop)})
    roots={i:a.output/"q8"/str(i) for i in indices};ids={};artifacts=[]
    (a.output/"q8").mkdir()
    for i in indices:
        ids[i]=stage_q8_block(cpu,i,roots[i])
        m=json.loads((roots[i]/"manifest.json").read_text())["manifest"]
        artifacts.append({"index":i,"identity":ids[i],"manifest":m})
    results=[]
    for start,stop in PLANS:
        if start:
            prefix=store.load_span(0,start);xs=[prefix.forward(x) for x in inputs];del prefix
        else:xs=inputs
        fp=store.load_span(start,stop)
        original_bytes=sum(v.numel()*v.element_size() for layer in fp.layers for v in layer.state_dict().values())
        ref=[measured(fp,x,d) for x in xs];del fp
        # Independently quantize the same source, not a loaded artifact.
        layers=[]
        for i in range(start,stop):
            span=store.load_span(i,i+1)
            for name,m in list(span.layers[0].named_modules()):
                if type(m) is not torch.nn.Linear:continue
                q=Q8Linear.from_linear(m,device=d)
                for pos in range(0,q.out_features,TILE):
                    end=min(pos+TILE,q.out_features)
                    actual=q.tile_weight(pos,end).cpu();orig=m.weight.detach().cpu()[pos:end]
                    scales=q.scales[pos:end].cpu().repeat_interleave(GROUP,dim=1)
                    if not ((actual-orig).abs()<=scales*.5+1e-6).all():raise ContractError("Q8 weight error bound")
            layers.extend(quantize_span(span).layers)
        direct=DecoderSpan(store.config,layers,start,stop,d,store.max_tokens)
        expected=[direct.forward(x) for x in xs];del direct,layers,span,m,q,actual,orig,scales
        # Original block files absent throughout reconstruction.
        moved=[]
        try:
            for i in range(start,stop):
                path=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors")
                hold=a.output/("hold-"+str(i));path.rename(hold);moved.append((path,hold))
            loaded=assemble(store,roots,ids,start,stop)
            qbytes=sum(v.numel()*v.element_size() for layer in loaded.layers for v in layer.state_dict().values())
            rows=[]
            for j,(x,(f,ft),expect) in enumerate(zip(xs,ref,expected)):
                y,qt=measured(loaded,x,d)
                if not torch.equal(y,expect):raise ContractError("Q8 exact reload")
                delta=(y-f).double()
                rows.append({"case":j,"tokens":x.shape[1],"matched_dev123":j<len(MATCHED),
                             "relative_rms_delta":float(delta.square().mean().sqrt()/f.double().square().mean().sqrt()),
                             "max_abs_delta":float(delta.abs().max()),"fp32_seconds":ft,"q8_seconds":qt})
            del loaded
        finally:
            for path,hold in reversed(moved):hold.rename(path)
        if not 0<qbytes<original_bytes:raise ContractError("Q8 payload reduction")
        results.append({"plan":[start,stop],"original_bytes":original_bytes,"q8_bytes":qbytes,"reduction_fraction":1-qbytes/original_bytes,
                        "original_free_exact_reload":True,"median_relative_rms_delta":median(r["relative_rms_delta"] for r in rows),
                        "max_relative_rms_delta":max(r["relative_rms_delta"] for r in rows),
                        "median_time_ratio":median(r["q8_seconds"]/r["fp32_seconds"] for r in rows),"cases":rows})
    try:load_q8_block(store,0,roots[0],expected_sha256="0"*64)
    except ContractError:pass
    else:raise ContractError("Q8 wrong identity accepted")
    bad=a.output/"tampered";shutil.copytree(roots[0],bad)
    with (bad/"block.safetensors").open("r+b") as f:
        f.seek(-1,2);v=f.read(1);f.seek(-1,2);f.write(bytes([v[0]^1]))
    try:load_q8_block(store,0,bad,expected_sha256=ids[0])
    except ContractError:pass
    else:raise ContractError("Q8 tamper accepted")
    shutil.rmtree(bad)
    report={"status":"COMPLETED","device":str(d),"model_revision":REVISION,"codec":"signed-int8-group64-weight-only","group":GROUP,"tile":TILE,
            "artifacts":artifacts,"wrong_identity_rejected":True,"tamper_rejected":True,"results":results,
            "scope":"isolated weight-only Q8 numerical and payload diagnostics; not competence, fused acceleration or physical GPU/UMA acceptance"}
    (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
