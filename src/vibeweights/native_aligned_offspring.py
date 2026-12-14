"""Activation-aligned vs random rank-four offspring mutation/learning.

Separate approximate research operator, no exact replay qualification claim.
Uses full native vocabulary forward CE and explicitly FP32 frozen-head
backward, with independent native gradient probes for the actual chosen basis.
No held data, source weight writes or production admission.
"""
import math,time
import torch
from .dialogue_learning import require
from .native_semantic_offspring import RANK,frob,actual_ce
from .native_full_material import state_sha,tensor_sha
from .native_target_tail_replay import TargetTailReplay
from .native_approximate_trajectory import RELATIVE_GRADIENT_LIMIT,COSINE_MIN

STEPS=16
CAP=.03
LR=.02
SEED=524

def basis(cache,kind):
    width=cache.module.weight.shape[1]
    require(kind in ('random','aligned') and width>=RANK,'fixed rank-four basis')
    if kind=='random':
        a=torch.randn(RANK,width,generator=torch.Generator().manual_seed(SEED))
    else:
        # Only exact training target positions. No evaluation activations.
        x=torch.cat([r['projection_input'][0,-len(r['targets']):].detach().double()
                     for r in cache.rows],dim=0)
        require(x.shape[0]>=RANK and x.shape[1]==width and bool(torch.isfinite(x).all()),
                'bounded actual training activation matrix')
        _,s,v=torch.linalg.svd(x,full_matrices=False)
        require(float(s[0])>0 and float(s[RANK-1])>float(s[0])*1e-8,'nondegenerate training activation rank')
        a=v[:RANK].float().contiguous()
        # Canonical row sign; no assertion of cross-platform SVD bit equality.
        for i in range(RANK):
            j=int(a[i].abs().argmax())
            if float(a[i,j])<0:a[i].neg_()
    a=a/a.norm()
    require(a.shape==(RANK,width) and bool(torch.isfinite(a).all()),'finite normalized basis')
    return a

def assert_source(cache):
    require(type(cache) is TargetTailReplay and state_sha(cache.model)==cache.parent_sha
            and cache.cache_sha==cache._cache_identity(),'exact source and training cache')

def probe(cache,a):
    assert_source(cache)
    outdim,indim=cache.module.weight.shape
    require(a.shape==(RANK,indim) and a.dtype==torch.float32 and bool(torch.isfinite(a).all())
            and abs(float(a.norm())-1)<1e-6,'exact actual learning basis')
    g=torch.Generator().manual_seed(SEED+1);cases=[]
    for kind in ('zero','nonzero'):
        b=torch.zeros(outdim,RANK) if kind=='zero' else torch.randn(outdim,RANK,generator=g)*.001
        b.requires_grad_(True)
        def hook(_m,args,y):return (y.float()+(args[0].float()@a.T)@b.T).to(y.dtype)
        h=cache.module.register_forward_hook(hook)
        try:
            with torch.no_grad():
                logits_exact=all(torch.equal(cache._logits(r)[:,-len(r['targets']):,:],
                                cache.target_logits(r,'target-fp32-backward')) for r in cache.rows)
            start=time.monotonic();native=actual_ce(cache.model,cache.examples)
            ng=torch.autograd.grad(native,b)[0].double();native_seconds=time.monotonic()-start
            start=time.monotonic();fast=cache.target_loss('target-fp32-backward')
            fg=torch.autograd.grad(fast,b)[0].double();fast_seconds=time.monotonic()-start
            n=float(ng.norm());f=float(fg.norm());finite=bool(torch.isfinite(ng).all() and torch.isfinite(fg).all())
            rel=float((ng-fg).norm())/n if finite and n>0 else None
            cos=float(torch.nn.functional.cosine_similarity(ng.reshape(1,-1),fg.reshape(1,-1),dim=1)[0]) if finite and n>0 and f>0 else None
            ce_exact=float(native.detach())==float(fast.detach()) and math.isfinite(float(native.detach()))
            passed=bool(logits_exact and ce_exact and rel is not None and cos is not None
                        and math.isfinite(rel) and math.isfinite(cos)
                        and rel<=RELATIVE_GRADIENT_LIMIT and cos>=COSINE_MIN)
            cases.append(dict(mode=kind,logits_exact=logits_exact,ce_exact=ce_exact,finite=finite,
                relative_l2=rel,cosine=cos,gradient_exact=torch.equal(ng,fg),
                native_seconds=native_seconds,fast_seconds=fast_seconds,passed=passed))
        finally:h.remove()
    assert_source(cache)
    return dict(basis_sha256=tensor_sha(a),cases=cases,passed=all(r['passed'] for r in cases),
                exact_mode_qualified=False,production_qualified=False)

def fit(cache,kind,*,permit_approximate_research=False):
    require(permit_approximate_research is True,'explicit disposable approximate operator experiment')
    assert_source(cache)
    return fit_basis(cache,basis(cache,kind),kind,permit_approximate_research=permit_approximate_research)

def fit_basis(cache,a,kind,*,permit_approximate_research=False):
    require(permit_approximate_research is True,'explicit disposable approximate operator experiment')
    assert_source(cache);receipt=probe(cache,a)
    result=dict(contract='native-answer-basis-offspring-v1',basis=kind,probe=receipt,
        parent_state_sha256=cache.parent_sha,cache_sha256=cache.cache_sha,steps=0,
        rank=RANK,relative_cap=CAP,lr=LR,seed=SEED,admission=False,formal_qualification=False)
    if not receipt['passed']:
        result.update(status='PROBE_REFUSED',source_unchanged=True)
        return None,result
    w=cache.module.weight.detach();before=w.clone();size=frob(w)
    require(size>0 and math.isfinite(size),'finite native projection norm')
    b=torch.zeros(w.shape[0],RANK,dtype=torch.float32,requires_grad=True)
    opt=torch.optim.Adam([b],lr=LR)
    def loss():return cache.target_loss('target-fp32-backward')
    with torch.no_grad():baseline=float(loss())
    h=cache.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
    trajectory=[];start=time.monotonic()
    try:
        with torch.no_grad():zero=float(loss())
        require(math.isfinite(baseline) and baseline==zero,'exact zero residual objective')
        for _ in range(STEPS):
            opt.zero_grad(set_to_none=True);ce=loss()
            require(bool(torch.isfinite(ce)),'finite actual vocabulary CE')
            ce.backward();require(b.grad is not None and bool(torch.isfinite(b.grad).all()),'finite approximate local gradient')
            opt.step()
            with torch.no_grad():
                n=frob(b);limit=CAP*size/frob(a)
                if n>limit:b.mul_(limit/n)
            trajectory.append(float(ce.detach()))
        with torch.no_grad():final=float(loss())
    finally:h.remove()
    require(torch.equal(w,before),'original projection untouched')
    with torch.no_grad():
        raw=b.detach()@a
        weight=(w.float()+raw).to(w.dtype)
        realized=frob(weight.float()-w.float())/size
        if realized>CAP:
            weight=(w.float()+raw*.95).to(w.dtype)
            realized=frob(weight.float()-w.float())/size
        require(0<realized<=CAP and bool(torch.isfinite(weight).all()),'nonzero rounded candidate cap')
    assert_source(cache)
    result.update(status='CONSTRUCTED',steps=STEPS,baseline_ce=baseline,zero_ce=zero,hook_final_ce=final,
        trajectory=trajectory,fit_seconds=time.monotonic()-start,realized_relative_change=realized,
        candidate_weight_sha256=tensor_sha(weight),source_unchanged=True,
        target_token_exposures=STEPS*sum(len(e['target_ids']) for e in cache.examples),
        input_token_exposures=STEPS*sum(e['input_ids'].numel() for e in cache.examples),
        actual_merged_ce_required=True)
    return weight,result
