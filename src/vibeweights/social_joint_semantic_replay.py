"""Read-only semantic chronology for bounded one-round joint public exchange.

This checks the archived semantic attestations, actual public interventions
and local credit receipts. It neither re-verifies world truth nor replays
numerical head material. Withheld private proposals are never sent to the
archived verifier, including during replay.
"""
from .dialogue_learning import pin, require
from .social_native_text import validate_reply
from .social_semantic_feedback import Feedback, CONTRACT as SEMANTIC
from .social_native_joint import CONTRACT as JOINT
from .social_native_reception import CONTRACT as RECEPTION, INDIVIDUAL_CONTRACT, target, combined_target
from .social_native_maturation import targets
from .social_serial import credit

CONTRACT='native-joint-structured-semantic-replay-v1'

def audit_episode(rec):
    nt=rec['native_text'];b=nt['budget'];s=nt['semantic_feedback'];ex=nt['exchange']
    comm=nt['communication'];rr=nt['reception']
    require(all(b.get(k)==1 for k in ('semantic_feedback','joint_social','local_communication',
        'local_reception','exchange_rounds','causal_social_credit')) and
        not any(b.get(k) for k in ('adaptive_depth','resolved_semantic_learning','stratified_publication')),
        'one-round joint structured replay only')
    require(s['contract']==SEMANTIC and rec['oracle_id']=='semantic-'+s['verifier_sha256']
        and ex['contract']==comm['contract']==nt['joint_social']['contract']==JOINT
        and rr['contract']==RECEPTION and rec['released'] is None,
        'exact joint verifier and runtime contracts')
    owners=sorted(rec['members']);public=comm['published'];private=comm['withheld']
    require(len(owners)<=2 and public==sorted(set(public)) and private==sorted(set(private))
        and not set(public)&set(private) and sorted(public+private)==owners
        and set(comm['decisions'])==set(comm['evidence'])==set(owners)
        and public==sorted(o for o,d in comm['decisions'].items() if d['publish'])
        and ex['public_initial_owners']==public and set(ex['initial'])==set(public)
        and set(ex['private_initial'])==set(private)
        and ex['private_proposals_never_peer_inputs'] and comm['private_proposals_never_peer_inputs'],
        'exact joint public/private partition')
    require(set(rec['contributions'])==set(owners)
        and all(rec['contributions'][o]==ex['private_initial'][o] for o in private),
        'exact withheld receipt preservation')
    proposals={**ex['initial'],**ex['private_initial']}
    require(all(comm['decisions'][o]['proposal_sha256']==pin(proposals[o]) for o in owners),
        'exact joint private/public proposal binding')
    initial=ex['initial'];variants=ex['variants'];active={o:rec['contributions'][o] for o in public}
    require(ex['decisions']==rr['decisions'] and set(rr['decisions'])==set(rr['evidence'])==set(variants)
        ==set(public if len(public)==2 else []),'exact joint reception coverage')
    for o in public:
        if len(public)==2:
            peer=next(p for p in public if p!=o);d=rr['decisions'][o]
            require(set(variants[o])=={'with','without'} and d['peer']==peer
                and d['own_sha256']==pin(initial[o]) and d['peer_sha256']==pin(initial[peer])
                and active[o]==variants[o]['with' if d['receive'] else 'without'],
                'exact public peer intervention')
        else:
            require(ex.get('singleton_reconsideration')==active,'exact singleton reconsideration')
    if len(public)!=1:require('singleton_reconsideration' not in ex,'singleton reconsideration scope')
    actual=[*initial.values(),*ex['private_initial'].values(),
        *(v for pair in variants.values() for v in pair.values()),*ex.get('singleton_reconsideration',{}).values()]
    for v in actual:validate_reply(v,b['max_output_tokens'])
    require(len(actual)==rec['core_calls']==nt['planned_native_calls']==nt['joint_social']['actual_planned_calls']
        and sum(len(v['tokens']) for v in actual)==nt['actual_output_tokens']
        and sum(v['prefix_tokens'] for v in actual)==nt['actual_prefix_tokens']
        and rec['candidate']==sorted(v['text'] for v in active.values()),'exact joint actual native work')
    annotations={}
    for a in s['annotations']:
        require(type(a) is dict and set(a)=={'text_sha256','feedback_sha256','feedback'}
            and pin(a['feedback'])==a['feedback_sha256'],'exact archived annotation digest')
        key=tuple(a['text_sha256']);require(key not in annotations,'unique archived annotation input')
        annotations[key]=a['feedback']
    def archived(texts):
        key=tuple(pin(t) for t in texts)
        require(key in annotations,'actual public response requires archived annotation')
        return annotations[key]
    f=Feedback(archived,rec['oracle_id'])
    cache={}
    def assessment(group):
        key=tuple(sorted(group))
        if key not in cache:
            if list(key)==public:outputs=active
            elif not key:outputs={}
            else:
                require(len(public)==2 and len(key)==1,'bounded public removal')
                outputs={key[0]:variants[key[0]]['without']}
            cache[key]=f.evaluate(outputs)
        return cache[key]
    full=assessment(public);empty=assessment(())
    without={o:assessment([p for p in public if p!=o]) for o in public}
    solo={o:assessment([o]) for o in public}
    marginal,participation,independent=credit(full,without,empty,solo)
    maturation=targets(full,without,empty,solo)
    require(full==dict(verified=rec['verified'],utility=rec['utility']) and empty==nt['empty']
        and without==rec['without'] and solo==nt['solo'] and marginal==rec['marginal']
        and participation==nt['participation'] and independent==nt['independent']
        and maturation==nt['social_maturation'],'exact public group and removal judgments')
    # Only public initial proposals enter this replay. For two public owners
    # their initial/variant texts are already available to the original verifier.
    f.observe_opportunities(initial,ex)
    individual=bool(b.get('individual_reception_credit'))
    require((rr.get('credit_contract')==comm.get('reception_credit_contract')==INDIVIDUAL_CONTRACT)
        if individual else ('credit_contract' not in rr and 'reception_credit_contract' not in comm),
        'exact joint individual credit contract')
    if b.get('resolved_public_semantic_learning'):
        require(individual and b['resolved_public_semantic_learning']==1,'exact joint public learning contract')
        resolution=f.public_learning_resolution(ex)
        recorded=nt['public_learning_resolution'];requested=recorded['requested_learning']
        control=bool(b.get('consented_publication_control'))
        if control:
            require(not requested and len(owners)==2 and owners==public==rec['self_activated']
                and not rec['shot_ids'] and not b.get('publication_shot')
                and all(d.get('consented_publication_control') is True and not d['publication_shot'] for d in comm['decisions'].values()),
                'exact frozen consented publication control')
        else:require(all('consented_publication_control' not in d for d in comm['decisions'].values()),
            'publication control requires explicit budget')
        require(type(requested) is bool and recorded=={**resolution,'requested_learning':requested,
            'effective_learning':requested and bool(public) and resolution['all_public_responses_classified']},
            'exact archived public semantic learning resolution')
        if not recorded['effective_learning']:
            require(not rec['updates'] and not rr['updates'] and not comm['updates'],
                'unclassified or frozen public episode cannot update')
    else:require('public_learning_resolution' not in nt,'public learning resolution is opt-in')
    for o in sorted(rr['decisions']):
        pair={arm:f.evaluate({**active,o:variants[o][arm]}) for arm in ('with','without')}
        reward,reason=target(pair['with'],pair['without'])
        expected=dict(assessments=pair,target=reward,reason=reason,
            fixed_other_response_sha256=pin({k:v for k,v in active.items() if k!=o}))
        if individual:
            single={arm:f.evaluate({o:variants[o][arm]}) for arm in ('with','without')}
            expected.update(combined_target(pair,single),individual_assessments=single)
        require(expected==rr['evidence'][o],'exact joint reception causal evidence')
    # Reconstruct the original publication target from public group/removal
    # and peer-reception judgments. No withheld proposal earns public credit.
    for o in owners:
        if o not in public:
            expected=dict(target=None,reason='withheld_no_public_causal_observation',
                group_marginal=None,receiver_effect=None)
        else:
            row=maturation['activation'][o]
            g=row['marginal'] if row['participation']!=0 else None
            peer=next((k for k in public if k!=o),None)
            e=rr['evidence'][peer] if peer is not None else None
            i=e['target'] if e is not None else None
            individual_only=bool(individual and e is not None and i is not None and e['group_target'] is None and e['individual_target']==i)
            effects=[v for v in (g,i) if v is not None and v!=0]
            if individual_only and g is not None and g!=0: reward,reason=g,'verified_public_group_effect_priority'
            elif not effects:reward,reason=None,'unresolved_or_redundant_public_contribution'
            elif min(effects)<0<max(effects):reward,reason=None,'conflicting_group_and_receiver_effects'
            else:reward,reason=max(effects,key=abs),'verified_public_causal_effect'
            expected=dict(target=reward,reason=reason,group_marginal=g,receiver_effect=i,receiver=peer)
            if individual:expected['receiver_effect_individual_only']=individual_only
        require(expected==comm['evidence'][o],'exact joint publication causal evidence')
    if b.get('joint_stratified_publication'):
        require(b['joint_stratified_publication']==b.get('resolved_public_semantic_learning')==1
            and not b.get('consented_publication_control') and all('fit' in u for u in comm['updates']),
            'explicit joint stratified publication receipt')
    elif b.get('joint_canonical_publication'):
        from .social_canonical_ridge_reference import POLICY as CANONICAL
        require(b['joint_canonical_publication']==b.get('resolved_public_semantic_learning')==1
            and not b.get('consented_publication_control') and not b.get('joint_stratified_publication')
            and all(u.get('fit',{}).get('policy')==CANONICAL for u in comm['updates']),
            'explicit canonical joint publication receipt')
    else:require(all('fit' not in u for u in comm['updates']),'legacy joint publication update contract')
    for part in (rr,comm):
        eligible=[o for o in sorted(part['evidence']) if part['evidence'][o]['target'] is not None]
        updates=part['updates']
        require(not updates or [u['owner'] for u in updates]==eligible,'all-or-none qualified joint updates')
        require(all(u['owner'] in public and u['target']==part['evidence'][u['owner']]['target'] for u in updates),
            'exact joint public target binding')
    require(f.receipt(individual_credit=individual)==s and f.calls==rec['oracle_calls'],
        'exact joint structured annotation chronology')
    return dict(contract=CONTRACT,annotations=f.calls,evaluations=len(f.evaluations),
        public_owners=public,withheld_owners=private,opportunities=f.opportunities,
        archived_attestations_reused=True,numerical_head_replay=False,
        native_regeneration=False,evidence_truth_independently_proven=False)
