"""Independent local readout learned on the exact exported Granite sparse prefix.

No full source checkpoint access. Task: temporal ordering of two mentioned
entities, relative to their textual order; zero means unspecified.
"""
import argparse
import hashlib
import json
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file
from transformers import AutoConfig,AutoTokenizer
from probe_granite_sparse_fragment import make_prefix
from probe_bootstrap_family_comparison import model_hash
from probe_real_language_baselines import sha_file
from probe_cross_family_prefix_bridge import ridge,apply,digest
from probe_cold_operation_qualification import batch_encode,features,labels,dump,NativeOperation
from probe_cold_prefix_confirmation import fit_tensors,load_fit
from probe_operation_representation import metrics
from vibeweights.environment import Environment,Signal,Limits

PREFIX="d2af400b1c0098455e68852b4f5778d04b4c0175bb0a7ee28590a640154270d0"
WEIGHTS="f4a196044d18e1c56747d47e099d04ba5e873005a19777cc93b0e3867b8224a1"
CLASSES=(-1,0,1)
TRAIN_TEMPLATES=(
 ("{a} occurs before {b}.",1),("{a} occurs after {b}.",-1),
 ("{a} must be completed before {b} starts.",1),("{a} starts only once {b} is complete.",-1),
 ("{a} is scheduled earlier than {b}.",1),("{a} is scheduled later than {b}.",-1),
 ("{a} precedes {b} in the plan.",1),("{a} follows {b} in the plan.",-1),
 ("{a} and {b} can occur in either order.",0),("{a} and {b} have no required order.",0),
 ("{a} and {b} take place simultaneously.",0),("{a} and {b} are listed without times.",0))
HELD_TEMPLATES=(
 ("{a} is followed by {b}.",1),("{a} is preceded by {b}.",-1),
 ("{a} ends prior to the beginning of {b}.",1),("{a} begins subsequent to the completion of {b}.",-1),
 ("{a} must come ahead of {b}.",1),("{a} must come behind {b}.",-1),
 ("{a} happens first and {b} second.",1),("{a} happens second and {b} first.",-1),
 ("{a} might happen ahead of {b} or behind it; either is allowed.",0),
 ("{a} and {b} are equally scheduled in time.",0),
 ("{a} and {b} are named, but their timing is undecided.",0),
 ("{a} and {b} both need completion; no relative timing is specified.",0))
def cohort(entities,templates):
    return [(t.format(a=a,b=b),y) for a,b in entities for t,y in templates]
TRAIN=cohort((("Inspection 17","Repair 28"),("Loading 4","Dispatch 35"),("Task 12","Task 39"),
              ("Phase 23","Phase 11"),("Event 7","Event 46"),("Operation 8","Operation 31"),
              ("Delivery 32","Delivery 18"),("Test 6","Test 41")),TRAIN_TEMPLATES)
HELD=cohort((("Calibration 52","Assembly 9"),("Journey 15","Meeting 60"),
             ("Procedure 44","Procedure 3"),("Activity 26","Activity 58")),HELD_TEMPLATES)
STRESS=[("First comes installation 47, then inspection 13.",1),
        ("Last comes installation 47, before it inspection 13.",-1),
        ("The order of review 62 and review 21 is unknown.",0),
        ("Repair 14 takes place first; calibration 38 comes second.",1),
        ("Repair 14 takes place second; calibration 38 comes first.",-1),
        ("Repair 14 and calibration 38 can overlap; no strict order is required.",0),
        ("Trial 19 is the predecessor of trial 54.",1),
        ("Trial 19 is the successor of trial 54.",-1),
        ("Trial 19 and trial 54 have the same planned start time.",0),
        ("Loading 2 is earlier, unloading 63 later.",1),
        ("Loading 2 is later, unloading 63 earlier.",-1),
        ("Loading 2 and unloading 63 are mentioned without any timing information.",0)]
COHORT=digest([TRAIN,HELD,STRESS])
assert len(set(t for t,y in TRAIN+HELD+STRESS))==len(TRAIN+HELD+STRESS)

def load_package(root):
    package=root/"package"
    report=json.loads((root/"export.json").read_text(encoding="utf-8"))
    cold=json.loads((root/"cold.json").read_text(encoding="utf-8"))
    if report["prefix_state_sha256"]!=PREFIX or not cold["structural_pass"] or sha_file(package/"fragment.safetensors")!=WEIGHTS:
        raise RuntimeError("exact qualified structural package required")
    if {str(p.relative_to(package)):sha_file(p) for p in sorted(package.rglob("*")) if p.is_file()}!=report["package_manifest"]:
        raise RuntimeError("package manifest mismatch")
    cfg=AutoConfig.from_pretrained(package,local_files_only=True,trust_remote_code=False)
    if cfg.num_hidden_layers!=2 or cfg.num_local_experts!=32 or cfg.num_experts_per_tok!=8:
        raise RuntimeError("unexpected sparse ABI")
    p=make_prefix(cfg)
    p.load_state_dict(load_file(str(package/"fragment.safetensors")),strict=True)
    if model_hash(p)!=PREFIX:raise RuntimeError("prefix identity mismatch")
    tok=AutoTokenizer.from_pretrained(package,local_files_only=True,trust_remote_code=False,use_fast=True)
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    tok.padding_side="right"
    return p,tok

def bow(ids):
    # Fixed order-insensitive token count comparator. No answer lookup.
    x=torch.zeros(512,dtype=torch.float64)
    for i in ids:
        bucket=int.from_bytes(hashlib.sha256(str(i).encode()).digest()[:4],"little")%512
        x[bucket]+=1
    return x

def token_payload(tok,text):
    b,pos=batch_encode(tok,[text])
    return int(pos[0]),b["input_ids"][0].tolist()

def prepare(root,out):
    out.mkdir(parents=True,exist_ok=False)
    p,tok=load_package(root)
    x=features(p,tok,[t for t,y in TRAIN]);y=labels(TRAIN)
    perm=torch.randperm(len(TRAIN),generator=torch.Generator().manual_seed(258))
    bag=torch.stack([bow(token_payload(tok,t)[1]) for t,_ in TRAIN])
    fits={"operation":ridge(x,y),"shuffle":ridge(x,y[perm]),"bow":ridge(bag,y)}
    if model_hash(p)!=PREFIX:raise RuntimeError("source changed")
    save_file(fit_tensors(fits),str(out/"heads.safetensors"))
    dump(out/"prepare.json",{"cohort":COHORT,"prefix_sha256":PREFIX,"heads_sha256":sha_file(out/"heads.safetensors"),
         "train_count":len(TRAIN),"held_encoded_during_prepare":False,"full_model_loaded":False})

def evaluate(root,out):
    prep=json.loads((out/"prepare.json").read_text(encoding="utf-8"))
    if prep["cohort"]!=COHORT or prep["prefix_sha256"]!=PREFIX or sha_file(out/"heads.safetensors")!=prep["heads_sha256"]:
        raise RuntimeError("head identity mismatch")
    p,tok=load_package(root);t=load_file(str(out/"heads.safetensors"))
    head=load_fit(t,"operation");shuffle=load_fit(t,"shuffle");bag=load_fit(t,"bow")
    results={}
    for part,data in (("held",HELD),("stress",STRESS)):
        rows=[]
        for text,y in data:
            pos,ids=token_payload(tok,text)
            expert=NativeOperation(p,head)
            env=Environment([expert],{("global","operation:answer"):lambda _,v:v==(y,)})
            result=env.run([Signal("global","operation:tokens",(pos,*ids))],
                          ("global","operation:answer"),limits=Limits(steps=3,rounds=3,signals=8))
            raw=[h["values"][0] for h in result["hypotheses"] if h["topic"]=="operation:answer"]
            if expert.calls!=1 or len(raw)!=1 or result["faults"]:raise RuntimeError("expert inference contract")
            sh=apply(shuffle,expert.feature);bs=apply(bag,bow(ids))
            rows.append({"text":text,"label":y,"prediction":raw[0],"scores":expert.scores,
                         "shuffle":CLASSES[int(sh.argmax())],"shuffle_scores":sh.tolist(),
                         "bow":CLASSES[int(bs.argmax())],"bow_scores":bs.tolist(),
                         "environment_status":result["status"],"environment_agrees":(result["status"]=="OK")== (raw[0]==y),
                         "native_prefix_calls":expert.calls})
        results[part]={"metrics":metrics([r["prediction"] for r in rows],data),
                       "shuffle_metrics":metrics([r["shuffle"] for r in rows],data),
                       "bow_metrics":metrics([r["bow"] for r in rows],data),"rows":rows}
    h=results["held"];s=results["stress"]
    m=h["metrics"];unchanged=model_hash(p)==PREFIX
    gate=unchanged and m["correct"]>=42 and m["per_class"]["0"]>=14 and m["false_commit"]<=2 and m["correct"]>=h["shuffle_metrics"]["correct"]+12 and m["correct"]>=h["bow_metrics"]["correct"]+6 and s["metrics"]["correct"]>=9 and all(r["environment_agrees"] for v in results.values() for r in v["rows"])
    dump(out/"report.json",{"contract":"dev258-granite-temporal-relation-qualification-v1","cohort":COHORT,
        "prefix_sha256":PREFIX,"prefix_unchanged":unchanged,"results":results,"bounded_gate":gate,
        "full_model_loaded":False,"full_assimilation_pass":False,"promotion":False})

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--package",type=Path,required=True);a.add_argument("--output",type=Path,required=True)
    a.add_argument("--phase",choices=("prepare","evaluate"),required=True);p=a.parse_args()
    torch.set_num_threads(2);torch.manual_seed(258)
    (prepare if p.phase=="prepare" else evaluate)(p.package,p.output)
if __name__=="__main__":main()
