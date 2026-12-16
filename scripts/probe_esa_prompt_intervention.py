"""Original failed Capsule: same source, paired held prompt intervention.
No fitting, new generalization, source regrade or pooling.
"""
import argparse
from pathlib import Path
import torch
from safetensors.torch import load,save_file,load_file
from vibeweights.esa_prompt_intervention import paired_rows,feature_metrics
from vibeweights.esa_public_cohort import assess,PARENT
from vibeweights.esa_rounding import digest
from vibeweights.dialogue_learning import require
from audit_esa_native_sources import read_original,checked_zip
from probe_esa_native_source import setup,source,bits,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import generate

CONTRACT="esa2d-prompt-intervention-v1"

def capture_answer(m,t,info,module,q):
    seen={}
    def hook(_m,args):
        if not seen:
            x=args[0]
            seen["input"]=x[0,-1].detach().contiguous().cpu().clone()
            seen["prefix_tokens"]=x.shape[1]
    h=module.register_forward_pre_hook(hook)
    try:answer=generate(m,t,info,q["prompt"],limit=32)
    finally:h.remove()
    require(seen["prefix_tokens"]==answer["prefix_tokens"] and tuple(seen["input"].shape)==(8192,),
            "actual first answer-token prediction input")
    return dict(id=q["id"],answer=answer,assessment=assess(q,answer)),seen["input"]

def experiment(path,expected):
    rec,fs,orig=read_original("capsule",path,expected)
    require(fs is not None and not rec["qualified"],"exact original negative constructed source")
    m,t,info,name,module=source(expected=orig["source"])
    base=module.weight.detach().clone()
    require(digest(bits(base))==rec["parent_material_sha256"],"exact source projection")
    a,b=(torch.from_numpy(fs[k]).contiguous() for k in ("left","right"))
    child=load(checked_zip(path,expected)["child.safetensors"])["weight"]
    rebuilt=(base.float()+a@b.T).to(base.dtype).contiguous()
    require(tensor_hash(rebuilt)==tensor_hash(child)==rec["native_child_tensor_sha256"],"exact original native child")
    pairs=paired_rows();arms={};inputs={}
    old={arm:{q["id"]:q for q in rows} for arm,rows in orig["arms"].items()}
    for arm in ("parent","merged","factor"):
        h=None
        try:
            if arm=="merged":
                with torch.no_grad():module.weight.copy_(rebuilt)
                require(model_hash(m)==rec["native_child_state_sha256"],"exact original child state")
            elif arm=="factor":
                h=module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@b)@a.T).to(y.dtype))
            rows=[]
            for pair in pairs:
                p={}
                for kind in ("original","ablation"):
                    x,feature=capture_answer(m,t,info,module,pair[kind])
                    key=pair["id"]+"__"+kind
                    if arm=="parent":inputs[key]=feature
                    else:require(torch.equal(inputs[key],feature),"first prediction upstream input independent of last projection delta")
                    if kind=="original" and arm in ("parent","merged"):
                        require(x==old["parent" if arm=="parent" else "child"][pair["id"]],
                                "exact original native held receipt")
                    p[kind]=x
                rows.append(dict(id=pair["id"],**p))
            arms[arm]=rows
        finally:
            if h is not None:h.remove()
            with torch.no_grad():module.weight.copy_(base)
    require(model_hash(m)==PARENT,"unchanged native source")
    geometry=[dict(id=p["id"],metrics=feature_metrics(inputs[p["id"]+"__original"].float().numpy(),
              inputs[p["id"]+"__ablation"].float().numpy(),fs["left"],fs["right"])) for p in pairs]
    counts={}
    for arm,rs in arms.items():
        counts[arm]={k:dict(acquisition=sum(x[k]["assessment"]["verified"] for x in rs[:4]),
                            unknown_controls=sum(x[k]["assessment"]["verified"] for x in rs[4:])) for k in ("original","ablation")}
    result=dict(contract=CONTRACT,status="COMPLETED",original=rec,source=info,projection=name,pairs=pairs,arms=arms,
        counts=counts,geometry=geometry,input_hashes={k:tensor_hash(v) for k,v in inputs.items()},
        native_generation_calls=36,training_steps=0,original_gate_unchanged=True,held_reused_for_diagnosis=True,
        prompt_instruction_changed=True,not_a_new_held_gate=True,no_pooling=True,admission=False)
    return result,inputs

def run(path,expected,output,cold):
    r,x=experiment(path,expected)
    if cold:
        old=read(output/"report.json")
        require(r=={k:v for k,v in old.items() if k!="input_file_sha256"},"same-host exact diagnostic cold")
        require(sha(output/"inputs.safetensors")==old["input_file_sha256"],"original input file")
        saved=load_file(str(output/"inputs.safetensors"))
        require(set(saved)==set(x) and all(tensor_hash(saved[k])==tensor_hash(v) for k,v in x.items()),"cold input identity")
        dump(output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(output/"report.json"),native_generation_calls=36,admission=False))
    else:
        output.mkdir(parents=True,exist_ok=False)
        save_file(x,str(output/"inputs.safetensors"));r["input_file_sha256"]=sha(output/"inputs.safetensors")
        license_copy(output,r["source"]);dump(output/"report.json",r)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--zip",type=Path,required=True);p.add_argument("--sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup();run(a.zip,a.sha256,a.output,a.phase=="cold")
