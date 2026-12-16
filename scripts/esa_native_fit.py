"""Disposable research-only source fit using pinned dev643 native probes.
No historical private data. No production authorization. Save actual factors.
"""
import math
import time
import torch
from vibeweights.native_aligned_offspring import basis,probe,assert_source,STEPS,CAP,LR,SEED
from vibeweights.native_semantic_offspring import RANK,frob,actual_ce
from vibeweights.native_full_material import tensor_sha
from vibeweights.dialogue_learning import require


def fit_source(cache):
    assert_source(cache)
    a=basis(cache,"aligned")
    receipt=probe(cache,a)
    record=dict(contract="esa1-factor-capture-v1",probe=receipt,rank=RANK,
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
    def loss():return cache.target_loss("target-fp32-backward")
    with torch.no_grad(): baseline=float(loss())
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
        with torch.no_grad():final=float(loss())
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
    record.update(status="CONSTRUCTED",steps=STEPS,baseline_ce=baseline,zero_ce=zero,
        hook_final_ce=final,trajectory=trajectory,fit_seconds=time.monotonic()-start,
        realized_relative_change=realized,intended_relative_change=frob(raw)/size,factor_shrink=shrink,
        factor_sha256={"left":tensor_sha(left),"right":tensor_sha(right)},
        candidate_weight_sha256=tensor_sha(weight),source_unchanged=True,
        target_token_exposures=STEPS*sum(len(e["target_ids"]) for e in cache.examples),
        input_token_exposures=STEPS*sum(e["input_ids"].numel() for e in cache.examples))
    return weight,{"left":left,"right":right},record
