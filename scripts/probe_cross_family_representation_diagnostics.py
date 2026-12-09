"""Frozen representation diagnostics after dev248 negative transfer.

No candidate promotion. Model revisions and actual weight hashes unchanged.
All factorial cells are preregistered; no held-based choice or parameter tuning.
"""
import argparse
import gc
import json
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer
from probe_cross_family_prefix_bridge import PINS, ridge, apply, accuracy, digest
from probe_real_language_baselines import MODELS, sha_file, state_hash

LAYERS = (4,12,24)
POOLS = ("last","content_last","mean")
NEUTRAL = [f"The {n} {v}." for n in
    ("chemist","mechanic","dancer","clerk","captain","student","guard","plumber")
    for v in ("packed a suitcase","sorted the papers","turned a handle","crossed a field",
              "moved a chair","picked up a coin","entered a hall","checked a map",
              "read a letter","filled a bottle","heard a bell","opened a drawer")]
DOMAIN = [f"The feedback on the {n} was {a}." for n in
    ("lecture","market","tour","match","clinic","workshop","festival","museum")
    for a in ("amazing","enriching","satisfying","refreshing","marvelous","outstanding",
              "repulsive","abysmal","dismal","unacceptable","wretched","unbearable")]
# No labels are provided to either anchor fit. Separate alignment diagnostics
# use 24 unique texts, not a held sentiment label.
ALIGN = [f"A {n} {v}." for n in ("fox","rabbit","deer","squirrel","goose","owl")
    for v in ("rested near a pond","ran across the grass","hid under a tree","watched the sky")]
def labeled(template, nouns, pos, neg):
    return [(template.format(n=n,a=a),y) for n in nouns
            for y,words in ((1,pos),(-1,neg)) for a in words]
TRAIN = labeled("The {n} seemed {a}.", ("cafeteria","gallery","resort","performance"),
    ("admirable","exceptional","fabulous","rewarding","magnificent","terrific"),
    ("inferior","tedious","offensive","lamentable","disagreeable","unsatisfactory"))
HELD = labeled("In my view, the {n} felt {a}.", ("show","journey","seminar","restaurant"),
    ("glorious","enchanting","inspiring","remarkable","gratifying","superlative"),
    ("execrable","distressing","deplorable","dreary","intolerable","objectionable"))
PARTS = {"neutral":NEUTRAL,"domain":DOMAIN,"align":ALIGN,
         "train":[t for t,y in TRAIN],"held":[t for t,y in HELD]}
assert len({t for p in PARTS.values() for t in p})==sum(map(len,PARTS.values()))


def capture(name):
    model_id,revision=MODELS[name]
    folder=Path(snapshot_download(model_id,revision=revision,allow_patterns=[
        "config.json","generation_config.json","tokenizer.json","tokenizer_config.json",
        "special_tokens_map.json","merges.txt","vocab.json","model.safetensors","README.md","LICENSE*"]))
    if folder.name!=revision or sha_file(folder/"model.safetensors")!=PINS[name]:
        raise RuntimeError("model pin mismatch")
    tokenizer=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False,use_fast=True)
    if not tokenizer.is_fast: raise RuntimeError("fast offset-aware tokenizer required")
    if tokenizer.pad_token_id is None: tokenizer.pad_token=tokenizer.eos_token
    tokenizer.padding_side="right"
    model=AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,
        trust_remote_code=False,use_safetensors=True,dtype=torch.float32,attn_implementation="eager").eval()
    model.requires_grad_(False)
    before=state_hash(model)
    features={}; token_info={}
    for part,texts in PARTS.items():
        accum={(l,p):[] for l in LAYERS for p in POOLS}
        rows=[]
        for start in range(0,len(texts),8):
            batch_text=texts[start:start+8]
            batch=tokenizer(batch_text,padding=True,return_tensors="pt",
                            return_offsets_mapping=True,return_special_tokens_mask=True)
            offsets=batch.pop("offset_mapping")
            special=batch.pop("special_tokens_mask").bool()
            valid=batch["attention_mask"].bool() & ~special & (offsets[:,:,1]>offsets[:,:,0])
            content=torch.zeros_like(valid)
            for i,t in enumerate(batch_text):
                for j,(a,b) in enumerate(offsets[i].tolist()):
                    content[i,j]=bool(valid[i,j]) and any(c.isalnum() for c in t[a:b])
            if not torch.all(content.any(1)) or not torch.all(valid.any(1)):
                raise RuntimeError("missing content tokens")
            positions=torch.arange(valid.shape[1]).expand_as(valid)
            last=positions.masked_fill(~valid,-1).max(1).values
            clast=positions.masked_fill(~content,-1).max(1).values
            with torch.inference_mode():
                states=model.model(**batch,use_cache=False,output_hidden_states=True).hidden_states
                for l in LAYERS:
                    h=states[l].double()
                    for pool,v in (("last",h[torch.arange(len(last)),last]),
                        ("content_last",h[torch.arange(len(last)),clast]),
                        ("mean",(h*valid.unsqueeze(-1)).sum(1)/valid.sum(1,keepdim=True))):
                        accum[(l,pool)].append(v.clone())
            for i,t in enumerate(batch_text):
                rows.append({"text":t,"tokens":int(valid[i].sum()),"last_offset":offsets[i,last[i]].tolist(),
                    "content_last_offset":offsets[i,clast[i]].tolist(),
                    "same_position":bool(last[i]==clast[i])})
            del states
        features[part]={k:torch.cat(v) for k,v in accum.items()}
        token_info[part]=rows
    after=state_hash(model)
    if before!=after: raise RuntimeError("source changed")
    del model,tokenizer
    gc.collect()
    return features,{"model":model_id,"revision":revision,"weight_sha256":PINS[name],
                     "state_sha256":before,"unchanged":True,"tokenization":token_info}


def cka(x,y):
    # centered linear kernel alignment, invariant to isotropic scaling/rotation
    a=x-x.mean(0); b=y-y.mean(0); g=a@a.T; h=b@b.T
    den=torch.linalg.norm(g)*torch.linalg.norm(h)
    return float((g*h).sum()/den) if den>0 else None


def alignment(pred,target):
    # Pair retrieval on separate texts: standardized by held target mean solely
    # for the diagnostic metric (not fed back into a fit or classification).
    mean=target.mean(0)
    p=torch.nn.functional.normalize(pred-mean,dim=1)
    t=torch.nn.functional.normalize(target-mean,dim=1)
    sim=p@t.T
    ranks=(sim>sim.diag()[:,None]).sum(1)+1
    # Ties pessimistically count against a candidate.
    ranks=(sim>=sim.diag()[:,None]).sum(1)
    return {"top1":int((ranks==1).sum()),"mrr":float((1/ranks.double()).mean()),
            "cosine":float(sim.diag().mean())}


def run_direction(donor,receiver,features):
    d,r=features[donor],features[receiver]
    y=torch.tensor([v for _,v in TRAIN],dtype=torch.float64).reshape(-1,1)
    yh=torch.tensor([v for _,v in HELD],dtype=torch.float64).reshape(-1,1)
    rows=[]
    for layer in LAYERS:
        for pool in POOLS:
            key=(layer,pool)
            source=ridge(d["train"][key],y)
            own=ridge(r["train"][key],y)
            ds=apply(source,d["held"][key])
            rs=apply(own,r["held"][key])
            for domain in ("neutral","domain"):
                xa,ya=r[domain][key],d[domain][key]
                bridge=ridge(xa,ya)
                shuffled=ridge(xa,ya[torch.randperm(len(ya),generator=torch.Generator().manual_seed(249))])
                # All fits frozen before classification scoring; no held selection.
                p=apply(source,apply(bridge,r["held"][key]))
                s=apply(source,apply(shuffled,r["held"][key]))
                counts={"donor":accuracy(ds,yh),"receiver":accuracy(rs,yh),
                        "transfer":accuracy(p,yh),"shuffle":accuracy(s,yh)}
                rows.append({"layer":layer,"pool":pool,"anchors":domain,"counts":counts,
                    "alignment":alignment(apply(bridge,r["align"][key]),d["align"][key]),
                    "shuffled_alignment":alignment(apply(shuffled,r["align"][key]),d["align"][key]),
                    "alignment_cka":cka(r["align"][key],d["align"][key]),
                    "scores":{"donor":ds.flatten().tolist(),"receiver":rs.flatten().tolist(),
                              "transfer":p.flatten().tolist(),"shuffle":s.flatten().tolist()},
                    "diagnostic_gate":counts["donor"]>=36 and counts["transfer"]>=36
                                      and counts["transfer"]>=counts["shuffle"]+8})
    return rows


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    report={"contract":"dev249-frozen-representation-diagnostic-v1",
            "cohort_hash":digest([PARTS,TRAIN,HELD]),"counts":{k:len(v) for k,v in PARTS.items()},
            "layers":LAYERS,"pools":POOLS,"labels":[y for t,y in HELD],
            "models":{},"directions":{},"full_assimilation_pass":False,
            "original_weight_updates":0,"promotion":False}
    try:
        torch.set_num_threads(2);torch.manual_seed(249)
        features={}
        for name in ("qwen","smol"):
            features[name],report["models"][name]=capture(name)
        for donor,receiver in (("qwen","smol"),("smol","qwen")):
            report["directions"][donor+"->"+receiver]=run_direction(donor,receiver,features)
        report["status"]="COMPLETED"
    except Exception as exc:
        report["status"]="FAILED";report["error"]=type(exc).__name__+": "+str(exc)
        raise
    finally:
        (args.output/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")

if __name__=="__main__":
    main()
