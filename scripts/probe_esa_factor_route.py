"""Native factor-forward vs merged BF16 material, fixed synthetic factors.
Separate same-host cold regeneration; no training or semantic gate.
"""
import argparse
import gc
import json
from pathlib import Path
import numpy as np
import torch
from safetensors.torch import save_file,load_file
from vibeweights.esa_route_metrics import route_metrics
from vibeweights.esa_public_cohort import PARENT
from vibeweights.dialogue_learning import require
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import prompt
from probe_esa_native_source import setup,source,license_copy,dump,read,sha

CONTRACT="esa1c-native-factor-route-v1"
PROMPTS=(
    "What is seven plus five? Give only the number.",
    "What is the chemical symbol for nitrogen? Give only the symbol.",
    "In the fictional world Sela, only red tokens pass the gate. Which color passes? Give one word.",
    "What is the capital city of France? Give only the city name.",
)
# Exact child hashes from original ESA1a parent rounding diagnostic.
CASES=(
    (.0001,"06ee7a41791c265a11875ccfcc2aa1f79ec6d8d357cf41677dd1520a74d2cfda"),
    (.001,"cc32fd1b2f9702a17bb6a92abfac9971c330f01964c11709e5fa1746d3f71fb6"),
    (.01,"a9bd6c5c49e88238de1e9a1bd45db9ed5f1847fe3b746e5d92b9de8233352af3"),
    (.03,"8b449428f354439e25b3b42e7113d8b783b008833e896f5a382beecc46f8b2a2"),
)

def last_outputs(m,module,encoded,factors=None):
    seen={}
    def hook(_module,args,y):
        require("projection" not in seen,"exact one native final projection call")
        if factors is not None:
            a,b=factors
            y=(y.float()+(args[0].float()@b)@a.T).to(y.dtype)
        seen["projection"]=y[0,-1].detach().contiguous().cpu().clone()
        return y
    h=module.register_forward_hook(hook)
    try:
        with torch.inference_mode():
            logits=m(input_ids=encoded["input_ids"],attention_mask=encoded["attention_mask"],use_cache=False).logits
    finally:h.remove()
    require(set(seen)=={"projection"} and logits.ndim==3 and logits.shape[0]==1,
            "exact actual native output coverage")
    seen["logits"]=logits[0,-1].detach().contiguous().cpu().clone()
    require(all(bool(torch.isfinite(v).all()) for v in seen.values()),"finite native forward")
    return seen

def experiment(expected=None):
    m,t,info,name,module=source(expected=expected)
    original=module.weight.detach().clone()
    encoded=[prompt(t,q) for q in PROMPTS]
    require(all(x["input_ids"].shape[0]==1 and 1<=x["input_ids"].numel()<=256 for x in encoded),
            "fixed bounded neutral prompts")
    base=[last_outputs(m,module,x) for x in encoded]
    tensors={f"parent__{i}__{k}":v for i,x in enumerate(base) for k,v in x.items()}
    factors={}
    rng=np.random.default_rng(20261219)
    a=torch.from_numpy(rng.standard_normal((3072,4)).astype(np.float32))
    b=torch.from_numpy(rng.standard_normal((8192,4)).astype(np.float32))
    factors["right"]=b
    norm=float(torch.sqrt(((a.double().T@a.double())*(b.double().T@b.double())).sum()))
    pn=float(torch.linalg.vector_norm(original.double()))
    rows=[]
    for j,(ratio,expected_child) in enumerate(CASES):
        left=(a*(ratio*pn/norm)).contiguous()
        factors[f"left_{j}"]=left
        w=(original.float()+left@b.T).to(torch.bfloat16).contiguous()
        require(tensor_hash(w)==expected_child,"exact original native perturbation identity")
        direct=[last_outputs(m,module,x,(left,b)) for x in encoded]
        require(torch.equal(module.weight,original),"direct factor route leaves parent unchanged")
        try:
            with torch.no_grad():module.weight.copy_(w)
            merged=[last_outputs(m,module,x) for x in encoded]
        finally:
            with torch.no_grad():module.weight.copy_(original)
        require(model_hash(m)==PARENT,"exact restored native source after material route")
        for arm,outputs in (("factor",direct),("merged",merged)):
            for i,rec in enumerate(outputs):
                for k,v in rec.items():tensors[f"{arm}_{j}__{i}__{k}"]=v
        for i in range(len(PROMPTS)):
            metrics={k:route_metrics(base[i][k].float().numpy(),direct[i][k].float().numpy(),
                                      merged[i][k].float().numpy()) for k in ("projection","logits")}
            rows.append(dict(case=j,target_relative_norm=ratio,prompt_index=i,metrics=metrics,
                             exact_original_child_sha256=expected_child))
        del w,direct,merged
    require(model_hash(m)==PARENT,"unchanged native source")
    report=dict(contract=CONTRACT,status="COMPLETED",source=info,projection=name,prompts=list(PROMPTS),
                prompt_ids=[x["input_ids"][0].tolist() for x in encoded],
                prefix_sha256=[tensor_hash(x["input_ids"]) for x in encoded],
                rows=rows,tensor_sha256={k:tensor_hash(v) for k,v in tensors.items()},
                factor_sha256={k:tensor_hash(v) for k,v in factors.items()},
                native_forward_calls=len(PROMPTS)*(1+2*len(CASES)),
                source_unchanged=True,synthetic_factors=True,semantic_evidence=False,admission=False)
    del m,t,module;gc.collect()
    return report,tensors,factors

def run(output,cold):
    if not cold:
        output.mkdir(parents=True,exist_ok=False)
        r,t,f=experiment();license_copy(output,r["source"])
        save_file(t,str(output/"native-outputs.safetensors"))
        save_file(f,str(output/"factors.safetensors"))
        r.update(output_file_sha256=sha(output/"native-outputs.safetensors"),
                 factor_file_sha256=sha(output/"factors.safetensors"))
        dump(output/"report.json",r)
    else:
        original=read(output/"report.json")
        require(sha(output/"native-outputs.safetensors")==original["output_file_sha256"]
                and sha(output/"factors.safetensors")==original["factor_file_sha256"],"exact original artifact bytes")
        r,t,f=experiment(expected=original["source"])
        require(r=={k:v for k,v in original.items() if k not in ("output_file_sha256","factor_file_sha256")},
                "exact native cold report")
        for file,arrays in (("native-outputs.safetensors",t),("factors.safetensors",f)):
            old=load_file(str(output/file))
            require(set(old)==set(arrays) and all(tensor_hash(old[k])==tensor_hash(v) for k,v in arrays.items()),
                    "exact cold native tensor identity")
        dump(output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(output/"report.json"),
                                    native_forward_calls=r["native_forward_calls"],admission=False))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--phase",required=True,choices=("run","cold"));p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();setup();run(a.output,a.phase=="cold")
