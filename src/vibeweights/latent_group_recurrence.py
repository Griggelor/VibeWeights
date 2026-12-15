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
                             max_total_recurrent_steps,max_fraction=.25,max_total_fraction=.5,
                             group_heads=None,diagnostic=False,oracle=None,learn=False,
                             source_sequence=None,sequence_readers=None,max_reader_token_visits=None):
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
    from .latent_group_depth import GroupDepthHead,decide,finish
    adaptive=group_heads is not None
    require(type(diagnostic) is bool and type(learn) is bool and (oracle is None or callable(oracle))
        and (adaptive or (not diagnostic and oracle is None and not learn))
        and (not learn or (diagnostic and oracle is not None)),'explicit group depth diagnostic contract')
    if adaptive:
        require(type(group_heads) is dict and set(group_heads)=={e.id for e in experts}
            and all(type(h) is GroupDepthHead for h in group_heads.values()),'owner-local group depth heads')
        for e in experts:group_heads[e.id].assert_live(e)
    preflight=len(experts)*max_private_steps*max_rounds
    require(preflight<=max_total_recurrent_steps,'latent group recurrent preflight budget')
    require(isinstance(source,torch.Tensor) and isinstance(target,torch.Tensor)
        and source.shape==target.shape and source.ndim==2 and source.shape[0]==1
        and source.dtype==target.dtype==torch.float32 and source.device.type==target.device.type=='cpu'
        and bool(torch.isfinite(source).all()) and bool(torch.isfinite(target).all())
        and all(e.dim==source.shape[-1] for e in experts),'aligned finite local latent group input')
    for e in experts:depth_heads[e.id].assert_live(e)
    from .latent_sequence_port import SequenceReader,collect_sequence,reader_pin
    sequential=source_sequence is not None or sequence_readers is not None or max_reader_token_visits is not None
    reader_pins={};seq_sha=None;reader_budget=0;reader_work=0;reader_shadow=0
    if sequential:
        require(isinstance(source_sequence,torch.Tensor) and source_sequence.ndim==3
            and source_sequence.shape[0]==1 and 1<=source_sequence.shape[1]<=256
            and source_sequence.shape[-1]==source.shape[-1] and source_sequence.dtype==source.dtype
            and source_sequence.device==source.device and bool(torch.isfinite(source_sequence).all())
            and torch.equal(source_sequence[:,-1,:],source),'exact aligned group source sequence')
        require(type(sequence_readers) is dict and set(sequence_readers)=={e.id for e in experts}
            and all(type(sequence_readers[e.id]) is SequenceReader and sequence_readers[e.id].owner==e.id
                    and sequence_readers[e.id].dim==e.dim and sequence_readers[e.id].key.weight.device==source.device
                    for e in experts),'exact owner-local group sequence readers')
        reader_budget=len(experts)*source_sequence.shape[1]*max_rounds
        require(type(max_reader_token_visits) is int and 1<=max_reader_token_visits<=131072
            and reader_budget<=max_reader_token_visits,'group reader token-visit preflight budget')
        reader_pins={k:reader_pin(v) for k,v in sorted(sequence_readers.items())};seq_sha=tensor_sha(source_sequence)
    def frozen_readers():
        if sequential:
            require(seq_sha==tensor_sha(source_sequence) and reader_pins=={k:reader_pin(v) for k,v in sorted(sequence_readers.items())},
                'frozen group source sequence and reader material')
    source_sha=tensor_sha(source);original_sha=tensor_sha(target)
    heads={k:h.sha256 for k,h in depth_heads.items()}
    original=target.detach().clone();current=original.clone()
    cap=original.norm(dim=-1,keepdim=True)*max_total_fraction
    seen={original_sha};rows=[];total=0;reason='round_budget'
    pending=None;transitions=[];decisions=[];shadow_rows=[];shadow_steps=0
    group_pins={k:h.sha256 for k,h in group_heads.items()} if adaptive else {}
    for i in range(1,max_rounds+1):
        before=tensor_sha(current)
        if sequential:
            frozen_readers()
            delta,receipt=collect_sequence(experts,sequence_readers,source_sequence,current,max_fraction=max_fraction,
                depth_heads=depth_heads,max_private_steps=max_private_steps)
            reader_work+=len(experts)*source_sequence.shape[1]
            require(reader_work<=reader_budget,'exact group reader token visits')
        else:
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
        row=dict(round=i,before_sha256=before,after_sha256=after,
                 delta_sha256=tensor_sha(delta),receipt=receipt,cumulative_offset_norm=float(offset.norm()))
        if pending is not None:
            request,local,prior,apply=pending
            transitions.append((request,local,prior,candidate.detach().clone(),apply))
            pending=None
            if not apply:
                shadow_rows.append(row);shadow_steps+=receipt['recurrent_steps']
                if sequential:reader_shadow+=len(experts)*source_sequence.shape[1]
                reason='all_local_group_stop';break
        rows.append(row)
        if not receipt['active']:reason='no_local_participation';break
        current=candidate
        if after==before:reason='exact_state_stagnation';break
        if after in seen:reason='exact_state_cycle';break
        seen.add(after)
        if adaptive and i<max_rounds:
            request,local=decide(group_heads,receipt['active'],source,current,original,i,max_rounds)
            decisions.append(request)
            apply=bool(request['requesters'])
            if not apply and not diagnostic:
                reason='all_local_group_stop';break
            pending=(request,local,current.detach().clone(),apply)
    for e in experts:depth_heads[e.id].assert_live(e)
    require(heads=={k:h.sha256 for k,h in depth_heads.items()} and source_sha==tensor_sha(source)
        and original_sha==tensor_sha(target),'frozen group inputs and heads')
    result=dict(contract=CONTRACT,source_sha256=source_sha,initial_target_sha256=original_sha,
        final_state_sha256=tensor_sha(current),rounds=rows,termination=reason,
        preflight_recurrent_steps=preflight,actual_recurrent_steps=total,token_generation_calls=0,
        local_relevance_recomputed=True,private_depth_heads_frozen=True,
        group_halting_learned=False,semantic_verification=False,release_authorized=False)
    frozen_readers()
    if sequential:
        result['sequence_recurrence']=dict(source_sha256=seq_sha,reader_pins=reader_pins,
            preflight_token_visits=reader_budget,actual_token_visits=reader_work,
            shadow_token_visits=reader_shadow,applied_token_visits=reader_work-reader_shadow,
            local_views_recomputed=True,reader_material_frozen=True)
    if adaptive:
        checked_oracle=oracle
        if sequential and oracle is not None:
            def checked_oracle(value):
                verdict=oracle(value);frozen_readers();return verdict
        evidence=finish(experts,group_heads,group_pins,transitions,checked_oracle,learn)
        result.update(group_halting_learned=True,group_depth=dict(contract='local-group-continuation-v1',
            decisions=decisions,shadow_rounds=shadow_rows,shadow_recurrent_steps=shadow_steps,
            applied_recurrent_steps=total-shadow_steps,**evidence))
    return current,result
