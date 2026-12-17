"""Separate balanced full-sequence objective fit on actual native training examples.
Original native full-model gradient reference retained for this new objective.
"""
import math,time
import torch
from vibeweights.native_aligned_offspring import basis,assert_source,STEPS,CAP,LR,SEED
from vibeweights.native_semantic_offspring import RANK,frob
from vibeweights.native_full_material import tensor_sha
from vibeweights.native_approximate_trajectory import RELATIVE_GRADIENT_LIMIT,COSINE_MIN
from vibeweights.esa_balanced_sequence_objective import objective,objective_specs,CONTRACT,BALANCE_WEIGHT
from vibeweights.esa_gradient_reference import gradient_metrics,within_limits
from vibeweights.dialogue_learning import require
from probe_native_bootstrap_comparison import tensor_hash

def components(cache,material,native=False):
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

def probe_objective(cache,a,material):
    assert_source(cache)
    require(a.shape==(RANK,cache.module.weight.shape[1]) and a.dtype==torch.float32
            and abs(float(a.norm())-1)<1e-6,"exact aligned practice basis")
    g=torch.Generator().manual_seed(SEED+1);cases=[]
    for kind in ("zero","nonzero"):
        b=torch.zeros(cache.module.weight.shape[0],RANK) if kind=="zero" else torch.randn(cache.module.weight.shape[0],RANK,generator=g)*.001
        b.requires_grad_(True)
        h=cache.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
        try:
            start=time.monotonic();native,nl=components(cache,material,native=True)
            pins=[tensor_hash(v.detach()) for v in nl]
            nv=[float(v.detach()) for v in native]
            ng=torch.autograd.grad(native[0],b)[0].detach()
            native_seconds=time.monotonic()-start
            del native,nl
            start=time.monotonic();fast,fl=components(cache,material)
            fp=[tensor_hash(v.detach()) for v in fl];fv=[float(v.detach()) for v in fast]
            fg=torch.autograd.grad(fast[0],b)[0].detach();fast_seconds=time.monotonic()-start
            met=gradient_metrics(ng,fg);exact=pins==fp and nv==fv
            cases.append(dict(mode=kind,native_objective=nv[0],native_full_ce=nv[1],native_balanced_ce=nv[2],
                logits_exact=pins==fp,objective_exact=nv==fv,ce_exact=nv[1]==fv[1],
                target_logits_sha256=pins,relative_l2=met["relative_l2"],cosine=met["cosine"],
                gradient_metrics=met,native_seconds=native_seconds,fast_seconds=fast_seconds,
                passed=exact and within_limits(met,RELATIVE_GRADIENT_LIMIT,COSINE_MIN)))
        finally:h.remove()
    assert_source(cache)
    return dict(contract=CONTRACT,basis_sha256=tensor_sha(a),cases=cases,passed=all(x["passed"] for x in cases),
        exact_mode_qualified=False,production_qualified=False,full_native_reference=True)

def fit_source(cache,material):
    assert_source(cache)
    a=basis(cache,"aligned")
    receipt=probe_objective(cache,a,material)
    record=dict(contract=CONTRACT,balance_weight=BALANCE_WEIGHT,probe=receipt,rank=RANK,
                parent_state_sha256=cache.parent_sha,cache_sha256=cache.cache_sha,
                steps=0,relative_cap=CAP,lr=LR,seed=SEED,admission=False,
                approximate_operator_only=True,formal_qualification=False)
    if not receipt["passed"]:
        record["status"]="PROBE_REFUSED"
        return None,None,record
    w=cache.module.weight.detach()
    before=w.clone()
    size=frob(w)
    require(size>0 and math.isfinite(size),"finite parent norm")
    b=torch.zeros(w.shape[0],RANK,dtype=torch.float32,requires_grad=True)
    opt=torch.optim.Adam([b],lr=LR)
    def loss():return components(cache,material)[0][0]
    with torch.no_grad():
        terms,_=components(cache,material)
        baseline,baseline_full_ce,baseline_balanced=(float(v) for v in terms)
        require(all(math.isfinite(v) for v in (baseline,baseline_full_ce,baseline_balanced)),"finite baseline objective components")
    h=cache.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
    trajectory=[];start=time.monotonic()
    try:
        with torch.no_grad():zero=float(loss())
        require(math.isfinite(baseline) and baseline==zero,"exact zero residual objective")
        for _ in range(STEPS):
            opt.zero_grad(set_to_none=True);ce=loss()
            require(bool(torch.isfinite(ce)),"finite actual vocabulary CE")
            ce.backward()
            require(b.grad is not None and bool(torch.isfinite(b.grad).all()),"finite local gradient")
            opt.step()
            with torch.no_grad():
                n=frob(b);limit=CAP*size/frob(a)
                if n>limit:b.mul_(limit/n)
            trajectory.append(float(ce.detach()))
        with torch.no_grad():
            terms,_=components(cache,material);final=float(terms[0]);final_full_ce=float(terms[1]);final_balanced=float(terms[2])
    finally:h.remove()
    require(torch.equal(w,before),"original projection untouched")
    with torch.no_grad():
        left=b.detach().clone().contiguous()
        right=a.T.contiguous().clone()
        raw=left@right.T
        weight=(w.float()+raw).to(w.dtype)
        realized=frob(weight.float()-w.float())/size
        shrink=1.
        if realized>CAP:
            # Unlike historical raw*.95 fallback, shrink the saved factors first.
            # Recompute raw, preserving exact factor product provenance.
            left.mul_(.95);shrink=.95
            raw=left@right.T
            weight=(w.float()+raw).to(w.dtype)
            realized=frob(weight.float()-w.float())/size
        require(0<realized<=CAP and bool(torch.isfinite(weight).all()),"nonzero rounded candidate cap")
        require(0<frob(raw)/size<=CAP*(1+1e-6),"bounded intended factor product")
    assert_source(cache)
    record.update(status="CONSTRUCTED",steps=STEPS,baseline_objective=baseline,zero_objective=zero,
        hook_final_objective=final,baseline_ce=baseline_full_ce,hook_final_ce=final_full_ce,
        baseline_balanced_ce=baseline_balanced,hook_final_balanced_ce=final_balanced,
        trajectory_objective=trajectory,fit_seconds=time.monotonic()-start,
        realized_relative_change=realized,intended_relative_change=frob(raw)/size,factor_shrink=shrink,
        factor_sha256={"left":tensor_sha(left),"right":tensor_sha(right)},
        candidate_weight_sha256=tensor_sha(weight),source_unchanged=True,
        target_token_exposures=STEPS*sum(len(e["target_ids"]) for e in cache.examples),
        input_token_exposures=STEPS*sum(e["input_ids"].numel() for e in cache.examples))
    return weight,{"left":left,"right":right},record
