"""Compare full native reference, independent full-forward head VJP, and cached operator.
No training, no held input, no automatic approval of a faster operator.
"""
import argparse
import time
from pathlib import Path
import torch
import torch.nn.functional as F
from safetensors.torch import save_file,load_file
from vibeweights.esa_gradient_reference import head_vjp,gradient_metrics,within_limits
from vibeweights.esa_matched_scope_cohort import manifest,PARENT,pin
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis,assert_source
from vibeweights.native_approximate_trajectory import RELATIVE_GRADIENT_LIMIT,COSINE_MIN
from vibeweights.dialogue_learning import require
from probe_esa_matched_scope_source import setup,source,practice_examples,dump,read,sha,license_copy
from probe_native_bootstrap_comparison import model_hash,tensor_hash

CONTRACT="esa2c-independent-gradient-reference-v1"
ROWS=("known-a","unknown-a")
MODES=("full-native","full-forward-vjp64","cached-fp32-backward")
CHUNK=2048

def forward(m,head,example):
    seen={}
    def capture(_m,args):
        require(not seen,"one actual native head call")
        seen["input"]=args[0]
    h=head.register_forward_pre_hook(capture)
    try:
        ids=example["input_ids"]
        logits=m(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits
    finally:h.remove()
    require("input" in seen and logits.dtype==head.weight.dtype
            and logits.shape[:2]==seen["input"].shape[:2],"actual native head shape/dtype")
    n=len(example["target_ids"])
    selected=logits[0,-n:]
    term=F.cross_entropy(selected.float(),example["target_ids"],reduction="sum")
    require(bool(torch.isfinite(term)),"finite actual CE")
    return selected,seen["input"],term

def gradient(m,cache,right,left,mode):
    start=time.monotonic();module=cache.module;head=cache.head
    h=module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@right)@left.T).to(y.dtype))
    total=sum(len(e["target_ids"]) for e in cache.examples)
    terms=[];hashes=[];parts=[]
    try:
        if mode=="full-native":
            for e in cache.examples:
                selected,_,term=forward(m,head,e)
                hashes.append(tensor_hash(selected.detach()));terms.append(term)
            loss=sum(terms)/total
            g=torch.autograd.grad(loss,left)[0]
        elif mode=="full-forward-vjp64":
            for e in cache.examples:
                selected,hidden,term=forward(m,head,e)
                hashes.append(tensor_hash(selected.detach()));terms.append(term.detach())
                # Independent full native forward, actual CE derivative and FP64
                # vocabulary VJP. The cached target-only operator is not called.
                lg=torch.autograd.grad(term/total,selected)[0]
                hg=torch.zeros_like(hidden)
                hg[0,-len(e["target_ids"]):]=head_vjp(lg,head.weight,CHUNK)
                parts.append(torch.autograd.grad(hidden,left,grad_outputs=hg)[0])
            loss=sum(terms)/total;g=sum(parts)
        elif mode=="cached-fp32-backward":
            for r in cache.rows:
                v=cache.target_logits(r,"target-fp32-backward")[0]
                hashes.append(tensor_hash(v.detach()))
                terms.append(F.cross_entropy(v.float(),r["targets"],reduction="sum"))
            loss=sum(terms)/total;g=torch.autograd.grad(loss,left)[0]
        else:raise ValueError("unknown probe mode")
    finally:h.remove()
    require(bool(torch.isfinite(g).all()) and bool(torch.isfinite(loss)),"finite native gradient and loss")
    return g.detach().contiguous(),dict(ce=float(loss.detach()),target_logits_sha256=hashes,seconds=time.monotonic()-start)

def experiment(output,cold):
    prior=read(output/"report.json") if cold else None
    m,t,info,name,module=source(expected=prior["source"] if cold else None)
    p=manifest("capsule")["payload"];by={x["id"]:x for x in p["practice"]}
    examples=practice_examples(t,info,dict(practice=[by[k] for k in ROWS]))
    cache=TargetTailReplay(m,examples);assert_source(cache)
    right=basis(cache,"aligned").T.contiguous()
    seed=524+1;gen=torch.Generator().manual_seed(seed)
    lefts={"zero":torch.zeros(module.weight.shape[0],4),
           "nonzero":torch.randn(module.weight.shape[0],4,generator=gen)*.001}
    material={"right":right,**{"left_"+k:v for k,v in lefts.items()}}
    cases={}
    if cold:
        require(sha(output/"gradients.safetensors")==prior["tensor_file_sha256"],"exact saved original gradient material")
        stored=load_file(str(output/"gradients.safetensors"))
        require({k:tensor_hash(v) for k,v in stored.items()}==prior["tensor_sha256"],"exact original tensor identities")
        require(cache.cache_sha==prior["cache_sha256"] and all(tensor_hash(v)==tensor_hash(stored[k]) for k,v in material.items()),"same original practice cache and probe factors")
    for kind,left0 in lefts.items():
        modes=("full-forward-vjp64","cached-fp32-backward") if cold else MODES
        rows={}
        for mode in modes:
            left=left0.clone().requires_grad_()
            g,r=gradient(m,cache,right,left,mode)
            key=kind+"__"+mode;material[key]=g;rows[mode]=r
            if cold:
                old=prior["cases"][kind]["modes"][mode]
                require(r["ce"]==old["ce"] and r["target_logits_sha256"]==old["target_logits_sha256"]
                        and tensor_hash(g)==tensor_hash(stored[key]),"exact independent cold candidate gradient")
        if not cold:
            base=rows["full-native"]
            comparisons={}
            for mode in MODES[1:]:
                v=rows[mode];met=gradient_metrics(material[kind+"__full-native"],material[kind+"__"+mode])
                same=base["ce"]==v["ce"] and base["target_logits_sha256"]==v["target_logits_sha256"]
                comparisons[mode]=dict(metrics=met,exact_ce_and_logits=same,
                    approximate_bound_passed=same and within_limits(met,RELATIVE_GRADIENT_LIMIT,COSINE_MIN),
                    speedup=base["seconds"]/v["seconds"] if v["seconds"]>0 else None)
            cases[kind]=dict(modes=rows,comparisons=comparisons)
        assert_source(cache)
    require(model_hash(m)==PARENT,"unchanged native source")
    if cold:
        dump(output/"cold.json",dict(status="COLD_EXACT_CANDIDATES",report_sha256=sha(output/"report.json"),
            candidate_gradients_regenerated=True,full_native_reference_regenerated=False,admission=False))
        return
    output.mkdir(parents=True,exist_ok=False)
    save_file(material,str(output/"gradients.safetensors"))
    report=dict(contract=CONTRACT,status="COMPLETED",source=info,projection=name,practice_ids=list(ROWS),
        manifest_sha256=manifest("capsule")["sha256"],practice_tokens_sha256=pin([{k:tensor_hash(e[k]) for k in ("input_ids","target_ids")} for e in examples]),
        cache_sha256=cache.cache_sha,capture_seconds=cache.capture_seconds,seed=seed,rank=4,chunk=CHUNK,
        cases=cases,limits=dict(relative_l2=RELATIVE_GRADIENT_LIMIT,cosine=COSINE_MIN),
        candidate_probe_passed={mode:all(cases[k]["comparisons"][mode]["approximate_bound_passed"] for k in cases) for mode in MODES[1:]},
        tensor_sha256={k:tensor_hash(v) for k,v in material.items()},tensor_file_sha256=sha(output/"gradients.safetensors"),
        training_steps=0,held_used=False,full_native_reference_retained=True,
        qualification_scope="two fixed practice rows, actual rank-four basis; no transfer to other bases",
        production_qualified=False,admission=False)
    license_copy(output,info);dump(output/"report.json",report)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();setup();experiment(a.output,a.phase=="cold")
