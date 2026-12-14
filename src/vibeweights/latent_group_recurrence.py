"""Repeated aligned latent group processing through the existing Environment.

Each round invokes the existing local relevance gates again; every locally
active contribution uses its own private depth policy. This is a bounded
same-space reference, not a universal heterogeneous communication ABI.
No independent verifier or learned group halting in this primitive.
"""
import math
import torch
from .abi import ContractError
from .adaptive_latent import AdaptiveLatentExpert,collect_latent
from .latent_local_depth import LatentDepthHead,tensor_sha

CONTRACT='aligned-latent-group-recurrence-v1'

def require(ok,why):
    if not ok:raise ContractError(why)

@torch.inference_mode()
def recurrent_collect_latent(experts,source,target,*,depth_heads,max_private_steps,max_rounds,
                             max_total_recurrent_steps,max_fraction=.25,max_total_fraction=.5):
    experts=tuple(experts)
    require(1<=len(experts)<=64 and all(type(e) is AdaptiveLatentExpert for e in experts)
        and len({e.id for e in experts})==len(experts)
        and type(depth_heads) is dict and set(depth_heads)=={e.id for e in experts}
        and all(type(h) is LatentDepthHead for h in depth_heads.values())
        and type(max_private_steps) is int and 1<=max_private_steps<=8
        and type(max_rounds) is int and 1<=max_rounds<=8
        and type(max_total_recurrent_steps) is int and 1<=max_total_recurrent_steps<=4096
        and all(type(v) in (float,int) and math.isfinite(v) and 0<v<=1 for v in (max_fraction,max_total_fraction)),
        'bounded aligned latent group contract')
    preflight=len(experts)*max_private_steps*max_rounds
    require(preflight<=max_total_recurrent_steps,'latent group recurrent preflight budget')
    require(isinstance(source,torch.Tensor) and isinstance(target,torch.Tensor)
        and source.shape==target.shape and source.ndim==2 and source.shape[0]==1
        and source.dtype==target.dtype==torch.float32 and source.device.type==target.device.type=='cpu'
        and bool(torch.isfinite(source).all()) and bool(torch.isfinite(target).all())
        and all(e.dim==source.shape[-1] for e in experts),'aligned finite local latent group input')
    for e in experts:depth_heads[e.id].assert_live(e)
    source_sha=tensor_sha(source);original_sha=tensor_sha(target)
    heads={k:h.sha256 for k,h in depth_heads.items()}
    original=target.detach().clone();current=original.clone()
    cap=original.norm(dim=-1,keepdim=True)*max_total_fraction
    seen={original_sha};rows=[];total=0;reason='round_budget'
    for i in range(1,max_rounds+1):
        before=tensor_sha(current)
        delta,receipt=collect_latent(experts,source,current,max_fraction=max_fraction,
            depth_heads=depth_heads,max_private_steps=max_private_steps)
        total+=receipt['recurrent_steps']
        require(total<=preflight and receipt['diagnostic_shadow_steps']==0,'exact frozen group work')
        # Limit cumulative movement relative to the original aligned state,
        # not only each round's increment. This is a physical norm cap.
        offset=current+delta-original
        offset=offset*torch.minimum(torch.ones_like(cap),cap/offset.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        candidate=original+offset
        require(bool(torch.isfinite(candidate).all()),'finite group recurrence')
        after=tensor_sha(candidate)
        rows.append(dict(round=i,before_sha256=before,after_sha256=after,
                         delta_sha256=tensor_sha(delta),receipt=receipt,
                         cumulative_offset_norm=float(offset.norm())))
        if not receipt['active']:reason='no_local_participation';break
        current=candidate
        if after==before:reason='exact_state_stagnation';break
        if after in seen:reason='exact_state_cycle';break
        seen.add(after)
    for e in experts:depth_heads[e.id].assert_live(e)
    require(heads=={k:h.sha256 for k,h in depth_heads.items()} and source_sha==tensor_sha(source)
        and original_sha==tensor_sha(target),'frozen group inputs and heads')
    return current,dict(contract=CONTRACT,source_sha256=source_sha,initial_target_sha256=original_sha,
        final_state_sha256=tensor_sha(current),rounds=rows,termination=reason,
        preflight_recurrent_steps=preflight,actual_recurrent_steps=total,token_generation_calls=0,
        local_relevance_recomputed=True,private_depth_heads_frozen=True,
        group_halting_learned=False,semantic_verification=False,release_authorized=False)
