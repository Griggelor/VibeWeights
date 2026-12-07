"""Preregistered two-family prefix bridge; actual weights, CPU, no model generation.

This measures a bounded feature/readout transfer, not autonomous language or
whole-model assimilation. The donor neural model is gone before receiver test.
"""
import argparse
import copy
import gc
import hashlib
import json
from pathlib import Path

import torch
from huggingface_hub import snapshot_download
from safetensors.torch import save_file
from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer
from probe_real_language_baselines import MODELS, sha_file, state_hash
from vibeweights.environment import Environment, Limits, Signal

PINS = {
    "qwen":"f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b",
    "smol":"e6bffe7435d7ddc10fd3b9a9efd429dafbacb1cb17015fb5562664e7532bf86e",
}
CUT = 4
# Anchor texts contain no labels and are disjoint from the classification task.
ANCHORS = [f"The {noun} {predicate}." for noun in
           ("sailor","baker","teacher","visitor","gardener","driver","painter",
            "pilot","librarian","runner","farmer","carpenter")
           for predicate in ("opened the window","walked along the road","carried a basket",
            "found a small key","waited near the bridge","closed the door",
            "looked at the clock","stood beside the river")]
TRAIN_POS = ("wonderful","excellent","pleasant","delightful","impressive","enjoyable")
TRAIN_NEG = ("awful","terrible","unpleasant","disappointing","horrible","dreadful")
HELD_POS = ("splendid","superb","charming","fantastic","lovely","brilliant")
HELD_NEG = ("appalling","abysmal","miserable","pathetic","atrocious","ghastly")
TRAIN = [(f"The review of the {obj} was {adj}.",label)
         for obj in ("meal","concert","hotel","book")
         for label,adjs in ((1,TRAIN_POS),(-1,TRAIN_NEG)) for adj in adjs]
HELD = [(f"Overall, I thought the {obj} was {adj}.",label)
        for obj in ("play","service","film","exhibition")
        for label,adjs in ((1,HELD_POS),(-1,HELD_NEG)) for adj in adjs]


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,
                                     separators=(",",":")).encode()).hexdigest()


def encode(prefix, tokenizer, texts):
    parts = []
    for i in range(0,len(texts),8):
        batch = tokenizer(texts[i:i+8],padding=True,return_tensors="pt")
        with torch.inference_mode():
            output = prefix(**batch,use_cache=False).last_hidden_state
            pos = batch["attention_mask"].sum(dim=1)-1
            parts.append(output[torch.arange(len(pos)),pos].double().clone())
    return torch.cat(parts)


def load_prefix(name):
    model_id, revision = MODELS[name]
    folder = Path(snapshot_download(model_id,revision=revision,
        allow_patterns=["config.json","generation_config.json","tokenizer.json",
                        "tokenizer_config.json","special_tokens_map.json","merges.txt",
                        "vocab.json","model.safetensors","README.md","LICENSE*"]))
    if folder.name != revision or sha_file(folder/"model.safetensors") != PINS[name]:
        raise RuntimeError("model snapshot or exact weight pin mismatch")
    tok = AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    tok.padding_side = "right"
    full = AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,
        trust_remote_code=False,use_safetensors=True,dtype=torch.float32,
        attn_implementation="eager").eval()
    config = copy.deepcopy(full.config)
    config.num_hidden_layers = CUT
    if isinstance(getattr(config,"layer_types",None),list):
        config.layer_types = config.layer_types[:CUT]
    prefix = AutoModel.from_config(config,trust_remote_code=False,
                                   attn_implementation="eager").eval()
    prefix.load_state_dict({k:full.model.state_dict()[k] for k in prefix.state_dict()},strict=True)
    prefix.norm = torch.nn.Identity()
    prefix.requires_grad_(False)
    separation = prefix.embed_tokens.weight.data_ptr()!=full.model.embed_tokens.weight.data_ptr()
    reference = []
    for text in ("A small boat reached the shore.","Der Regen fiel auf das Dach."):
        batch = tok(text,return_tensors="pt")
        with torch.inference_mode():
            expected = full.model(**batch,use_cache=False,output_hidden_states=True).hidden_states[CUT]
            actual = prefix(**batch,use_cache=False).last_hidden_state
        reference.append({"text":text,"exact":bool(torch.equal(expected,actual)),
                          "max_abs_error":float((expected-actual).abs().max())})
    result = {"model":model_id,"revision":revision,"cut":CUT,
              "weights_sha256":PINS[name],"prefix_hash":state_hash(prefix),
              "prefix_parameters":sum(p.numel() for p in prefix.parameters()),
              "storage_separate":separation,"reference":reference}
    if not separation or not all(r["exact"] for r in reference):
        raise RuntimeError("prefix original-interface reconstruction failed: "+str(result))
    del full, expected, actual
    gc.collect()
    return prefix,tok,result


def ridge(x,y):
    # Fixed regularization, no held labels or hyperparameter search.
    xm,ym = x.mean(dim=0),y.mean(dim=0)
    xc,yc = x-xm,y-ym
    gram = xc@xc.T
    penalty = .1*float(gram.diag().mean())
    if not penalty>0:
        raise RuntimeError("zero feature variance")
    w = xc.T@torch.linalg.solve(gram+penalty*torch.eye(len(x),dtype=x.dtype),yc)
    return (xm,ym,w)


def apply(fit,x):
    xm,ym,w = fit
    return (x-xm)@w+ym


def accuracy(scores,labels):
    return int(((scores.reshape(-1)>0)==(labels.reshape(-1)>0)).sum())


class BridgeReadout:
    id = "cross-family-bridge"
    def __init__(self, bridge, readout):
        self.bridge,self.readout = bridge,readout
    def relevant(self,snapshot):
        return any(s.topic=="bridge:input" for s in snapshot)
    def forward(self,snapshot):
        x = next(s.values for s in snapshot if s.topic=="bridge:input")
        score = float(apply(self.readout,apply(self.bridge,torch.tensor(x,dtype=torch.float64))).item())
        return (Signal("global","bridge:answer",(1 if score>0 else -1,)),)


def environment_check(features, labels, bridge, readout):
    # Evaluator is outside the expert: held label only verifies its proposal.
    results = []
    for x,label in zip(features,labels):
        expected = int(label.item())
        env = Environment([BridgeReadout(bridge,readout)],
                          {("global","bridge:answer"):lambda _,v:v==(expected,)})
        out = env.run([Signal("global","bridge:input",tuple(x.tolist()))],
                      ("global","bridge:answer"),limits=Limits(steps=2,rounds=2,signals=4))
        results.append({"expected":expected,"status":out["status"],"faults":out["faults"]})
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--donor",choices=MODELS,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    receiver = "smol" if args.donor=="qwen" else "qwen"
    report = {"contract":"dev248-prefix-bridge-transfer-v1","donor":args.donor,
              "receiver":receiver,"anchor_count":len(ANCHORS),"train_count":len(TRAIN),
              "held_count":len(HELD),"cohort_hash":digest([ANCHORS,TRAIN,HELD]),
              "full_assimilation_pass":False,"full_dl1_pass":False,"weight_updates_originals":0,
              "gate":"source >=36/48 and bridge >=36/48 and bridge >= shuffled+8 and exact environment agreement"}
    try:
        torch.set_num_threads(2)
        torch.manual_seed(248)
        train_texts,train_labels = zip(*TRAIN)
        held_texts,held_labels = zip(*HELD)
        y = torch.tensor(train_labels,dtype=torch.float64).reshape(-1,1)
        yh = torch.tensor(held_labels,dtype=torch.float64).reshape(-1,1)
        donor,tok,info = load_prefix(args.donor)
        report["donor_prefix"] = info
        donor_anchor = encode(donor,tok,ANCHORS)
        donor_train = encode(donor,tok,list(train_texts))
        donor_head = ridge(donor_train,y)
        source_scores = apply(donor_head,encode(donor,tok,list(held_texts)))
        report["donor_unchanged"] = state_hash(donor)==info["prefix_hash"]
        del donor,tok,donor_train
        gc.collect()
        # Donor prefix and full source model no longer exist. Only paired
        # unlabeled anchor features and independently learned readout remain.
        target,tok,info = load_prefix(receiver)
        report["receiver_prefix"] = info
        target_anchor = encode(target,tok,ANCHORS)
        target_train = encode(target,tok,list(train_texts))
        bridge = ridge(target_anchor,donor_anchor)
        shuffled = ridge(target_anchor,donor_anchor[torch.randperm(len(donor_anchor),
                            generator=torch.Generator().manual_seed(248))])
        target_head = ridge(target_train,y)
        del donor_anchor,target_anchor,target_train
        # Held receiver inputs are only encoded after bridge and heads frozen.
        target_held = encode(target,tok,list(held_texts))
        scores = apply(donor_head,apply(bridge,target_held))
        shuffled_scores = apply(donor_head,apply(shuffled,target_held))
        own_scores = apply(target_head,target_held)
        report["receiver_unchanged"] = state_hash(target)==info["prefix_hash"]
        environment = environment_check(target_held,yh,bridge,donor_head)
        counts = {"donor_own":accuracy(source_scores,yh),"transferred":accuracy(scores,yh),
                  "shuffled":accuracy(shuffled_scores,yh),"receiver_supervised":accuracy(own_scores,yh),
                  "constant":int((yh<0).sum())}
        report["counts"] = counts
        report["environment"] = environment
        report["environment_agrees"] = sum(x["status"]=="OK" and not x["faults"] for x in environment)==counts["transferred"]
        report["scores"] = {"labels":held_labels,"donor":source_scores.flatten().tolist(),
                           "bridge":scores.flatten().tolist(),"shuffled":shuffled_scores.flatten().tolist(),
                           "receiver":own_scores.flatten().tolist()}
        report["bounded_transfer_pass"] = bool(report["donor_unchanged"] and report["receiver_unchanged"]
            and counts["donor_own"]>=36 and counts["transferred"]>=36
            and counts["transferred"]>=counts["shuffled"]+8 and report["environment_agrees"])
        tensors = {}
        for name,fit in (("donor_head",donor_head),("bridge",bridge),
                         ("shuffled",shuffled),("receiver_head",target_head)):
            for key,t in zip(("input_mean","output_mean","weight"),fit):
                tensors[name+"."+key] = t.detach().contiguous().clone()
        save_file(tensors,str(args.output/"learned.safetensors"))
        report["learned_file_sha256"] = sha_file(args.output/"learned.safetensors")
        report["status"] = "COMPLETED"
    except Exception as exc:
        report["status"] = "FAILED"
        report["error"] = type(exc).__name__+": "+str(exc)
        raise
    finally:
        (args.output/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")


if __name__=="__main__":
    main()
