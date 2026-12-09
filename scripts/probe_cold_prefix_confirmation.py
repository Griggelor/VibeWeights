"""Independent confirmation of compact layer-4, content-last transfer.

Prepare fits on separate anchors/train only. Cold evaluate loads receiver
fragment tensors directly from the pinned checkpoint, never the donor model.
The target-side supervised comparator is not used by transferred readout.
"""
import argparse
import gc
import json
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import save_file, load_file
from transformers import AutoConfig, AutoModel, AutoTokenizer
from probe_cross_family_prefix_bridge import PINS, CUT, load_prefix, ridge, apply, accuracy, digest, environment_check
from probe_real_language_baselines import MODELS, sha_file, state_hash

ANCHOR_POS=("captivating","invigorating","sublime","flawless","stunning","ravishing")
ANCHOR_NEG=("obnoxious","unappealing","detestable","odious","vile","loathsome")
ANCHORS=[(f"I found the {n} quite {a}.",y) for n in
         ("documentary","cruise","buffet","reception","recital","portrait","cottage","stadium")
         for y,words in ((1,ANCHOR_POS),(-1,ANCHOR_NEG)) for a in words]
NEUTRAL=[f"The {n} {v}." for n in ("tailor","surgeon","cashier","editor","porter","athlete","plasterer","sculptor")
         for v in ("lifted a box","folded a blanket","watched a bird","crossed a courtyard",
                   "turned a page","washed a cup","drew a circle","rang a bell",
                   "tied a rope","picked a flower","carried a lamp","counted the stones")]
TRAIN=[(f"My impression of the {n} was {a}.",y)
       for n in ("banquet","opera","hostel","presentation")
       for y,words in ((1,("impeccable","stellar","sensational","exquisite","heartwarming","joyful")),
                       (-1,("lousy","rotten","horrendous","disastrous","abominable","shameful"))) for a in words]
HELD_POS=("masterful","breathtaking","fascinating","uplifting","radiant","phenomenal")
HELD_NEG=("repellent","disgusting","unforgivable","despicable","depressing","gruesome")
HELD=[(f"{template.format(n=n,a=a)}.",y)
      for n,template in (("broadcast","To me the {n} was {a}"),("expedition","The {n} struck me as {a}"),
                         ("reunion","I remember the {n} as {a}"),("showcase","All in all the {n} was {a}"))
      for y,words in ((1,HELD_POS),(-1,HELD_NEG)) for a in words]
STRESS=[(f"The {n} was not {a}.",-y) for n in ("broadcast","showcase")
        for y,words in ((1,HELD_POS[:4]),(-1,HELD_NEG[:4])) for a in words]
COHORT=digest([ANCHORS,NEUTRAL,TRAIN,HELD,STRESS])
assert len({t for t,y in ANCHORS+TRAIN+HELD+STRESS}|set(NEUTRAL))==len(ANCHORS+TRAIN+HELD+STRESS)+len(NEUTRAL)


def encode_content(prefix,tok,texts):
    parts=[]
    for start in range(0,len(texts),8):
        chunk=texts[start:start+8]
        b=tok(chunk,padding=True,return_tensors="pt",return_offsets_mapping=True,return_special_tokens_mask=True)
        off=b.pop("offset_mapping");special=b.pop("special_tokens_mask").bool()
        valid=b["attention_mask"].bool() & ~special
        for i,t in enumerate(chunk):
            for j,(a,z) in enumerate(off[i].tolist()):
                valid[i,j]=bool(valid[i,j]) and any(c.isalnum() for c in t[a:z])
        if not bool(valid.any(1).all()): raise RuntimeError("content token missing")
        idx=torch.arange(valid.shape[1]).expand_as(valid).masked_fill(~valid,-1).max(1).values
        with torch.inference_mode():
            h=prefix(**b,use_cache=False).last_hidden_state
            parts.append(h[torch.arange(len(idx)),idx].double().clone())
    return torch.cat(parts)


def xy(data):
    return [t for t,y in data],torch.tensor([y for t,y in data],dtype=torch.float64).reshape(-1,1)


def fit_tensors(fits):
    return {f"{name}.{key}":t.detach().clone().contiguous() for name,fit in fits.items()
            for key,t in zip(("input_mean","output_mean","weight"),fit)}


def load_fit(tensors,name):
    return tuple(tensors[f"{name}.{k}"] for k in ("input_mean","output_mean","weight"))


def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")


def prepare(donor,receiver,folder):
    folder.mkdir(parents=True,exist_ok=False)
    train,y=xy(TRAIN); held,yh=xy(HELD); stress,ys=xy(STRESS)
    anchors,_=xy(ANCHORS)
    d,dt,di=load_prefix(donor)
    da=encode_content(d,dt,anchors); dn=encode_content(d,dt,NEUTRAL)
    dh=ridge(encode_content(d,dt,train),y)
    source=apply(dh,encode_content(d,dt,held))
    source_stress=apply(dh,encode_content(d,dt,stress))
    if state_hash(d)!=di["prefix_hash"]:raise RuntimeError("donor changed")
    del d,dt
    gc.collect()
    r,rt,ri=load_prefix(receiver)
    ra=encode_content(r,rt,anchors);rn=encode_content(r,rt,NEUTRAL)
    rh=ridge(encode_content(r,rt,train),y)
    # Within-class control deliberately uses evaluator labels only to permute
    # donors within the anchor classes. It does not enter the actual fit.
    within=torch.arange(len(ANCHORS))
    for label in (-1,1):
        ids=torch.tensor([i for i,(_,y) in enumerate(ANCHORS) if y==label])
        within[ids]=ids.roll(7)
    perm=torch.randperm(len(ANCHORS),generator=torch.Generator().manual_seed(251))
    fits={"donor_head":dh,"receiver_head":rh,"paired":ridge(ra,da),
          "shuffle":ridge(ra,da[perm]),"within":ridge(ra,da[within]),"neutral":ridge(rn,dn)}
    if state_hash(r)!=ri["prefix_hash"]:raise RuntimeError("receiver changed")
    del r,rt
    save_file(fit_tensors(fits),str(folder/"learned.safetensors"))
    report={"contract":"dev251-cold-prefix-confirmation-v1","stage":"PREPARED",
            "donor":donor,"receiver":receiver,"cohort_hash":COHORT,"donor_prefix":di,
            "receiver_prefix":ri,"learned_sha256":sha_file(folder/"learned.safetensors"),
            "source_scores":source.flatten().tolist(),"source_stress_scores":source_stress.flatten().tolist(),
            "train_count":len(TRAIN),"anchor_count":len(ANCHORS),"neutral_count":len(NEUTRAL),
            "held_count":len(HELD),"stress_count":len(STRESS),"receiver_held_encoded_during_prepare":False,
            "original_weight_updates":0}
    dump(folder/"prepare.json",report)


def direct_receiver_prefix(name,expected):
    """Cold reconstruction by selectively reading only named prefix tensors."""
    model_id,revision=MODELS[name]
    folder=Path(snapshot_download(model_id,revision=revision,allow_patterns=[
        "config.json","generation_config.json","tokenizer.json","tokenizer_config.json",
        "special_tokens_map.json","merges.txt","vocab.json","model.safetensors","README.md","LICENSE*"]))
    if folder.name!=revision or sha_file(folder/"model.safetensors")!=PINS[name]:
        raise RuntimeError("receiver weight pin")
    cfg=AutoConfig.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    cfg.num_hidden_layers=CUT
    if isinstance(getattr(cfg,"layer_types",None),list):cfg.layer_types=cfg.layer_types[:CUT]
    prefix=AutoModel.from_config(cfg,trust_remote_code=False,attn_implementation="eager",dtype=torch.float32).float().eval()
    prefix.norm=torch.nn.Identity()
    wanted=list(prefix.state_dict())
    with safe_open(str(folder/"model.safetensors"),framework="pt",device="cpu") as f:
        keys=set(f.keys())
        if any("model."+k not in keys for k in wanted):raise RuntimeError("receiver prefix tensor missing")
        # No full AutoModelForCausalLM, no LM head or later layer loaded.
        prefix.load_state_dict({"{}".format(k):f.get_tensor("model."+k).float() for k in wanted},strict=True)
    prefix.requires_grad_(False)
    if any(t.is_floating_point() and t.dtype!=torch.float32 for t in prefix.state_dict().values()):
        raise RuntimeError("cold receiver precision mismatch")
    if state_hash(prefix)!=expected:raise RuntimeError("cold prefix hash mismatch")
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False,use_fast=True)
    if not tok.is_fast:raise RuntimeError("offset-aware tokenizer required")
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    tok.padding_side="right"
    return prefix,tok,len(wanted)


def evaluate(donor,receiver,folder):
    prepared=json.loads((folder/"prepare.json").read_text(encoding="utf-8"))
    if (prepared["donor"],prepared["receiver"],prepared["cohort_hash"])!=(donor,receiver,COHORT):
        raise RuntimeError("prepared identity mismatch")
    if sha_file(folder/"learned.safetensors")!=prepared["learned_sha256"]:raise RuntimeError("learned hash mismatch")
    tensors=load_file(str(folder/"learned.safetensors"))
    expected=prepared["receiver_prefix"]["prefix_hash"]
    prefix,tok,read_count=direct_receiver_prefix(receiver,expected)
    results={}
    for part,data in (("held",HELD),("negation_stress",STRESS)):
        texts,labels=xy(data)
        features=encode_content(prefix,tok,texts)
        dh=load_fit(tensors,"donor_head")
        scores={name:apply(dh,apply(load_fit(tensors,name),features))
                for name in ("paired","shuffle","within","neutral")}
        scores["receiver_supervised"]=apply(load_fit(tensors,"receiver_head"),features)
        scores["donor_own"]=torch.tensor(prepared["source_scores" if part=="held" else "source_stress_scores"],dtype=torch.float64)
        counts={k:accuracy(v,labels) for k,v in scores.items()}
        env=environment_check(features,labels,load_fit(tensors,"paired"),dh)
        matches=[(r["status"]=="OK" and not r["faults"])==bool((s>0)==(y>0))
                 for r,s,y in zip(env,scores["paired"].flatten(),labels.flatten())]
        results[part]={"counts":counts,"labels":labels.flatten().tolist(),
                       "scores":{k:v.flatten().tolist() for k,v in scores.items()},
                       "environment":env,"environment_exact_agreement":all(matches)}
    unchanged=state_hash(prefix)==expected
    h=results["held"];c=h["counts"]
    passed=bool(unchanged and h["environment_exact_agreement"] and c["donor_own"]>=36
                and c["paired"]>=36 and c["paired"]>=c["shuffle"]+8)
    dump(folder/"report.json",{"contract":prepared["contract"],"status":"COMPLETED","cohort_hash":COHORT,
         "donor":donor,"receiver":receiver,"receiver_prefix_hash":expected,"receiver_tensor_count":read_count,
         "receiver_unchanged":unchanged,"donor_model_loaded_in_evaluate":False,"full_receiver_loaded_in_evaluate":False,
         "learned_sha256":prepared["learned_sha256"],"results":results,
         "bounded_transfer_pass":passed,"paired_advantage_over_within":c["paired"]-c["within"],
         "full_assimilation_pass":False,"full_dl1_pass":False,"promotion":False})


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--donor",choices=MODELS,required=True)
    p.add_argument("--phase",choices=("prepare","evaluate"),required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(251)
    receiver="smol" if a.donor=="qwen" else "qwen"
    (prepare if a.phase=="prepare" else evaluate)(a.donor,receiver,a.output)

if __name__=="__main__":
    main()
