"""Native final-tail precision diagnostic, no actual learned sources or model training."""
import argparse
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.esa_precision_tail import tail_states,chunked_head
from vibeweights.esa_projection_attribution import vector_metrics
from vibeweights.esa_public_cohort import PARENT
from vibeweights.dialogue_learning import require
from audit_esa_factor_route import original,CASES
from probe_esa_native_source import setup,source,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import prompt

def experiment(path):
    r,outs,factors,audit=original(path)
    m,t,info,name,module=source(expected=r["source"])
    norm=m.model.norm;head=m.lm_head
    eps=getattr(norm,"variance_epsilon",getattr(norm,"eps",None))
    require(isinstance(eps,(float,int)) and 0<eps<1 and isinstance(head,torch.nn.Linear),"actual native RMS norm/head contract")
    rows=[];saved={}
    for i,q in enumerate(r["prompts"]):
        x=prompt(t,q);seen={}
        require(tensor_hash(x["input_ids"])==r["prefix_sha256"][i],"exact original prefix")
        def capture(k):
            def hook(_m,args):
                require(k not in seen,"one native capture")
                seen[k]=args[0][0,-1].detach().contiguous().cpu().clone()
            return hook
        def projection_hook(_m,args,y):
            require("projection" not in seen,"one native projection")
            seen["projection"]=y[0,-1].detach().contiguous().cpu().clone()
        hs=[m.model.layers[-1].post_attention_layernorm.register_forward_pre_hook(capture("residual")),
            module.register_forward_pre_hook(capture("input")),module.register_forward_hook(projection_hook),
            norm.register_forward_pre_hook(capture("norm_input"))]
        try:
            with torch.inference_mode():
                logits=m(input_ids=x["input_ids"],attention_mask=x["attention_mask"],use_cache=False).logits[0,-1]
        finally:
            for h in hs:h.remove()
        require(set(seen)=={"residual","input","projection","norm_input"}
            and torch.equal(seen["residual"]+seen["projection"],seen["norm_input"])
            and torch.equal(seen["projection"],outs[f"parent__{i}__projection"])
            and torch.equal(logits.cpu(),outs[f"parent__{i}__logits"]),"exact native original residual/projection/logit identity")
        inp=seen["input"].double();right=factors["right"].double()
        d=torch.stack([factors[f"left_{j}"].double()@(right.T@inp) for j in range(4)])
        h32,h64=tail_states(seen["residual"],seen["projection"],d,norm.weight.detach(),eps)
        # Compare actual RMSNorm on identical FP32 input to explicit formula; never replace source module.
        with torch.no_grad():
            native_norm=norm(seen["residual"].float()+seen["projection"].float())
        norm_diff=vector_metrics(h32[0].numpy(),native_norm.float().numpy())
        require(norm_diff["relative_error"] is not None and norm_diff["relative_error"]<=1e-6,"verified explicit FP32 RMS norm formula")
        l,ref=chunked_head(h32,h64,head.weight.detach(),None if head.bias is None else head.bias.detach())
        rounded=l.to(torch.bfloat16).float()
        base=outs[f"parent__{i}__logits"].float()
        for j,ratio in enumerate(CASES):
            v=ref[j].numpy()
            routes={
                "original_direct_bf16":(outs[f"factor_{j}__{i}__logits"].float()-base).numpy(),
                "original_merged_bf16":(outs[f"merged_{j}__{i}__logits"].float()-base).numpy(),
                "late_fp32":(l[j+1].double()-l[0].double()).numpy(),
                "late_fp32_final_bf16":(rounded[j+1]-rounded[0]).numpy()}
            rows.append(dict(prompt_index=i,case=j,target_relative_norm=ratio,
                relative_to_fp64_tail_delta={k:vector_metrics(v,x) for k,x in routes.items()},
                native_parent_argmax=int(base.argmax()),fp32_parent_argmax=int(l[0].argmax()),
                fp32_updated_argmax=int(l[j+1].argmax()),
                baseline_native_vs_fp32=vector_metrics(base.numpy(),l[0].numpy()),norm_formula_check=norm_diff))
        for k,v in seen.items():saved[f"{i}__{k}"]=v
        saved[f"{i}__fp32_logits"]=l;saved[f"{i}__fp64_delta"]=ref
    require(model_hash(m)==PARENT,"unchanged native parent")
    return dict(contract="esa1g-precision-tail-v1",status="COMPLETED",original_audit=audit,source=info,
        projection=name,rows=rows,rms_eps=eps,head_chunk=2048,new_native_forward_calls=4,
        tensor_hashes={k:tensor_hash(v) for k,v in saved.items()},synthetic_factors=True,
        native_tail_route_modified=True,semantic_evidence=False,admission=False),saved

def run(path,output,cold):
    r,t=experiment(path)
    if cold:
        old=read(output/"report.json")
        require(r=={k:v for k,v in old.items() if k!="tensors_file_sha256"},"same-host exact tail cold")
        require(sha(output/"tensors.safetensors")==old["tensors_file_sha256"],"original tensor file")
        saved=load_file(str(output/"tensors.safetensors"))
        require(set(saved)==set(t) and all(tensor_hash(saved[k])==tensor_hash(v) for k,v in t.items()),"cold tensor identity")
        dump(output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(output/"report.json"),admission=False))
    else:
        output.mkdir(parents=True,exist_ok=False)
        save_file(t,str(output/"tensors.safetensors"));r["tensors_file_sha256"]=sha(output/"tensors.safetensors")
        license_copy(output,r["source"]);dump(output/"report.json",r)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup();run(a.zip,a.output,a.phase=="cold")
