"""Prospective attribution using pinned original native route artifact and actual Phi inputs."""
import argparse
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.esa_projection_attribution import attribution
from vibeweights.esa_public_cohort import PARENT
from vibeweights.dialogue_learning import require
from audit_esa_factor_route import original,ZIP_SHA,CASES,CHILDREN
from probe_esa_native_source import setup,source,bits,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import prompt

def experiment(path):
    r,outs,factors,audit=original(path)
    m,t,info,name,module=source(expected=r["source"])
    w=module.weight.detach()
    inputs={}
    for i,q in enumerate(r["prompts"]):
        encoded=prompt(t,q)
        require(tensor_hash(encoded["input_ids"])==r["prefix_sha256"][i],"original exact prefix")
        seen={}
        def hook(_m,args,y):
            require(not seen,"one native projection")
            seen["input"]=args[0][0,-1].detach().contiguous().cpu().clone()
            seen["output"]=y[0,-1].detach().contiguous().cpu().clone()
        h=module.register_forward_hook(hook)
        try:
            with torch.inference_mode():
                logits=m(input_ids=encoded["input_ids"],attention_mask=encoded["attention_mask"],use_cache=False).logits[0,-1]
        finally:h.remove()
        require(torch.equal(seen["output"],outs[f"parent__{i}__projection"])
                and torch.equal(logits.cpu(),outs[f"parent__{i}__logits"]),"exact original native parent outputs")
        inputs[f"input_{i}"]=seen["input"]
    rows=[]
    for j,ratio in enumerate(CASES):
        a,b=factors[f"left_{j}"],factors["right"]
        c=(w.float()+a@b.T).to(w.dtype).contiguous()
        require(tensor_hash(c)==CHILDREN[j],"exact original rounded child")
        for i in range(4):
            native=[outs[k].float().numpy() for k in (f"parent__{i}__projection",f"factor_{j}__{i}__projection",f"merged_{j}__{i}__projection")]
            x=inputs[f"input_{i}"].float().numpy()
            bias=None if module.bias is None else module.bias.detach().float().numpy()
            metrics=attribution(bits(w),bits(c),x,a.numpy(),b.numpy(),*native,bias=bias)
            rows.append(dict(case=j,prompt_index=i,target_relative_norm=ratio,metrics=metrics))
    require(model_hash(m)==PARENT,"unchanged native source")
    return dict(contract="esa1e-projection-attribution-v1",status="COMPLETED",original_audit=audit,source=info,
        projection=name,rows=rows,input_hashes={k:tensor_hash(v) for k,v in inputs.items()},
        new_native_forward_calls=4,synthetic_factors=True,semantic_evidence=False,admission=False),inputs

def run(path,output,cold):
    r,x=experiment(path)
    if cold:
        old=read(output/"report.json")
        require(r=={k:v for k,v in old.items() if k!="inputs_file_sha256"},"same-host exact attribution cold")
        require(sha(output/"inputs.safetensors")==old["inputs_file_sha256"],"original input file")
        saved=load_file(str(output/"inputs.safetensors"))
        require(set(saved)==set(x) and all(tensor_hash(saved[k])==tensor_hash(v) for k,v in x.items()),"cold input identity")
        dump(output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(output/"report.json"),admission=False))
    else:
        output.mkdir(parents=True,exist_ok=False)
        save_file(x,str(output/"inputs.safetensors"))
        r["inputs_file_sha256"]=sha(output/"inputs.safetensors")
        license_copy(output,r["source"]);dump(output/"report.json",r)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup();run(a.zip,a.output,a.phase=="cold")
