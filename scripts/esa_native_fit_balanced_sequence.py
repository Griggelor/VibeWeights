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

from esa_fit_lifecycle import components as shared_components,fit_after_probe

def components(cache,material,native=False):
    return shared_components(cache,material,objective,objective_specs,native=native)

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
    return fit_after_probe(cache,material,a,receipt,evaluate=components,source_check=assert_source,
        frob=frob,tensor_sha=tensor_sha,contract=CONTRACT,weight_key="balance_weight",weight=BALANCE_WEIGHT,
        component_key="balanced_ce",rank=RANK,steps=STEPS,cap=CAP,lr=LR,seed=SEED)
