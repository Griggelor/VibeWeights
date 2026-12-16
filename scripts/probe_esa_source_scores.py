"""Original source failure localization, no regrading or fitting."""
import argparse
from pathlib import Path
import math
import torch
from vibeweights.dialogue_learning import require
from vibeweights.esa_public_cohort import manifest,SPECS,PARENT
from vibeweights.esa_rounding import digest
from audit_esa_native_sources import read_original,checked_zip
from probe_esa_native_source import setup,source,bits,dump,read,sha,license_copy
from probe_esa_source_route import run as source_route
from probe_scoped_causal_learning import prompt
from probe_native_bootstrap_comparison import tensor_hash,model_hash
from safetensors.torch import load

def candidates(t,m,info,row,values):
    x=prompt(t,row["prompt"])["input_ids"]
    out={}
    for value in values:
        ids=t.encode(value.capitalize()+".",add_special_tokens=False)+[info["eos"][0]]
        require(2<=len(ids)<=32,"bounded complete answer")
        seq=torch.tensor([x[0].tolist()+ids[:-1]],dtype=torch.long)
        with torch.inference_mode():
            logits=m(input_ids=seq,attention_mask=torch.ones_like(seq),use_cache=False).logits[0,x.shape[1]-1:].float()
            lp=torch.log_softmax(logits,dim=-1)
            token_lp=lp[torch.arange(len(ids)),torch.tensor(ids)]
        require(bool(torch.isfinite(token_lp).all()),"finite candidate scores")
        out[value]=dict(tokens=ids,token_logprob=token_lp.tolist(),sum_logprob=float(token_lp.double().sum()),
                        mean_logprob=float(token_lp.double().mean()))
    return dict(id=row["id"],kind=row["kind"],expected=row["expected"],prefix_sha256=tensor_hash(x),candidates=out)

def scores(task,path,expected,out,cold):
    rec,fs,orig=read_original(task,path,expected)
    require(fs is not None,"constructed original required")
    m,t,info,name,module=source(expected=orig["source"])
    base=module.weight.detach().clone()
    require(digest(bits(base))==rec["parent_material_sha256"],"exact source projection")
    a,b=(torch.from_numpy(fs[k]).contiguous() for k in ("left","right"))
    child=load(checked_zip(path,expected)["child.safetensors"])["weight"]
    rebuilt=(base.float()+a@b.T).to(base.dtype).contiguous()
    require(tensor_hash(rebuilt)==tensor_hash(child)==rec["native_child_tensor_sha256"],"exact source child")
    p=manifest(task)["payload"];s=SPECS[task]
    values=(s["value"],s["opposite"],"unknown")
    cohorts={k:[r for r in p[k] if r["expected"] in values] for k in ("practice","held")}
    arms={}
    for arm in ("parent","merged","factor"):
        hook=None
        try:
            if arm=="merged":
                with torch.no_grad():module.weight.copy_(rebuilt)
                require(model_hash(m)==rec["native_child_state_sha256"],"exact merged state")
            elif arm=="factor":
                hook=module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@b)@a.T).to(y.dtype))
            arms[arm]={k:[candidates(t,m,info,q,values) for q in rows] for k,rows in cohorts.items()}
        finally:
            if hook is not None:hook.remove()
            with torch.no_grad():module.weight.copy_(base)
    require(model_hash(m)==PARENT,"unchanged native parent")
    result=dict(contract="esa1h-source-score-diagnostic-v1",original=rec,source=info,arms=arms,
        native_forward_calls=3*len(values)*sum(map(len,cohorts.values())),
        scores_are_teacher_forced=True,length_bias_uncontrolled=True,held_reused_for_diagnosis=True,
        no_new_generalization=True,original_gate_unchanged=True,admission=False)
    if cold:
        require(result==read(out/"scores.json"),"same-host exact diagnostic score cold")
        dump(out/"scores-cold.json",dict(status="COLD_EXACT",report_sha256=sha(out/"scores.json"),admission=False))
    else:dump(out/"scores.json",result)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--phase",choices=("route","scores","cold"),required=True)
    p.add_argument("--task",choices=("capsule","lantern"),required=True);p.add_argument("--zip",type=Path,required=True)
    p.add_argument("--sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup()
    if a.phase=="route":source_route(a.task,a.zip,a.sha256,a.output)
    else:scores(a.task,a.zip,a.sha256,a.output,a.phase=="cold")
