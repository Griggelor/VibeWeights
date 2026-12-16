"""Actual pinned Phi source controls and native material audit.
Fresh public synthetic tasks only. Run train/eval/cold in separate processes.
"""
import argparse
import gc
import hashlib
import json
from pathlib import Path
import numpy as np
import torch
from safetensors.torch import load_file,save_file
from vibeweights.esa_rounding import audit,digest
from vibeweights.esa_public_cohort import TASKS,PARENT,LIMIT,manifest,validate_manifest,assess,qualify,pin
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.dialogue_learning import require
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection,state_parts
from probe_native_answer_competition import merge_receipt
from probe_scoped_causal_learning import generate,prompt
from cohort_retention_rehearsal_semantic import anchors,assess_anchor,anchor_material,examples as anchor_examples
from esa_native_fit import fit_source

CONTRACT="esa1-native-public-source-v1"
REVISION="cfbefacb99257ffa30c83adab238a50856ac3083"

def dump(path,x):
    path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")

def read(path):return json.loads(path.read_text(encoding="utf-8"))

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(661)

def source(expected=None):
    m,t,info=load_candidate("phi",offline=True,expected=expected)
    require(info["repo"]=="microsoft/Phi-4-mini-instruct" and info["revision"]==REVISION
            and info["state_sha256"]==PARENT and model_hash(m)==PARENT,"exact frozen Phi source")
    name,module=projection(m)
    require(name=="model.layers.31.mlp.down_proj.weight" and tuple(module.weight.shape)==(3072,8192)
            and module.weight.dtype==torch.bfloat16,"exact native projection contract")
    return m,t,info,name,module

def license_copy(output,info):
    from huggingface_hub import snapshot_download
    p=Path(snapshot_download(repo_id=info["repo"],revision=info["revision"],local_files_only=True))
    for filename in ("LICENSE","NOTICE.md"):
        if filename in info["files"]:
            src=p/filename
            require(src.is_file() and sha(src)==info["files"][filename],"exact license/notice source")
            (output/filename).write_bytes(src.read_bytes())
    require((output/"LICENSE").is_file() and "MIT License" in (output/"LICENSE").read_text(encoding="utf-8"),
            "pinned MIT license retained")

def bits(w):
    require(w.device.type=="cpu" and w.dtype==torch.bfloat16 and w.is_contiguous(),"native BF16 storage")
    return w.detach().view(torch.int16).numpy().view(np.uint16)

def evaluate_rows(m,t,info,rows):
    out=[]
    for q in rows:
        a=generate(m,t,info,q["prompt"],limit=LIMIT)
        out.append(dict(id=q["id"],answer=a,assessment=assess(q,a)))
    return out

def practice_examples(t,info,p):
    ex=[]
    for r in p["practice"]:
        ids=prompt(t,r["prompt"])["input_ids"][0].tolist()
        targets=t.encode(r["expected"].capitalize()+".",add_special_tokens=False)+[info["eos"][0]]
        require(0<len(ids)<=256 and 2<=len(targets)<=32,"bounded practice sequence")
        ex.append(dict(input_ids=torch.tensor([ids+targets[:-1]],dtype=torch.long),
                       target_ids=torch.tensor(targets,dtype=torch.long),lesson_id=r["id"]))
    return ex

def preflight_native(output):
    output.mkdir(parents=True,exist_ok=False)
    m,t,info,name,module=source();license_copy(output,info)
    w=module.weight.detach();p=bits(w)
    rng=np.random.default_rng(20261219)
    a=torch.from_numpy(rng.standard_normal((3072,4)).astype(np.float32))
    b=torch.from_numpy(rng.standard_normal((8192,4)).astype(np.float32))
    norm=float(torch.sqrt(((a.double().T@a.double())*(b.double().T@b.double())).sum()))
    pn=float(torch.linalg.vector_norm(w.double()))
    r=dict(contract="esa1-native-parent-rounding-v1",source=info,projection=name,rows=[],
           synthetic_factors=True,semantic_evidence=False,admission=False,source_unchanged=True)
    for ratio in (.0001,.001,.01,.03):
        aa=(a*(ratio*pn/norm)).contiguous()
        c=(w.float()+aa@b.T).to(torch.bfloat16).contiguous()
        result=audit(p,aa.numpy(),b.numpy(),bits(c))
        r["rows"].append(dict(target_relative_norm=ratio,native_child_tensor_sha256=tensor_hash(c),**result))
        dump(output/"report.json",r)
    require(model_hash(m)==PARENT,"immutable real native parent")
    r["status"]="COMPLETED";dump(output/"report.json",r)

def train(task,output):
    output.mkdir(parents=True,exist_ok=False)
    mat=manifest(task);p=validate_manifest(mat,task);dump(output/"manifest.json",mat)
    m,t,info,name,module=source();license_copy(output,info)
    r=dict(contract=CONTRACT,task=task,status="PREFLIGHT",source=info,projection=name,
           manifest_sha256=mat["sha256"],training_steps=0,admission=False,
           historical_private_material=False,source_qualified=False)
    dump(output/"report.json",r)
    explicit=evaluate_rows(m,t,info,p["preflight"]);r["explicit"]=explicit
    aa=[]
    for q in anchors():
        answer=generate(m,t,info,q["prompt"],limit=LIMIT)
        aa.append(dict(task=q,answer=answer,assessment=assess_anchor(q,answer)))
    r["anchor_attempts"]=aa
    require(model_hash(m)==PARENT,"immutable native source after preflight")
    if not all(x["assessment"]["verified"] for x in explicit+aa):
        r["status"]="PREFLIGHT_REFUSED";dump(output/"report.json",r);return
    am=anchor_material(aa,PARENT);dump(output/"anchors.json",am)
    ex=practice_examples(t,info,p)+anchor_examples(t,info,am,PARENT)
    require(len(ex)==13 and len({x["lesson_id"] for x in ex})==13,"fixed public nine rows plus four rehearsal anchors")
    r["practice_token_sha256"]=pin([{k:tensor_hash(x[k]) for k in ("input_ids","target_ids")} for x in ex])
    r["status"]="FITTING";dump(output/"report.json",r)
    cache=TargetTailReplay(m,ex)
    require(cache.parent_sha==PARENT,"exact native practice cache")
    before=state_parts(m)
    weight,factors,rec=fit_source(cache);r["construction"]=rec
    if weight is None:
        r["status"]="PROBE_REFUSED";dump(output/"report.json",r);return
    r["training_steps"]=rec["steps"]
    del cache;gc.collect()
    f=output/"factors.safetensors";save_file(factors,str(f))
    r["factor_file_sha256"]=sha(f);r["factor_tensor_sha256"]={k:tensor_hash(v) for k,v in factors.items()}
    w=module.weight.detach()
    r["rounding_audit"]=audit(bits(w),factors["left"].numpy(),factors["right"].numpy(),bits(weight))
    # Actual native merged CE and exact one-tensor child identity; restored parent afterward.
    merge_receipt(m,module,name,before,PARENT,ex,weight,output/"child.safetensors",rec)
    require(model_hash(m)==PARENT,"exact parent after material construction")
    r["status"]="CONSTRUCTED";r["frozen_before_held"]=True;dump(output/"report.json",r)

def evaluate(task,output,cold=False):
    r=read(output/"report.json");mat=read(output/"manifest.json");p=validate_manifest(mat,task)
    require(r["contract"]==CONTRACT and r["task"]==task and r["manifest_sha256"]==mat["sha256"],
            "exact prospective report and grant")
    if r["status"] in ("PREFLIGHT_REFUSED","PROBE_REFUSED"):
        require(r["training_steps"]==0 and not (output/"child.safetensors").exists(),"refusal produced no child")
        if cold:dump(output/"cold.json",dict(status="NO_CHILD_REFUSED",report_sha256=sha(output/"report.json"),admission=False))
        return
    require(r["status"] in (("SOURCE_QUALIFIED","SOURCE_NOT_QUALIFIED") if cold else ("CONSTRUCTED",)),
            "exact phase and frozen source candidate")
    rec=r["construction"];f=output/"factors.safetensors";c=output/"child.safetensors"
    require(sha(f)==r["factor_file_sha256"] and sha(c)==rec["weight_file_sha256"],"exact saved source material")
    fs=load_file(str(f));cw=load_file(str(c))
    require(set(fs)=={"left","right"} and set(cw)=={"weight"} and
            {k:tensor_hash(v) for k,v in fs.items()}==r["factor_tensor_sha256"]
            and tensor_hash(cw["weight"])==rec["weight_tensor_sha256"],"exact tensor identities")
    arms={}
    for arm in ("parent","child"):
        m,t,info,name,module=source(expected=r["source"])
        if arm=="child":
            require(tuple(cw["weight"].shape)==tuple(module.weight.shape) and cw["weight"].dtype==module.weight.dtype,
                    "exact replacement shape/dtype")
            check=audit(bits(module.weight.detach()),fs["left"].numpy(),fs["right"].numpy(),bits(cw["weight"]))
            require(check==r["rounding_audit"],"exact same-host chunkwise material audit")
            with torch.no_grad():module.weight.copy_(cw["weight"])
            require(model_hash(m)==rec["state_sha256"],"independently reconstructed exact child")
        state=model_hash(m);arms[arm]=evaluate_rows(m,t,info,p["held"])
        require(model_hash(m)==state,"frozen held evaluation")
        del m,t,module;gc.collect()
    require([x["answer"]["prefix_sha256"] for x in arms["parent"]]==[x["answer"]["prefix_sha256"] for x in arms["child"]],
            "matched actual held prefixes")
    result=qualify(p["held"],arms["parent"],arms["child"])
    if cold:
        require(arms==r["arms"] and result==r["source_gate"],"independent exact native cold outputs")
        dump(output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(output/"report.json"),
                                    source_qualified=result["qualified"],native_calls=18,admission=False))
    else:
        r.update(status="SOURCE_QUALIFIED" if result["qualified"] else "SOURCE_NOT_QUALIFIED",
                 arms=arms,source_gate=result,source_qualified=result["qualified"],native_calls=18)
        dump(output/"report.json",r)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--phase",required=True,choices=("download-model","native-rounding","train","eval","cold"))
    p.add_argument("--task",choices=TASKS);p.add_argument("--output",type=Path);a=p.parse_args()
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="native-rounding":preflight_native(a.output)
    elif a.phase=="train":train(a.task,a.output)
    else:evaluate(a.task,a.output,a.phase=="cold")
