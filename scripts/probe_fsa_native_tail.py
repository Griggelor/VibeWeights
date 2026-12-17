"""Native Phi conditional Fisher in a two-direction synthetic subspace.
Explicit FP64 tail derivative; actual native BF16 forward drift measured separately.
"""
import argparse,json
from pathlib import Path
import numpy as np
import torch
from safetensors.torch import save_file,load_file
from vibeweights.fsa_tail_geometry import tail_geometry,tail_logits
from vibeweights.fsa_reference import kl,interactions
from vibeweights.esa_public_cohort import PARENT
from vibeweights.dialogue_learning import require
from probe_esa_native_source import setup,source,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import prompt
from probe_esa_factor_route import last_outputs

CONTRACT="fsa1-native-tail-geometry-v1"
PROMPTS={
"calibration":("What is six plus nine? Give only the number.","What is the chemical symbol for helium? Give only the symbol.","In the fictional world Telon, only green tokens enter the vault. Which color enters? Give one word."),
"validation":("What is twelve minus five? Give only the number.","What is the chemical symbol for neon? Give only the symbol.","In the fictional world Ravel, only blue tokens cross the bridge. Which color crosses? Give one word.")}
COEFFICIENTS=((.25,0.),(0.,.25),(.25,.25),(-.25,.25),(1.,1.))
SEED=676;RATIO=.01;FD=.001;CHUNK=2048

def capture(m,module,encoded):
    seen={}
    def pre(key):
        def hook(_m,args):
            require(key not in seen,"one native capture")
            seen[key]=args[0][0,-1].detach().cpu().contiguous().clone()
        return hook
    def output(_m,args,y):seen["projection"]=y[0,-1].detach().cpu().contiguous().clone()
    hooks=[m.model.layers[-1].post_attention_layernorm.register_forward_pre_hook(pre("residual")),
           module.register_forward_pre_hook(pre("input")),module.register_forward_hook(output),
           m.model.norm.register_forward_pre_hook(pre("norm_input"))]
    try:
        with torch.inference_mode():seen["logits"]=m(input_ids=encoded["input_ids"],attention_mask=encoded["attention_mask"],use_cache=False).logits[0,-1].detach().cpu().contiguous().clone()
    finally:
        for h in hooks:h.remove()
    require(set(seen)=={"residual","input","projection","norm_input","logits"} and torch.equal(seen["residual"]+seen["projection"],seen["norm_input"]),"exact native final tail boundary")
    return seen

def experiment(expected=None):
    m,t,info,name,module=source(expected=expected);w=module.weight.detach().clone()
    norm=m.model.norm;head=m.lm_head
    eps=getattr(norm,"variance_epsilon",getattr(norm,"eps",None))
    require(isinstance(eps,(float,int)) and 0<eps<1 and isinstance(head,torch.nn.Linear),"actual final RMS and head")
    rng=np.random.default_rng(SEED)
    a=torch.from_numpy(rng.standard_normal((3072,2)).astype(np.float32))
    b=torch.from_numpy(rng.standard_normal((8192,2)).astype(np.float32))
    pn=float(w.double().norm())
    for i in range(2):a[:,i]*=RATIO*pn/float(a[:,i].double().norm()*b[:,i].double().norm())
    saved={"left":a,"right":b};rows=[];grams={k:[] for k in PROMPTS};enc=[];bases=[]
    for split,prompts in PROMPTS.items():
        for i,q in enumerate(prompts):
            key=split+"_"+str(i);x=prompt(t,q)
            require(x["input_ids"].numel()<=256,"bounded fixed prefix")
            seen=capture(m,module,x);enc.append((key,split,x));bases.append(seen)
            for k,v in seen.items():saved[key+"__"+k]=v
            saved[key+"__prefix"]=x["input_ids"]
            base=seen["residual"].double()+seen["projection"].double()
            directions=(a.double()*(b.double().T@seen["input"].double())[None,:]).T.contiguous()
            z,J,g=tail_geometry(base,directions,norm.weight.detach(),eps,head.weight.detach(),head.bias,CHUNK)
            grams[split].append(g);saved[key+"__tail_logits"]=z;saved[key+"__jacobian"]=J
            fd=[]
            for j in range(2):
                plus=tail_logits(base+FD*directions[j],norm.weight.detach(),eps,head.weight.detach(),head.bias,CHUNK)
                minus=tail_logits(base-FD*directions[j],norm.weight.detach(),eps,head.weight.detach(),head.bias,CHUNK)
                approx=(plus-minus)/(2*FD)
                err=float((approx-J[:,j]).norm()/J[:,j].norm())
                require(err<=1e-5,"independent FP64 central derivative check")
                fd.append(err)
            for k,c in enumerate(COEFFICIENTS):
                v=torch.tensor(c,dtype=torch.float64)@directions
                zc=tail_logits(base+v,norm.weight.detach(),eps,head.weight.detach(),head.bias,CHUNK)
                saved[key+"__tail_"+str(k)]=zc
                cc=np.array(c);rows.append(dict(prefix=key,split=split,case=k,coefficients=list(c),gram=g.tolist(),
                    finite_difference_relative_errors=fd,predicted_kl=float(.5*cc@g@cc),
                    explicit_tail_kl=kl(z.numpy(),zc.numpy()),native_parent_vs_explicit_tail_kl=kl(seen["logits"].float().numpy(),z.numpy())))
    # Actual native direct factors and materialized BF16 updates. Parent restored for every arm.
    for k,c in enumerate(COEFFICIENTS):
        left=a*torch.tensor(c,dtype=torch.float32)
        child=(w.float()+left@b.T).to(w.dtype).contiguous()
        realized=float((child.float()-w.float()).double().norm()/pn)
        intended=float((left.double()@b.double().T).norm()/pn)
        child_pin=tensor_hash(child)
        direct=[last_outputs(m,module,x,(left,b)) for _,_,x in enc]
        require(torch.equal(w,module.weight),"immutable native factor route")
        try:
            with torch.no_grad():module.weight.copy_(child)
            merged=[last_outputs(m,module,x) for _,_,x in enc]
        finally:
            with torch.no_grad():module.weight.copy_(w)
        require(model_hash(m)==PARENT,"exact restored parent")
        for (key,split,x),d,mr,base in zip(enc,direct,merged,bases,strict=True):
            for label,v in (("factor",d["logits"]),("merged",mr["logits"])):saved[key+"__"+label+"_"+str(k)]=v
            q=next(r for r in rows if r["prefix"]==key and r["case"]==k)
            q.update(native_factor_kl=kl(base["logits"].float().numpy(),d["logits"].float().numpy()),native_merged_kl=kl(base["logits"].float().numpy(),mr["logits"].float().numpy()),
                intended_relative_change=intended,realized_relative_change=realized,child_tensor_sha256=child_pin)
    means={k:np.stack(v).mean(axis=0) for k,v in grams.items()}
    for r in rows:
        c=np.array(r["coefficients"]);r["calibration_prediction"]=float(.5*c@means["calibration"]@c)
    cross={k:dict(excess=interactions(v,np.eye(2))["excess"],gram=v.tolist()) for k,v in means.items()}
    return dict(contract=CONTRACT,status="COMPLETED",source=info,projection=name,prompts={k:list(v) for k,v in PROMPTS.items()},
        rows=rows,mean_gram=cross,head_chunk=CHUNK,seed=SEED,nominal_direction_ratio=RATIO,native_forward_calls=len(enc)*(1+2*len(COEFFICIENTS)),
        tensor_sha256={k:tensor_hash(v) for k,v in saved.items()},synthetic_only=True,explicit_tail_not_native_derivative=True,
        no_training=True,no_source_pooling=True,no_semantic_qualification=True,admission=False),saved

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup()
    if a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False);r,t=experiment();license_copy(a.output,r["source"])
        save_file(t,str(a.output/"tensors.safetensors"));r["tensor_file_sha256"]=sha(a.output/"tensors.safetensors");dump(a.output/"report.json",r)
    else:
        old=read(a.output/"report.json");r,t=experiment(old["source"])
        require(r=={k:v for k,v in old.items() if k!="tensor_file_sha256"} and sha(a.output/"tensors.safetensors")==old["tensor_file_sha256"],"exact independent cold report")
        v=load_file(str(a.output/"tensors.safetensors"))
        require(set(v)==set(t) and all(tensor_hash(v[k])==tensor_hash(x) for k,x in t.items()),"exact cold tensors")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(a.output/"report.json"),native_forward_calls=r["native_forward_calls"],admission=False))
