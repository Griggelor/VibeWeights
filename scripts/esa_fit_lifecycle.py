"""Shared differentiable local fit lifecycle, without any native model loader.
Native caller must supply its real independent gradient probe and source check.
This module is not an authorization or semantic qualification.
"""
import math,time
import torch
from vibeweights.dialogue_learning import require

def components(cache,material,objective,objective_specs,native=False):
    specs=objective_specs(material)
    logits=[];targets=[]
    require(len(cache.rows)==len(cache.examples)==len(material),"exact practice objective coverage")
    for row,e,s in zip(cache.rows,cache.examples,material,strict=True):
        if s is not None:require(s["lesson_id"]==e["lesson_id"],"matched actual practice objective row")
        t=row["targets"]
        if native:
            ids=e["input_ids"];v=cache.model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits[0,-len(t):]
        else:v=cache.target_logits(row,"target-fp32-backward")[0]
        logits.append(v);targets.append(t)
    return objective(logits,targets,specs),logits

def fit_after_probe(cache,material,a,receipt,*,evaluate,source_check,frob,tensor_sha,
                    contract,weight_key,weight,component_key,rank,steps,cap,lr,seed):
    source_check(cache)
    record=dict(contract=contract,probe=receipt,rank=rank,
                parent_state_sha256=cache.parent_sha,cache_sha256=cache.cache_sha,
                steps=0,relative_cap=cap,lr=lr,seed=seed,admission=False,
                approximate_operator_only=True,formal_qualification=False)
    record[weight_key]=weight
    if not receipt["passed"]:
        record["status"]="PROBE_REFUSED"
        return None,None,record
    w=cache.module.weight.detach()
    before=w.clone()
    size=frob(w)
    require(size>0 and math.isfinite(size),"finite parent norm")
    b=torch.zeros(w.shape[0],rank,dtype=torch.float32,requires_grad=True)
    opt=torch.optim.Adam([b],lr=lr)
    def loss():return evaluate(cache,material)[0][0]
    with torch.no_grad():
        terms,_=evaluate(cache,material)
        baseline,baseline_full_ce,baseline_component=(float(v) for v in terms)
        require(all(math.isfinite(v) for v in (baseline,baseline_full_ce,baseline_component)),"finite baseline objective components")
    h=cache.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
    trajectory=[];start=time.monotonic()
    try:
        with torch.no_grad():zero=float(loss())
        require(math.isfinite(baseline) and baseline==zero,"exact zero residual objective")
        for _ in range(steps):
            opt.zero_grad(set_to_none=True);ce=loss()
            require(bool(torch.isfinite(ce)),"finite actual vocabulary CE")
            ce.backward()
            require(b.grad is not None and bool(torch.isfinite(b.grad).all()),"finite local gradient")
            opt.step()
            with torch.no_grad():
                n=frob(b);limit=cap*size/frob(a)
                if n>limit:b.mul_(limit/n)
            trajectory.append(float(ce.detach()))
        with torch.no_grad():
            terms,_=evaluate(cache,material)
            final,final_full_ce,final_component=(float(v) for v in terms)
            require(all(math.isfinite(v) for v in (final,final_full_ce,final_component)),"finite final objective components")
    finally:h.remove()
    require(torch.equal(w,before),"original projection untouched")
    with torch.no_grad():
        left=b.detach().clone().contiguous()
        right=a.T.contiguous().clone()
        raw=left@right.T
        candidate=(w.float()+raw).to(w.dtype)
        realized=frob(candidate.float()-w.float())/size
        shrink=1.
        if realized>cap:
            left.mul_(.95);shrink=.95
            raw=left@right.T
            candidate=(w.float()+raw).to(w.dtype)
            realized=frob(candidate.float()-w.float())/size
        require(0<realized<=cap and bool(torch.isfinite(candidate).all()),"nonzero rounded candidate cap")
        require(0<frob(raw)/size<=cap*(1+1e-6),"bounded intended factor product")
    source_check(cache)
    record.update(status="CONSTRUCTED",steps=steps,baseline_objective=baseline,zero_objective=zero,
        hook_final_objective=final,baseline_ce=baseline_full_ce,hook_final_ce=final_full_ce,
        trajectory_objective=trajectory,fit_seconds=time.monotonic()-start,
        realized_relative_change=realized,intended_relative_change=frob(raw)/size,factor_shrink=shrink,
        factor_sha256={"left":tensor_sha(left),"right":tensor_sha(right)},
        candidate_weight_sha256=tensor_sha(candidate),source_unchanged=True,
        target_token_exposures=steps*sum(len(e["target_ids"]) for e in cache.examples),
        input_token_exposures=steps*sum(e["input_ids"].numel() for e in cache.examples))
    record["baseline_"+component_key]=baseline_component
    record["hook_final_"+component_key]=final_component
    return candidate,{"left":left,"right":right},record
