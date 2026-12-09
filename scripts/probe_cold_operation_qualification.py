"""Cold independently reconstructed operation experts, with actual prefix inference
inside the existing Environment expert callback. No full model in evaluate."""
import argparse
import copy
import gc
import json
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import save_file,load_file
from transformers import AutoConfig,AutoModel,AutoModelForCausalLM,AutoTokenizer
from probe_cross_family_prefix_bridge import PINS,ridge,apply,digest
from probe_real_language_baselines import MODELS,sha_file,state_hash
from probe_operation_representation import metrics
from probe_cold_prefix_confirmation import fit_tensors,load_fit
from vibeweights.environment import Environment,Signal,Limits

CUTS={"qwen":12,"smol":24}
CLASSES=(-1,0,1)
TRAIN=[]
for noun in ("vector","index","phase","sequence","flag","coordinate"):
    for a,b in (("retain","invert"),("preserve","reverse"),("maintain","flip")):
        TRAIN.extend([(f"For this {noun}, {a} the current setting.",1),
                      (f"For this {noun}, {b} the current setting.",-1),
                      (f"Reject the request to {a} the {noun}; instead {b} it.",-1),
                      (f"Reject the request to {b} the {noun}; instead {a} it.",1),
                      (f"You may {a} or {b} the {noun}; there is no requirement.",0),
                      (f"Whether to {b} or {a} the {noun} remains undecided.",0)])
HELD=[]
for noun in ("amplitude","axis","bearing","trajectory","voltage","slope","offset","gradient"):
    HELD.extend([(f"Leave the {noun} in its original orientation.",1),
                 (f"Turn the {noun} to the opposite orientation.",-1),
                 (f"An instruction to keep the {noun} was withdrawn; use its opposite.",-1),
                 (f"An instruction to change the {noun} was withdrawn; keep it.",1),
                 (f"One suggestion was to keep the {noun} and another to reverse it; neither was chosen.",0),
                 (f"No operation has been authorized for the {noun}; decide later.",0)])
STRESS=[
 ("Cancel the plan to reverse the axis; leave it alone.",1),
 ("Cancel the plan to keep the slope; invert it.",-1),
 ("The flag must not be changed.",1),("The flag must be changed to its opposite.",-1),
 ("Reverse the voltage only if an unspecified condition is met; no other instruction is given.",0),
 ("The choice of whether to invert the offset is deferred.",0),
 ("Keep the original bearing rather than taking its opposite.",1),
 ("Take the opposite bearing rather than keeping the original.",-1),
 ("The gradient is recorded, but no operation is specified.",0),
 ("Both changing and preserving the phase are allowed.",0),
 ("Do not carry out the proposed reversal; preserve the setting.",1),
 ("Do not carry out the proposed preservation; reverse the setting.",-1)]
COHORT=digest([TRAIN,HELD,STRESS])
assert len(set(t for t,y in TRAIN+HELD+STRESS))==len(TRAIN+HELD+STRESS)

def folder_for(name):
    model_id,revision=MODELS[name]
    folder=Path(snapshot_download(model_id,revision=revision,allow_patterns=[
        "config.json","generation_config.json","tokenizer.json","tokenizer_config.json",
        "special_tokens_map.json","merges.txt","vocab.json","model.safetensors","README.md","LICENSE*"]))
    if folder.name!=revision or sha_file(folder/"model.safetensors")!=PINS[name]:
        raise RuntimeError("model pin mismatch")
    return folder

def tokenizer(folder):
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False,use_fast=True)
    if not tok.is_fast:raise RuntimeError("fast tokenizer required")
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    tok.padding_side="right"
    return tok

def prefix_from_config(cfg,cut):
    if cut>=cfg.num_hidden_layers:raise RuntimeError("intermediate boundary required")
    cfg=copy.deepcopy(cfg);cfg.num_hidden_layers=cut
    if isinstance(getattr(cfg,"layer_types",None),list):cfg.layer_types=cfg.layer_types[:cut]
    p=AutoModel.from_config(cfg,trust_remote_code=False,dtype=torch.float32,attn_implementation="eager").eval()
    p.norm=torch.nn.Identity();p.requires_grad_(False)
    if any(v.dtype!=torch.float32 for v in p.parameters()):raise RuntimeError("FP32 required")
    return p

def batch_encode(tok,texts):
    b=tok(texts,padding=True,return_tensors="pt",return_offsets_mapping=True,return_special_tokens_mask=True)
    off=b.pop("offset_mapping");special=b.pop("special_tokens_mask").bool()
    valid=b["attention_mask"].bool() & ~special & (off[:,:,1]>off[:,:,0])
    if not bool(valid.any(1).all()):raise RuntimeError("missing text token")
    pos=torch.arange(valid.shape[1]).expand_as(valid).masked_fill(~valid,-1).max(1).values
    return b,pos

def features(p,tok,texts):
    rows=[]
    for i in range(0,len(texts),8):
        b,pos=batch_encode(tok,texts[i:i+8])
        with torch.inference_mode():
            h=p(**b,use_cache=False).last_hidden_state
            rows.append(h[torch.arange(len(pos)),pos].double().clone())
    return torch.cat(rows)

def labels(data):
    return torch.tensor([[float(y==c) for c in CLASSES] for _,y in data],dtype=torch.float64)

def dump(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")

def prepare(name,out):
    out.mkdir(parents=True,exist_ok=False)
    folder=folder_for(name);tok=tokenizer(folder)
    model=AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
        use_safetensors=True,dtype=torch.float32,attn_implementation="eager").eval()
    model.requires_grad_(False);source=state_hash(model)
    prefix=prefix_from_config(model.config,CUTS[name])
    prefix.load_state_dict({k:model.model.state_dict()[k] for k in prefix.state_dict()},strict=True)
    parity=[]
    for text in ("A clock measures elapsed time.","Ein Messgerät wurde eingeschaltet."):
        b,_=batch_encode(tok,[text])
        with torch.inference_mode():
            old=model.model(**b,use_cache=False,output_hidden_states=True).hidden_states[CUTS[name]]
            new=prefix(**b,use_cache=False).last_hidden_state
        parity.append(bool(torch.equal(old,new)))
    if not all(parity) or state_hash(model)!=source:raise RuntimeError("prefix parity/source mismatch")
    del model,old,new;gc.collect()
    pin=state_hash(prefix)
    x=features(prefix,tok,[t for t,y in TRAIN]);y=labels(TRAIN)
    perm=torch.randperm(len(TRAIN),generator=torch.Generator().manual_seed(257))
    fits={"operation":ridge(x,y),"shuffle":ridge(x,y[perm])}
    if state_hash(prefix)!=pin:raise RuntimeError("prefix changed")
    save_file(fit_tensors(fits),str(out/"heads.safetensors"))
    dump(out/"prepare.json",{"model":name,"cut":CUTS[name],"cohort":COHORT,
        "prefix_sha256":pin,"source_sha256":source,"parity":parity,"parameters":sum(p.numel() for p in prefix.parameters()),
        "heads_sha256":sha_file(out/"heads.safetensors"),"held_encoded_during_prepare":False})

def direct_prefix(name,expected):
    folder=folder_for(name)
    p=prefix_from_config(AutoConfig.from_pretrained(folder,local_files_only=True,trust_remote_code=False),CUTS[name])
    with safe_open(str(folder/"model.safetensors"),framework="pt",device="cpu") as f:
        keys=set(f.keys());wanted=list(p.state_dict())
        if any("model."+k not in keys for k in wanted):raise RuntimeError("prefix tensor missing")
        p.load_state_dict({k:f.get_tensor("model."+k).float() for k in wanted},strict=True)
    if state_hash(p)!=expected:raise RuntimeError("cold prefix hash")
    return p,tokenizer(folder)

class NativeOperation:
    id="native-operation"
    def __init__(self,prefix,head):
        self.prefix=prefix;self.head=head;self.calls=0;self.feature=None;self.scores=None
    def relevant(self,snapshot):
        return any(s.scope=="global" and s.topic=="operation:tokens" for s in snapshot) and not any(s.topic=="operation:answer" for s in snapshot)
    def forward(self,snapshot):
        payload=next(s.values for s in snapshot if s.scope=="global" and s.topic=="operation:tokens")
        pos,*ids=payload
        if type(pos) is not int or not 0<=pos<len(ids) or any(type(i) is not int or not 0<=i<self.prefix.config.vocab_size for i in ids):
            raise RuntimeError("invalid token ABI")
        x=torch.tensor([ids],dtype=torch.long)
        with torch.inference_mode():
            h=self.prefix(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).last_hidden_state
            self.feature=h[0,pos].double().clone()
            scores=apply(self.head,self.feature)
        self.calls+=1;self.scores=scores.tolist()
        return (Signal("global","operation:answer",(CLASSES[int(scores.argmax())],)),)

def evaluate(name,out):
    prep=json.loads((out/"prepare.json").read_text(encoding="utf-8"))
    if prep["model"]!=name or prep["cohort"]!=COHORT or prep["cut"]!=CUTS[name] or sha_file(out/"heads.safetensors")!=prep["heads_sha256"]:
        raise RuntimeError("prepared identity mismatch")
    p,tok=direct_prefix(name,prep["prefix_sha256"])
    t=load_file(str(out/"heads.safetensors"));head=load_fit(t,"operation");shuffle=load_fit(t,"shuffle")
    results={}
    for part,data in (("held",HELD),("stress",STRESS)):
        rows=[]
        for text,y in data:
            b,pos=batch_encode(tok,[text]);ids=b["input_ids"][0].tolist()
            expert=NativeOperation(p,head)
            env=Environment([expert],{("global","operation:answer"):lambda _,v:v==(y,)})
            result=env.run([Signal("global","operation:tokens",(int(pos[0]),*ids))],
                          ("global","operation:answer"),limits=Limits(steps=3,rounds=3,signals=8))
            raw=[h["values"][0] for h in result["hypotheses"] if h["topic"]=="operation:answer"]
            if expert.calls!=1 or len(raw)!=1 or result["faults"]:raise RuntimeError("expert inference contract")
            sh=apply(shuffle,expert.feature)
            rows.append({"text":text,"label":y,"prediction":raw[0],"scores":expert.scores,
                         "shuffle":CLASSES[int(sh.argmax())],"shuffle_scores":sh.tolist(),
                         "environment_status":result["status"],"environment_agrees":(result["status"]=="OK")== (raw[0]==y),
                         "trace":result["trace"],"native_prefix_calls":expert.calls})
        actual=metrics([r["prediction"] for r in rows],data)
        control=metrics([r["shuffle"] for r in rows],data)
        results[part]={"metrics":actual,"shuffle_metrics":control,"rows":rows}
    h=results["held"]["metrics"];s=results["stress"]["metrics"];c=results["held"]["shuffle_metrics"]
    unchanged=state_hash(p)==prep["prefix_sha256"]
    gate=unchanged and h["correct"]>=42 and h["per_class"]["0"]>=14 and h["false_commit"]<=2 and h["correct"]>=c["correct"]+12 and s["correct"]>=9 and all(r["environment_agrees"] for v in results.values() for r in v["rows"])
    dump(out/"report.json",{"contract":"dev257-cold-operation-qualification-v1","model":name,"cohort":COHORT,
        "cut":CUTS[name],"prefix_unchanged":unchanged,"full_model_loaded_in_evaluate":False,"results":results,
        "bounded_gate":gate,"full_assimilation_pass":False,"promotion":False})

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--model",choices=CUTS,required=True);a.add_argument("--phase",choices=("prepare","evaluate"),required=True)
    a.add_argument("--output",type=Path,required=True);p=a.parse_args()
    torch.set_num_threads(2);torch.manual_seed(257)
    (prepare if p.phase=="prepare" else evaluate)(p.model,p.output)
if __name__=="__main__":main()
