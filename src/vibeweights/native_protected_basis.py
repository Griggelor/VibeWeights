"""Training-only nullspace protection for native local learning.

Protect actual frozen projection inputs on specified parent rehearsal paths.
Orthogonality is a local linear constraint, not general behavior retention.
Native rounding and previously unseen activations require real verification.
"""
import math
import torch
from .dialogue_learning import require
from .native_aligned_offspring import RANK,basis,assert_source
from .native_full_material import tensor_sha,state_sha
from .native_semantic_offspring import frob

MAX_ANCHORS=256
MAX_RELATIVE_LEAKAGE=.05

def rows(cache,*,all_positions=False):
    x=torch.cat([r['projection_input'][0].detach().double()
        if all_positions else r['projection_input'][0,-len(r['targets']):].detach().double() for r in cache.rows],dim=0)
    require(x.ndim==2 and 0<len(x)<=MAX_ANCHORS and bool(torch.isfinite(x).all()),'bounded native activation rows')
    return x

def protected_basis(cache,anchors):
    assert_source(cache);assert_source(anchors)
    require(cache.model is anchors.model and cache.module is anchors.module and cache.parent_sha==anchors.parent_sha
            and cache.cache_sha!=anchors.cache_sha,'same native parent, distinct protection paths')
    x=rows(cache);p=rows(anchors,all_positions=True)
    require(x.shape[1]==p.shape[1] and x.shape[1]>len(p)+RANK and len(x)>=RANK,'bounded nullspace available')
    _,s,v=torch.linalg.svd(p,full_matrices=False)
    require(float(s[0])>0,'nondegenerate protected contexts')
    rank=int((s>s[0]*1e-8).sum());q=v[:rank]
    residual=x-(x@q.T)@q
    _,sr,vr=torch.linalg.svd(residual,full_matrices=False)
    require(float(sr[0])>0 and float(sr[RANK-1])>float(sr[0])*1e-8,'sufficient residual training rank')
    a=vr[:RANK];a=a-(a@q.T)@q
    # Reorthogonalize after the second projection.
    a=torch.linalg.qr(a.T,mode='reduced').Q.T.float().contiguous()
    for i in range(RANK):
        j=int(a[i].abs().argmax())
        if float(a[i,j])<0:a[i].neg_()
    a=a/a.norm()
    leakage=float((p@a.double().T).norm()/p.norm())
    require(math.isfinite(leakage) and leakage<=1e-6,'near-null protection before native rounding')
    return a,dict(contract='protected-native-activation-basis-v1',
        basis_sha256=tensor_sha(a),training_cache_sha256=cache.cache_sha,anchor_cache_sha256=anchors.cache_sha,
        anchor_positions=len(p),anchor_rank=rank,training_positions=len(x),
        retained_training_energy=float(residual.norm()/x.norm())**2,unrounded_relative_activation_leakage=leakage,
        general_retention_proven=False)

def rounded_leakage(cache,anchors,weight):
    assert_source(cache);assert_source(anchors)
    require(cache.model is anchors.model and cache.module is anchors.module,'same native source')
    w=cache.module.weight.detach()
    require(weight.shape==w.shape and weight.dtype==w.dtype and bool(torch.isfinite(weight).all()),'rounded candidate ABI')
    delta=weight.double()-w.double();p=rows(anchors,all_positions=True);x=rows(cache)
    pn=float(p.norm());xn=float(x.norm());dn=float(delta.norm())
    require(min(pn,xn,dn)>0,'nondegenerate actual change and activation paths')
    # Both terms are normalized by input Frobenius norm; ratio is descriptive
    # selectivity on these observed paths, not a held competence criterion.
    pa=float((p@delta.T).norm())/pn;ta=float((x@delta.T).norm())/xn
    ratio=pa/ta if ta>0 else None
    return dict(anchor_effect=pa,learning_effect=ta,anchor_to_learning_effect=ratio,
        anchor_effect_relative_weight_norm=pa/dn,
        descriptive_low_leakage=ratio is not None and ratio<=MAX_RELATIVE_LEAKAGE,
        rounded_weight_sha256=tensor_sha(weight),general_retention_proven=False)
