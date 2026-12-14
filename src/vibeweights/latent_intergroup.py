"""Repeated scoped intergroup transport over existing latent group recurrence.

Explicit two-sided technical consent is a reference fixture, not learned
routing or discovery. A received aligned state becomes the receiver's next
source, never a blind average or a write into another group's private state.
All groups compute from the prior wave before transfers are delivered.
"""
from dataclasses import dataclass
import math
import torch
from .environment import identifier
from .latent_local_depth import require,pin,tensor_sha
from .latent_group_recurrence import recurrent_collect_latent
from .serial_workspace import SerialWorkspace,WorkspaceLimits

CONTRACT='aligned-intergroup-consent-v1'

@dataclass(frozen=True)
class Group:
    id: str
    space: str
    experts: tuple
    private_heads: dict
    group_heads: dict
    source: torch.Tensor
    target: torch.Tensor

@torch.inference_mode()
def run(groups,*,session,episode,offers,requests,waves,max_private_steps,max_group_rounds,max_total_steps,
        reflection_heads=None,reflection_diagnostic=False,reflection_oracle=None,learn_reflection=False,
        consent_heads=None,consent_oracle=None,learn_consent=False,consent_shot=False,
        max_global_fraction=None,discovery_heads=None):
    identifier(session);identifier(episode)
    groups=tuple(groups)
    require(1<=len(groups)<=8 and all(type(g) is Group for g in groups),'bounded intergroup fixture')
    by={identifier(g.id):g for g in groups}
    require(len(by)==len(groups) and type(waves) is int and 1<=waves<=4
        and type(max_private_steps) is int and 1<=max_private_steps<=8
        and type(max_group_rounds) is int and 1<=max_group_rounds<=8
        and type(max_total_steps) is int and 1<=max_total_steps<=4096,'bounded intergroup budget')
    require(max_global_fraction is None or (type(max_global_fraction) in (float,int)
        and math.isfinite(max_global_fraction) and 0<max_global_fraction<=1),
        'explicit cumulative global drift budget')
    from .latent_drift_budget import bound
    from .adaptive_latent import AdaptiveLatentExpert
    from .latent_local_depth import LatentDepthHead
    from .latent_group_depth import GroupDepthHead
    bindings={}
    for k,g in sorted(by.items()):
        identifier(g.space)
        require(type(g.experts) is tuple and 1<=len(g.experts)<=64 and all(type(e) is AdaptiveLatentExpert for e in g.experts)
            and len({e.id for e in g.experts})==len(g.experts)
            and isinstance(g.source,torch.Tensor) and isinstance(g.target,torch.Tensor)
            and g.source.shape==g.target.shape and g.source.ndim==2 and g.source.shape[0]==1
            and g.source.dtype==g.target.dtype==torch.float32 and g.source.device.type==g.target.device.type=='cpu'
            and bool(torch.isfinite(g.source).all()) and bool(torch.isfinite(g.target).all())
            and all(e.dim==g.source.shape[1] for e in g.experts)
            and type(g.private_heads) is dict and type(g.group_heads) is dict
            and set(g.private_heads)==set(g.group_heads)=={e.id for e in g.experts},
            'exact intergroup local material')
        for e in g.experts:
            require(type(g.private_heads[e.id]) is LatentDepthHead and type(g.group_heads[e.id]) is GroupDepthHead,
                    'exact local head types')
            g.private_heads[e.id].assert_live(e);g.group_heads[e.id].assert_live(e)
        bindings[k]=dict(space=g.space,width=g.source.shape[1],cores={
            e.id:dict(core=g.private_heads[e.id].core_sha256,private=g.private_heads[e.id].sha256,
                      group=g.group_heads[e.id].sha256) for e in sorted(g.experts,key=lambda v:v.id)})
    from .latent_global_reflection import validate,decide,finish
    adaptive=reflection_heads is not None
    require(type(reflection_diagnostic) is bool and type(learn_reflection) is bool
        and (reflection_oracle is None or callable(reflection_oracle))
        and (adaptive or (not reflection_diagnostic and reflection_oracle is None and not learn_reflection))
        and (not learn_reflection or (reflection_diagnostic and reflection_oracle is not None)),
        'explicit global reflection diagnostic')
    reflection_pins=validate(by,reflection_heads) if adaptive else {}
    preflight=sum(len(g.experts) for g in groups)*max_private_steps*max_group_rounds*waves
    require(preflight<=max_total_steps,'intergroup recurrent preflight budget')
    from . import latent_intergroup_learning as consent
    learn_mode=consent_heads is not None
    require(type(learn_consent) is bool and type(consent_shot) is bool and (consent_oracle is None or callable(consent_oracle))
        and (learn_mode or (consent_oracle is None and not learn_consent and not consent_shot))
        and (not learn_consent or consent_oracle is not None) and (not consent_shot or learn_consent),
        'explicit intergroup consent learning contract')
    def links(values):
        require(type(values) in (tuple,list) and len(values)<=8,'bounded intergroup intents')
        out=set()
        for pair in values:
            require(type(pair) in (tuple,list) and len(pair)==2 and all(type(k) is str and k in by for k in pair)
                and pair[0]!=pair[1],'valid intergroup intent')
            v=tuple(pair)
            require(v not in out,'duplicate intergroup intent')
            out.add(v)
        return out
    sent,asked=links(offers),links(requests)
    discover=discovery_heads is not None
    discovery_pins={};discovery_rows=[];discovered=set()
    if discover:
        from . import latent_intergroup_discovery as discovery
        require(not sent and not asked and not learn_mode and not reflection_diagnostic
            and all(len(g.experts)==1 for g in groups),'isolated local discovery contract')
        discovery_pins=discovery.validate(by,discovery_heads)
        require(sum(v['width']*4 for v in bindings.values())<=1048576,'discovery byte preflight')
    matched=sorted(sent&asked)
    # This first fixture handles one consumed state per receiver per wave.
    # Multiple requests remain a future local arbitration/combination problem.
    require(len({b for a,b in matched})==len(matched),'ambiguous multiple incoming aligned states')
    for a,b in matched:
        require(bindings[a]['space']==bindings[b]['space'] and bindings[a]['width']==bindings[b]['width'],
            'intergroup latent spaces require explicit alignment')
    require(sum(bindings[a]['width']*4 for a,b in matched)<=1048576,'intergroup byte preflight')
    consent_pins={};choice=None;local=None;removal=None;control=None;authorized=list(matched)
    if learn_mode:
        require(not adaptive and waves==2 and len(by)==2 and len(matched)==1
            and all(len(g.experts)==1 for g in groups),'bounded two-endpoint consent experiment')
        consent_pins=consent.validate(by,matched[0],consent_heads)
        if consent_oracle is not None:preflight+=max_private_steps*max_group_rounds
        require(preflight<=max_total_steps,'consent counterfactual preflight budget')
    pop_sha=pin(bindings);owners={k:pin(v) for k,v in bindings.items()}
    sources={k:g.source.detach().clone() for k,g in by.items()}
    targets={k:g.target.detach().clone() for k,g in by.items()}
    input_pins={k:(tensor_sha(g.source),tensor_sha(g.target)) for k,g in by.items()}
    trace=[];total=0;pending=None;transitions=[];decisions=[];shadow=None
    reason='wave_budget';shadow_steps=0
    for wave in range(1,waves+1):
        results={};states={};wave_steps=0;drift={}
        for k,g in sorted(by.items()):
            # Preserve the original target reference per wave; the group
            # primitive bounds movement inside that wave, not globally.
            states[k],results[k]=recurrent_collect_latent(g.experts,sources[k],targets[k],
                depth_heads=g.private_heads,group_heads=g.group_heads,max_private_steps=max_private_steps,
                max_rounds=max_group_rounds,max_total_recurrent_steps=len(g.experts)*max_private_steps*max_group_rounds)
            wave_steps+=results[k]['actual_recurrent_steps']
            if max_global_fraction is not None:
                states[k],drift[k]=bound(g.target,states[k],max_global_fraction)
        total+=wave_steps
        require(total<=preflight,'exact intergroup recurrent work')
        if pending is not None:
            request,local,prior,apply=pending
            transitions.append((request,local,prior,{k:v.detach().clone() for k,v in states.items()},apply))
            pending=None
            if not apply:
                shadow=dict(wave=wave,groups=results,final_state_sha256={k:tensor_sha(v) for k,v in sorted(states.items())})
                if max_global_fraction is not None:shadow['drift']=drift
                shadow_steps=wave_steps;reason='all_local_reflection_stop';break
        targets=states
        deliveries=[];workspace=None;delivery_mode='actual'
        if adaptive and wave<waves:
            request,local=decide(by,reflection_heads,sources,states,results,wave,waves)
            decisions.append(request)
            apply=bool(request['requesters'])
            if not apply and not reflection_diagnostic:
                row=dict(wave=wave,groups=results,deliveries=[],workspace=None,delivery_mode='none')
                if max_global_fraction is not None:row['drift']=drift
                trace.append(row)
                reason='all_local_reflection_stop';break
            if not apply:delivery_mode='diagnostic_shadow'
            pending=(request,local,{k:v.detach().clone() for k,v in states.items()},apply)
        if learn_mode and wave==1:
            choice,local=consent.decide(by,authorized[0],consent_heads,sources,states,
                session=session,episode=episode,explore=consent_shot)
            matched=authorized if choice['mutual'] else []
            if matched and consent_oracle is not None:
                receiver=matched[0][1]
                removal=(receiver,sources[receiver].detach().clone(),states[receiver].detach().clone())
        if discover and wave<waves:
            matched,discovery_row=discovery.choose(by,discovery_heads,sources,states,
                session=session,episode=episode,wave=wave,budget=waves)
            discovery_rows.append(discovery_row);discovered.update(matched)
        if wave<waves:
            # Only mutually consented links can publish real state bytes.
            w=SerialWorkspace(session=session,episode=episode,attempt='wave-'+str(wave),
                population_sha256=pop_sha,payload_sha256=pin({k:tensor_sha(v) for k,v in sorted(states.items())}),
                owners=owners,eligible=sorted(by),limits=WorkspaceLimits(offers=8,requests=8,events=32,
                    published_bytes=1048576))
            for a,b in matched:
                width=bindings[a]['width'];space=bindings[a]['space'];port='state:'+pin([a,b])
                q=w.request(b,port=port,space=space,revision=wave,width=width)
                o=w.publish(a,port=port,space=space,revision=wave,width=width,validity='VALID',
                    value=states[a].reshape(-1))
                w.grant(a,o,q);received=w.consume(b,o,q).reshape(1,-1)
                require(tensor_sha(received)==tensor_sha(states[a]),'exact intergroup received state')
                sources[b]=received
                deliveries.append(dict(sender=a,receiver=b,state_sha256=tensor_sha(received),offer=o,request=q))
            workspace=w.finish()
        row=dict(wave=wave,groups=results,deliveries=deliveries,workspace=workspace)
        if adaptive:row['delivery_mode']=delivery_mode
        if max_global_fraction is not None:row['drift']=drift
        trace.append(row)
    control_drift=None
    if removal is not None:
        k,src,tgt=removal;g=by[k]
        alternative,control=recurrent_collect_latent(g.experts,src,tgt,
            depth_heads=g.private_heads,group_heads=g.group_heads,max_private_steps=max_private_steps,
            max_rounds=max_group_rounds,max_total_recurrent_steps=max_private_steps*max_group_rounds)
        if max_global_fraction is not None:alternative,control_drift=bound(g.target,alternative,max_global_fraction)
        total+=control['actual_recurrent_steps']
        require(total<=preflight,'exact consent counterfactual work')
    for k,g in by.items():
        require(input_pins[k]==(tensor_sha(g.source),tensor_sha(g.target)),'immutable intergroup inputs')
        for e in g.experts:
            g.private_heads[e.id].assert_live(e);g.group_heads[e.id].assert_live(e)
            v=bindings[k]['cores'][e.id]
            require(v['private']==g.private_heads[e.id].sha256 and v['group']==g.group_heads[e.id].sha256,
                'frozen intergroup heads')
    receipt=dict(contract=CONTRACT,population_sha256=pop_sha,bindings=bindings,
        offers=sorted([list(v) for v in sent]),requests=sorted([list(v) for v in asked]),
        mutual_links=[list(v) for v in matched],waves=trace,preflight_steps=preflight,actual_recurrent_steps=total,
        final_state_sha256={k:tensor_sha(v) for k,v in sorted(targets.items())},
        token_generation_calls=0,all_groups_compute_before_transfer=True,host_supplied_consent=True,
        global_cumulative_norm_cap=max_global_fraction is not None,learned_intergroup_routing=False,semantic_verification=False,release_authorized=False)
    if discover:
        require(discovery.validate(by,discovery_heads)==discovery_pins,'frozen local discovery heads')
        receipt.update(host_supplied_consent=False,host_supplied_link_authorization=False,
            host_supplied_eligible_group_scope=True,learned_endpoint_consent=True,
            discovered_links=[list(v) for v in sorted(discovered)],mutual_links=[list(v) for v in sorted(discovered)],
            discovery=dict(contract=discovery.CONTRACT,waves=discovery_rows,peer_ranking_learned=False,
                automatic_technical_alignment=False,private_state_used_for_peer_selection=False))
    if max_global_fraction is not None:receipt['max_global_fraction']=float(max_global_fraction)
    if learn_mode:
        counterfactual=None if removal is None else {**targets,removal[0]:alternative}
        evidence=consent.finish(by,authorized[0],consent_heads,consent_pins,choice,local,targets,counterfactual,
            consent_oracle,learn_consent)
        receipt.update(host_supplied_consent=False,host_supplied_link_authorization=True,
            learned_intergroup_routing=False,learned_endpoint_consent=True,consent_learning=dict(
                contract=consent.CONTRACT,authorized_links=[list(v) for v in authorized],decision=choice,
                removal_control=control,removal_steps=0 if control is None else control['actual_recurrent_steps'],
                **evidence))
        if max_global_fraction is not None:receipt['consent_learning']['removal_drift']=control_drift
    if adaptive:
        evidence=finish(by,reflection_heads,reflection_pins,transitions,reflection_oracle,learn_reflection)
        receipt['global_reflection']=dict(contract='local-global-reflection-v1',termination=reason,
            decisions=decisions,shadow_wave=shadow,shadow_recurrent_steps=shadow_steps,
            applied_recurrent_steps=total-shadow_steps,**evidence)
    return targets,receipt
