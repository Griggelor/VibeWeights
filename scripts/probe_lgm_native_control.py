"""Original FSA1 exact archive -> fixed linearized coefficients -> actual native drift.
No learned source, no held tuning, no semantic competence claim.
"""
import argparse,json,hashlib,zipfile
from pathlib import Path
import numpy as np
import torch
from safetensors.torch import load,save_file,load_file
from vibeweights.lgm_native_control import design,controls
from vibeweights.fsa_reference import kl
from vibeweights.esa_public_cohort import PARENT
from vibeweights.dialogue_learning import require
from probe_esa_native_source import setup,source,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash,load_candidate
from probe_scoped_causal_learning import prompt
from probe_esa_factor_route import last_outputs

PIN="afeb835560bd3ea2fede86721aaa7714260608ba676278439e776a710f41ff25"
REPORT="2e99f79b1ca918fae2d7af77cb2f77f01fad35be99e52e4eff2c8c06b1e2fa73"
FRESH=("What is eight plus six? Give only the number.","What is the chemical symbol for argon? Give only the symbol.","In the fictional world Soven, only yellow tokens open the door. Which color opens it? Give one word.")
def original(path):
    require(sha(path)==PIN,"exact FSA1 original archive")
    with zipfile.ZipFile(path) as z:
        require(set(z.namelist())=={"LICENSE","NOTICE.md","cold.json","report.json","tensors.safetensors"} and len(z.namelist())==5 and sum(x.file_size for x in z.infolist())<256*1024**2 and z.testzip() is None,"exact archive coverage")
        rb=z.read("report.json");r=json.loads(rb);c=json.loads(z.read("cold.json"));tb=z.read("tensors.safetensors")
        require(hashlib.sha256(rb).hexdigest()==REPORT==c["report_sha256"] and c["status"]=="COLD_EXACT" and r["synthetic_only"] and r["no_source_pooling"] and r["status"]=="COMPLETED" and r["source"]["state_sha256"]==PARENT,"exact original diagnostic identity")
        require(hashlib.sha256(tb).hexdigest()==r["tensor_file_sha256"],"exact original tensors file")
        t=load(tb);require({k:tensor_hash(v) for k,v in t.items()}==r["tensor_sha256"],"exact all original tensor identities")
    return r,t

def experiment(path):
    r,t=original(path);keys=["calibration_"+str(i) for i in range(3)]
    a,b,g,pairs,s,gs=design([t[k+"__tail_logits"].numpy() for k in keys],[t[k+"__jacobian"].numpy() for k in keys])
    left,right=t["left"],t["right"];m=(left.double().T@left.double())*(right.double().T@right.double())
    arms=controls(a,b,g,m.numpy());model,tok,info,name,module=source(expected=r["source"]);w=module.weight.detach().clone();pn=float(w.double().norm())
    inputs=[];saved={}
    for i,q in enumerate([*r["prompts"]["calibration"],*FRESH]):
        x=prompt(tok,q);base=last_outputs(model,module,x);inputs.append((x,base))
        saved[f"{i}__parent"]=base["logits"];saved[f"{i}__prefix"]=x["input_ids"]
        if i<3:require(torch.equal(x["input_ids"],t[keys[i]+"__prefix"]) and torch.equal(base["logits"],t[keys[i]+"__logits"]),"exact calibration native parent")
    rows=[]
    for arm,rec in arms.items():
        if arm=="parent":continue
        c=torch.tensor(rec["coefficients"],dtype=torch.float32);l=(left*c).contiguous()
        child=(w.float()+l@right.T).to(w.dtype).contiguous()
        actual=float((child.float()-w.float()).double().norm()/pn)
        intended=float((l.double()@right.double().T).norm()/pn)
        require(intended<=.03 and actual<=.03,"bounded synthetic diagnostic")
        direct=[last_outputs(model,module,x,(l,right)) for x,_ in inputs]
        try:
            with torch.no_grad():module.weight.copy_(child)
            merged=[last_outputs(model,module,x) for x,_ in inputs]
        finally:
            with torch.no_grad():module.weight.copy_(w)
        require(model_hash(model)==PARENT,"restored native parent")
        for i,((x,base),d,v) in enumerate(zip(inputs,direct,merged,strict=True)):
            z=base["logits"].float().numpy();row=dict(arm=arm,prefix=i,split="calibration" if i<3 else "fresh-diagnostic",
                native_factor_kl=kl(z,d["logits"].float().numpy()),native_merged_kl=kl(z,v["logits"].float().numpy()),
                intended_relative_change=intended,realized_relative_change=actual,child_sha256=tensor_hash(child))
            if i<3:
                u,j=pairs[i];row["target_margin_shift"]=.25*s
                row["factor_margin_shift"]=float((d["logits"][j].float()-d["logits"][u].float())-(base["logits"][j].float()-base["logits"][u].float()))
                row["merged_margin_shift"]=float((v["logits"][j].float()-v["logits"][u].float())-(base["logits"][j].float()-base["logits"][u].float()))
            rows.append(row);saved[f"{i}__{arm}__factor"]=d["logits"];saved[f"{i}__{arm}__merged"]=v["logits"]
    return dict(contract="lgm2a-native-geometry-control-v1",status="COMPLETED",original_sha256=PIN,source=info,projection=name,
        arms=arms,design=a.tolist(),target=b.tolist(),normalized_gram=g.tolist(),design_scale=s,fisher_scale=gs,
        calibration_pairs=pairs,fresh_prompts=list(FRESH),rows=rows,native_forward_calls=54,
        tensor_sha256={k:tensor_hash(v) for k,v in saved.items()},synthetic_only=True,adam_linear_surrogate_only=True,
        no_selection=True,no_semantic_fit=True,admission=False),saved

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold"),required=True);p.add_argument("--zip",type=Path);p.add_argument("--output",type=Path);a=p.parse_args();setup()
    if a.phase=="download-model":load_candidate("phi")
    else:
        r,t=experiment(a.zip)
        if a.phase=="run":
            a.output.mkdir(parents=True,exist_ok=False);license_copy(a.output,r["source"]);save_file(t,str(a.output/"tensors.safetensors"));r["tensor_file_sha256"]=sha(a.output/"tensors.safetensors");dump(a.output/"report.json",r)
        else:
            old=read(a.output/"report.json");v=load_file(str(a.output/"tensors.safetensors"))
            require(r=={k:v for k,v in old.items() if k!="tensor_file_sha256"} and sha(a.output/"tensors.safetensors")==old["tensor_file_sha256"] and set(v)==set(t) and all(tensor_hash(v[k])==tensor_hash(x) for k,x in t.items()),"exact independent cold")
            dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(a.output/"report.json"),admission=False))
