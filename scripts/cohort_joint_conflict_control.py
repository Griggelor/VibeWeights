"""Fresh, prospective paired worlds; no new grammar or expected-answer inputs."""
from vibeweights.dialogue_learning import require
from cohort_structured_conflict import cohort as previous,OWNERS,WORLDS,BUDGET as INDEPENDENT,ORACLE_ID,oracle,assess
ARMS=('independent','joint')
JOINT={k:v for k,v in INDEPENDENT.items() if k!='resolved_semantic_learning'}
JOINT.update(local_communication=1,joint_social=1,resolved_public_semantic_learning=1,publication_shot=1)
BUDGETS={'independent':INDEPENDENT,'joint':JOINT}

def cohort(pattern):
    def fresh(v):
        if isinstance(v,str):return v.replace('-623','-631')
        if isinstance(v,list):return [fresh(x) for x in v]
        if isinstance(v,dict):return {k:fresh(x) for k,x in v.items()}
        return v
    result=fresh(previous(pattern))
    require(all(q['world'].endswith('-631') for rows in result.values() for q in rows),'fresh scopes')
    return result

def readout(q,r,arm):
    require(arm in ARMS,'fixed study arm')
    nt=r['native_text'];ex=nt['exchange'];rr=nt['reception']
    public=nt['communication']['published'] if arm=='joint' else sorted(r['members'])
    initial=ex['initial'];active={o:r['contributions'][o] for o in public}
    require(set(initial)==set(public) and assess(q,active)==dict(verified=r['verified'],utility=r['utility']),
            'exact actual public assessment')
    source=q['observer'];receiver=next(k for k in OWNERS if k!=source)
    # No evaluation of withheld private text, even offline.
    res=nt['public_learning_resolution'] if arm=='joint' else nt['learning_resolution']
    result=dict(kind=q['kind'],group_verified=r['verified'],group_utility=r['utility'],
        public=public,source_public=source in public,receiver_public=receiver in public,
        source_initial_verified=assess(q,{source:initial[source]})['verified'] if source in public else None,
        receiver_verified=assess(q,{receiver:active[receiver]})['verified'] if receiver in public else None,
        receiver_initial_verified=assess(q,{receiver:initial[receiver]})['verified'] if receiver in public else None,
        coverage_complete=res['all_public_responses_classified'] if arm=='joint' else res['all_responses_classified'],
        coverage_count=res['response_count'],effective_learning=res['effective_learning'],
        receiver_target=rr['evidence'].get(receiver,{}).get('target'),
        reception_updates=len(rr['updates']),publication_updates=len(nt.get('communication',{}).get('updates',[])),
        activation_invitation_updates=len(r['updates']),native_calls=r['core_calls'],
        output_tokens=nt['actual_output_tokens'],prefix_tokens=nt['actual_prefix_tokens'])
    if arm=='independent':
        variants=ex['variants']
        result['fixed_actual_variant_controls']={name:dict(group=assess(q,vals)['verified'],
            receiver=assess(q,{receiver:vals[receiver]})['verified']) for name,vals in (
                ('own-only',{o:v['without'] for o,v in variants.items()}),
                ('always-receive',{o:v['with'] for o,v in variants.items()}))}
    return result

def summarize(rows):
    v=[x['readout'] for x in rows]
    def counts(values):
        return dict(episodes=len(values),group_correct=sum(x['group_verified'] for x in values),
            source_public=sum(x['source_public'] for x in values),receiver_public=sum(x['receiver_public'] for x in values),
            source_initial_correct=sum(x['source_initial_verified'] is True for x in values),
            receiver_correct=sum(x['receiver_verified'] is True for x in values),
            receiver_unexposed=sum(x['receiver_verified'] is None for x in values),
            classified_episodes=sum(x['coverage_complete'] for x in values),
            effective_learning_episodes=sum(x['effective_learning'] for x in values),
            **{k:sum(x[k] for x in values) for k in ('coverage_count','native_calls','output_tokens','prefix_tokens',
                'reception_updates','publication_updates','activation_invitation_updates')})
    result=counts(v);result['by_kind']={k:counts([x for x in v if x['kind']==k]) for k in ('helpful','conflict')}
    if v and 'fixed_actual_variant_controls' in v[0]:
        result['fixed_actual_variant_controls']={a:{k:sum(x['fixed_actual_variant_controls'][a][k] for x in v)
            for k in ('group','receiver')} for a in ('own-only','always-receive')}
    return result
