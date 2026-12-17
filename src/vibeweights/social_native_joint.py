"""Joint local publication and reception over existing SocialPopulation.

Only actually published initial proposals can enter another owner's native
call, including diagnostic alternatives. Private withholding is not a
negative public observation. Publication is a one-round participation
decision; there is no second final publication gate in this reference mode.
"""
from .dialogue_learning import pin,require
from .social_native_text import validate_reply
from .social_native_exchange import plan
from .social_native_reception import refine
from .social_native_communication import commit_updates

CONTRACT='native-joint-social-v1'

def publication_shot(session,episode,owner):
    # Reproducible owner-local exploration opportunity, independent of score.
    return int(pin([CONTRACT,'publication-shot',session,episode,owner])[:8],16)%4==0

def prepare_exchange(pop,session,episode,impulse,question,group,initial,limit,decisions,*,explore,control=False):
    require(len(group)<=2 and set(group)==set(decisions)==set(initial),'bounded joint social group')
    require(type(control) is bool and not (control and explore),'separate consented publication control')
    for owner,d in sorted(decisions.items()):
        shot=bool(explore and publication_shot(session,episode,owner))
        d['publication_shot']=shot
        if control:d['consented_publication_control']=True
        d['publish']=bool(d['publish'] or shot or control)
    public=sorted(k for k,d in decisions.items() if d['publish'])
    visible={k:initial[k] for k in public}
    groups,_=plan(public,1)
    responses,exchange,usage,state=refine(pop,session,impulse,question,public,groups,visible,limit)
    # Count private initial calls but never send private text to another core.
    private={k:initial[k] for k in group if k not in visible}
    usage['native_calls']+=len(private)
    usage['output_tokens']+=sum(len(v['tokens']) for v in private.values())
    usage['prefix_tokens']+=sum(v['prefix_tokens'] for v in private.values())
    if len(public)==2:
        # Exact own-only reconsiderations already executed in paired variants.
        # Removing a sender removes its output AND its information from the
        # remaining peer, with matched reconsideration depth.
        for owner in public:responses[(owner,)]={owner:exchange['variants'][owner]['without']}
    elif len(public)==1:
        owner=public[0];core=pop.cores[owner]
        own=(initial[owner]['text'],initial[owner]['terminated'])
        core.assert_live()
        result=validate_reply(core.refine_text(question,own,(),limit),limit)
        core.assert_live()
        responses[(owner,)]={owner:result}
        exchange['singleton_reconsideration']={owner:result}
        usage['native_calls']+=1
        usage['output_tokens']+=len(result['tokens']);usage['prefix_tokens']+=result['prefix_tokens']
    exchange.update(contract=CONTRACT,private_initial=private,public_initial_owners=public,
        private_proposals_never_peer_inputs=True,matched_public_removal_reconsideration=True)
    return public,responses,exchange,usage,state

def learn_publication(db,session,episode,local,decisions,maturation,reception,*,enabled,individual_credit=False,stratified=False,canonical=False):
    public=sorted(k for k,v in decisions.items() if v['publish'])
    evidence={};rewards={}
    for owner in sorted(decisions):
        if owner not in public:
            evidence[owner]=dict(target=None,reason='withheld_no_public_causal_observation',
                group_marginal=None,receiver_effect=None)
            continue
        row=maturation['activation'][owner]
        group_effect=row['marginal'] if row['participation']!=0 else None
        peer=next((k for k in public if k!=owner),None)
        receiver_effect=None;individual_only=False
        if peer is not None:
            receiver_row=reception['evidence'][peer]
            receiver_effect=receiver_row['target']
            individual_only=bool(individual_credit and receiver_effect is not None
                and receiver_row['group_target'] is None and receiver_row['individual_target']==receiver_effect)
        effects=[v for v in (group_effect,receiver_effect) if v is not None and v!=0]
        if individual_only and group_effect is not None and group_effect!=0:
            reward=group_effect;reason='verified_public_group_effect_priority'
        elif not effects:
            reward=None;reason='unresolved_or_redundant_public_contribution'
        elif min(effects)<0<max(effects):
            reward=None;reason='conflicting_group_and_receiver_effects'
        else:
            reward=max(effects,key=abs);reason='verified_public_causal_effect'
        rewards[owner]=reward
        evidence[owner]=dict(target=reward,reason=reason,group_marginal=group_effect,
            receiver_effect=receiver_effect,receiver=peer)
        if individual_credit:evidence[owner]['receiver_effect_individual_only']=individual_only
    updates=commit_updates(db,session,episode,local,rewards,enabled=enabled,joint_stratified=stratified,canonical=canonical)
    result=dict(contract=CONTRACT,published=public,withheld=sorted(set(decisions)-set(public)),
        decisions=decisions,evidence=evidence,updates=updates,all_decisions_before_oracle=True,
        private_proposals_never_peer_inputs=True,withheld_public_credit=False,
        central_assignment=False,release_authorized=False)
    if individual_credit:
        from .social_native_reception import INDIVIDUAL_CONTRACT
        result['reception_credit_contract']=INDIVIDUAL_CONTRACT
    return result
