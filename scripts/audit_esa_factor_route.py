"""Independent read-only audit of original ESA1c route ZIP. No model required."""
import hashlib
import io
import json
from pathlib import Path
import zipfile
import numpy as np
import torch
from safetensors.torch import load
from vibeweights.esa_route_metrics import route_metrics
from vibeweights.esa_public_cohort import PARENT

ZIP_SHA="71b9528ae6e53863502e3e3864c755e47be2401e195876ca2e545703e30116c5"
REPORT_SHA="95c5e0fa7c7ceaaaf99b515b5c5a48d3dbed03afbe6f6ab2951bc7f9367abe92"
CASES=(.0001,.001,.01,.03)
CHILDREN=("06ee7a41791c265a11875ccfcc2aa1f79ec6d8d357cf41677dd1520a74d2cfda",
"cc32fd1b2f9702a17bb6a92abfac9971c330f01964c11709e5fa1746d3f71fb6",
"a9bd6c5c49e88238de1e9a1bd45db9ed5f1847fe3b746e5d92b9de8233352af3",
"8b449428f354439e25b3b42e7113d8b783b008833e896f5a382beecc46f8b2a2")

def sha(x):return hashlib.sha256(x).hexdigest()

def tensor_hash(t):
    a=t.detach().contiguous().cpu()
    h=hashlib.sha256();h.update(str(a.dtype).encode());h.update(json.dumps(list(a.shape)).encode())
    h.update(memoryview(a.reshape(-1).view(torch.uint8).numpy()))
    return h.hexdigest()

def original(path):
    raw=Path(path).read_bytes()
    if sha(raw)!=ZIP_SHA:raise ValueError("exact original ZIP mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.namelist())!=6 or set(z.namelist())!={"LICENSE","NOTICE.md","cold.json",
           "factors.safetensors","native-outputs.safetensors","report.json"} or z.testzip() is not None:
            raise ValueError("original ZIP members/CRC")
        data={k:z.read(k) for k in z.namelist()}
    if sha(data["report.json"])!=REPORT_SHA:raise ValueError("original report digest")
    r=json.loads(data["report.json"]);c=json.loads(data["cold.json"])
    if (r["contract"]!="esa1c-native-factor-route-v1" or r["status"]!="COMPLETED"
        or r["source"]["state_sha256"]!=PARENT or r["native_forward_calls"]!=36
        or r["source_unchanged"] is not True or r["synthetic_factors"] is not True
        or r["semantic_evidence"] is not False or r["admission"] is not False
        or c!={"status":"COLD_EXACT","report_sha256":REPORT_SHA,"native_forward_calls":36,"admission":False}):
        raise ValueError("original native evidence identity")
    for k in ("LICENSE","NOTICE.md"):
        if sha(data[k])!=r["source"]["files"][k]:raise ValueError("license/notice identity")
    if sha(data["native-outputs.safetensors"])!=r["output_file_sha256"] or sha(data["factors.safetensors"])!=r["factor_file_sha256"]:
        raise ValueError("original material file digest")
    outs=load(data["native-outputs.safetensors"]);factors=load(data["factors.safetensors"])
    expected={f"{a}__{i}__{k}" for a in ["parent",*(f"{mode}_{j}" for mode in ("factor","merged") for j in range(4))]
              for i in range(4) for k in ("projection","logits")}
    if set(outs)!=expected or set(factors)!={"right",*(f"left_{j}" for j in range(4))}:
        raise ValueError("exact material coverage")
    for material,pins in ((outs,r["tensor_sha256"]),(factors,r["factor_sha256"])):
        if {k:tensor_hash(x) for k,x in material.items()}!=pins or not all(bool(torch.isfinite(x).all()) for x in material.values()):
            raise ValueError("tensor hash or finite check")
    for k,x in outs.items():
        if x.dtype!=torch.bfloat16 or tuple(x.shape)!=((3072,) if k.endswith("projection") else (200064,)):
            raise ValueError("native output shape/dtype")
    for k,x in factors.items():
        if x.dtype!=torch.float32 or tuple(x.shape)!=((8192,4) if k=="right" else (3072,4)):
            raise ValueError("factor shape/dtype")
    if len(r["prompt_ids"])!=4 or len(r["prompts"])!=4 or [tensor_hash(torch.tensor([x],dtype=torch.long)) for x in r["prompt_ids"]]!=r["prefix_sha256"]:
        raise ValueError("exact prompt token identity")
    if [(x["case"],x["prompt_index"]) for x in r["rows"]]!=[(j,i) for j in range(4) for i in range(4)]:
        raise ValueError("exact row coverage")
    scalar_count=0;max_diff=0.;top_changes=0
    for row in r["rows"]:
        j,i=row["case"],row["prompt_index"]
        if row["target_relative_norm"]!=CASES[j] or row["exact_original_child_sha256"]!=CHILDREN[j]:
            raise ValueError("exact original perturbation identity")
        for k in ("projection","logits"):
            b,f,m=[outs[x].float().numpy() for x in (f"parent__{i}__{k}",f"factor_{j}__{i}__{k}",f"merged_{j}__{i}__{k}")]
            calc=route_metrics(b,f,m);old=row["metrics"][k]
            if set(calc)!=set(old):raise ValueError("metric key mismatch")
            for key,val in calc.items():
                scalar_count+=1
                if isinstance(val,float):
                    # Separate audit bound for FP64 norm/dot scalars, never tensor identity.
                    diff=abs(val-old[key]);max_diff=max(max_diff,diff)
                    if diff>1e-10*max(1.,abs(old[key])):raise ValueError("derived scalar mismatch")
                elif val!=old[key]:raise ValueError("discrete metric mismatch")
            if k=="logits":
                top_changes+=int(calc["parent_argmax"]!=calc["factor_argmax"])+int(calc["parent_argmax"]!=calc["merged_argmax"])
    receipt=dict(status="ORIGINAL_MATERIAL_AUDITED",zip_sha256=ZIP_SHA,report_sha256=REPORT_SHA,
                 output_tensors=len(outs),factor_tensors=len(factors),scalar_checks=scalar_count,
                 max_scalar_abs_difference=max_diff,top_token_changes=top_changes,original_cold_receipt_verified=True,
                 independent_native_regeneration=False,semantic_evidence=False,admission=False)
    return r,outs,factors,receipt

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    *_,receipt=original(a.zip)
    a.output.write_text(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n")
