"""Fixed isolated precision sensitivity probe; no adaptive search or promotion.

Compare equal native plans on new real token inputs, with three fixed
mixed-precision variants and the full Q4 control. Report all results.
"""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import median
from time import perf_counter
import torch
from vibeweights.abi import ContractError
from vibeweights.execution_device import resolve_device
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import MODEL_ID,REVISION,extract,FragmentStore
from vibeweights.q4_linear import Q4Linear

PLANS=((0,1),(0,3),(8,11))
TEXTS=("The window faces a quiet garden.",
       "Neither of the two answers follows from the premise.",
       "101100011001011101",
       "Ein Zug fährt über eine alte Steinbrücke.",
       "Red, green, blue: list the three colours in reverse order.",
       "When x is doubled, what happens to x plus one?",
       "Water freezes at zero degrees Celsius under standard pressure.",
       "123456789 + 987654321 =")
POLICIES={"all_q4":("self_attn.q_proj","self_attn.k_proj","self_attn.v_proj","self_attn.o_proj","mlp.gate_proj","mlp.up_proj","mlp.down_proj"),
          "mlp_q4":("mlp.gate_proj","mlp.up_proj","mlp.down_proj"),
          "attention_q4":("self_attn.q_proj","self_attn.k_proj","self_attn.v_proj","self_attn.o_proj"),
          "qk_fp32":("self_attn.v_proj","self_attn.o_proj","mlp.gate_proj","mlp.up_proj","mlp.down_proj")}

def payload(span):
    return sum(t.numel()*t.element_size() for layer in span.layers for t in layer.state_dict().values())

def configure(span,policy):
    names=POLICIES[policy]
    for layer in span.layers:
        found=set()
        for name,m in list(layer.named_modules()):
            if type(m) is not torch.nn.Linear:continue
            if name in names:
                parent,_,key=name.rpartition(".")
                setattr(layer.get_submodule(parent),key,Q4Linear.from_linear(m,device=span.device))
                found.add(name)
        if found!=set(names):raise ContractError("precision policy coverage")
    return span

def benchmark(span,x,d):
    # One warmup, three synchronized repeats. No result-based tuning.
    value=span.forward(x);times=[]
    for _ in range(3):
        if d.type=="cuda":torch.cuda.synchronize(d)
        start=perf_counter();other=span.forward(x)
        if d.type=="cuda":torch.cuda.synchronize(d)
        times.append(perf_counter()-start)
        if not torch.equal(value,other):raise ContractError("same-device repeated output mismatch")
    return value,median(times)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--device",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();d=resolve_device(a.device);torch.set_num_threads(2);a.output.mkdir(parents=True,exist_ok=False)
    from huggingface_hub import snapshot_download
    from tokenizers import Tokenizer
    src=Path(snapshot_download(MODEL_ID,revision=REVISION,allow_patterns=["config.json","model.safetensors","LICENSE","tokenizer.json"]))
    if digest(src/"tokenizer.json")!="c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539":raise ContractError("tokenizer pin")
    extract(src,a.output/"fragments",model_id=MODEL_ID,revision=REVISION,origin="PRETRAINED",scales=[6,8,16])
    store=FragmentStore(a.output/"fragments",device=d)
    tok=Tokenizer.from_file(str(src/"tokenizer.json"))
    tokens=[tok.encode(x,add_special_tokens=False).ids for x in TEXTS]
    e=store._load(store.manifest["embedding"])["weight"].to(d,dtype=torch.float32)
    inputs=[torch.nn.functional.embedding(torch.tensor([t],device=d),e) for t in tokens];del e
    reports=[]
    for start,stop in PLANS:
        # Even the later-block input comes from the untouched original prefix,
        # not raw embeddings fed into an unrelated depth.
        if start:
            prefix=store.load_span(0,start)
            xs=[prefix.forward(x) for x in inputs];del prefix
        else:xs=inputs
        fp=store.load_span(start,stop);base_bytes=payload(fp)
        reference=[benchmark(fp,x,d) for x in xs];del fp
        for policy in POLICIES:
            span=configure(store.load_span(start,stop),policy);qbytes=payload(span)
            if not 0<qbytes<base_bytes:raise ContractError("precision payload")
            rows=[]
            for x,(ref,dt) in zip(xs,reference):
                y,qt=benchmark(span,x,d)
                if y.device!=d or y.shape!=ref.shape or not torch.isfinite(y).all():raise ContractError("precision output")
                diff=(y-ref).double()
                rows.append({"tokens":x.shape[1],"relative_rms_delta":float(diff.square().mean().sqrt()/ref.double().square().mean().sqrt()),
                    "cosine":float(torch.nn.functional.cosine_similarity(y.double().flatten(),ref.double().flatten(),dim=0)),
                    "max_abs_delta":float(diff.abs().max()),"fp32_seconds":dt,"variant_seconds":qt})
            reports.append({"plan":[start,stop],"policy":policy,"fp32_bytes":base_bytes,"variant_bytes":qbytes,
                "reduction_fraction":1-qbytes/base_bytes,"median_relative_rms_delta":median(r["relative_rms_delta"] for r in rows),
                "median_time_ratio":median(r["variant_seconds"]/r["fp32_seconds"] for r in rows),"cases":rows})
            del span
    report={"status":"COMPLETED","device":str(d),"model_revision":REVISION,"input_count":len(tokens),
        "token_ids_sha256":hashlib.sha256(json.dumps(tokens,separators=(",",":")).encode()).hexdigest(),
        "policies":POLICIES,"results":reports,"scope":"fixed approximate precision sensitivity on new real-token inputs; no competence or physical GPU/UMA acceptance"}
    (a.output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({**report,"results":[{k:v for k,v in row.items() if k!="cases"} for row in reports]},indent=2));return 0

if __name__=="__main__":raise SystemExit(main())
