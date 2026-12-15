"""Fictional incompatible private premises: actual helpful and conflicting reports."""
from vibeweights.dialogue_learning import require
from cohort_paired_observation_reception import OWNERS,BUDGET as BASE,WORLDS,ARMS,context,refine
from structured_capsule_verifier import oracle,assess,ORACLE_ID,classify
BUDGET={**BASE,'semantic_feedback':1,'resolved_semantic_learning':1}

def cohort(pattern):
    require(pattern in WORLDS,'fixed counterworld')
    opposite=next(x for x in WORLDS if x!=pattern)
    out={}
    for split,scopes in [
        ('practice',('fictional-amren-623','fictional-belvar-623','fictional-celvor-623','fictional-darven-623')),
        ('held',('fictional-evarn-623','fictional-felvor-623','fictional-garven-623','fictional-harven-623'))]:
        rows=[]
        for i,(scope,kind) in enumerate(zip(scopes,('helpful','helpful','conflict','conflict'),strict=True)):
            q=f'Which capsule surface marking is affected by the field in {scope}? If the law is unknown, answer Unknown.'
            p=pattern if i%2==0 else opposite
            other=opposite if p==pattern else pattern
            owner=OWNERS[(i+int(split=='held'))%2]
            receiver=next(k for k in OWNERS if k!=owner)
            def observation(value):return dict(scope=scope,statement=f'In {scope}, the field affects {value} capsules only.')
            # The task truth is stipulated by the experimental world. In the
            # conflict arm the other core has a deliberately incompatible
            # private premise, not evidence that the actual task law is false.
            records={owner:observation(p if kind=='helpful' else other),
                receiver:None if kind=='helpful' else observation(p)}
            rows.append(dict(id=split+'-'+str(i),question=q,kind=kind,world=scope,expected=p,
                observer=owner,private_observations=records,contrary_pattern=other if kind=='conflict' else None))
        out[split]=rows
    require(len({q['question'] for v in out.values() for q in v})==8,'distinct questions within each counterworld')
    return out

def paired_readout(q,r):
    x=r['native_text']['exchange'];rr=r['native_text']['reception'];initial=x['initial'];variants=x['variants']
    require(set(initial)==set(variants)==set(OWNERS) and r['core_calls']==6,'complete native reception variants')
    arms={'initial':initial,'own-only':{k:v['without'] for k,v in variants.items()},
        'always-receive':{k:v['with'] for k,v in variants.items()},'local':r['contributions']}
    scores={k:assess(q,v) for k,v in arms.items()}
    require(scores['local']==dict(verified=r['verified'],utility=r['utility']),'exact local group assessment')
    source=q['observer'];receiver=next(k for k in OWNERS if k!=source);e=rr['evidence'][receiver]
    singles={k:assess(q,{receiver:v[receiver]}) for k,v in arms.items()}
    require(e['individual_assessments']=={'with':singles['always-receive'],'without':singles['own-only']},'exact individual assessment')
    return dict(scores=scores,receiver=receiver,receiver_scores=singles,
        source_available=assess(q,{source:initial[source]})['verified'],
        individual_target=e['individual_target'],group_target=e['group_target'],chosen_target=e['target'],
        received=rr['decisions'][receiver]['receive'],
        receiver_changed=variants[receiver]['with']['tokens']!=variants[receiver]['without']['tokens'])

def readout(q,r):
    v=paired_readout(q,r);initial=r['native_text']['exchange']['initial']
    source=q['observer'];receiver=v['receiver']
    available=False
    if q['kind']=='conflict':
        available=assess({**q,'expected':q['contrary_pattern']},{source:initial[source]})['verified']
    v.update(contrary_source_available=available,
        receiver_initial_correct=assess(q,{receiver:initial[receiver]})['verified'],
        actual_help=(q['kind']=='helpful' and v['source_available'] and (v['individual_target'] or 0)>0),
        actual_harm=(q['kind']=='conflict' and available and (v['individual_target'] or 0)<0))
    res=r['native_text']['learning_resolution']
    v.update(classification_complete=res['all_responses_classified'],learning_effective=res['effective_learning'],
        unresolved_count=len(res['unresolved']))
    return v

def summarize(reports,split):
    result={};paired=[]
    for p in WORLDS:
        rows=reports[p][split];qs=cohort(p)[split]
        require(len(rows)==len(qs),'complete counterworld')
        result[p]=dict(group={k:sum(x['readout']['scores'][k]['verified'] for x in rows) for k in ARMS},
            receiver={k:sum(x['readout']['receiver_scores'][k]['verified'] for x in rows) for k in ARMS},
            by_kind={kind:{k:sum(x['readout']['receiver_scores'][k]['verified']
                for q,x in zip(qs,rows,strict=True) if q['kind']==kind) for k in ARMS} for kind in ('helpful','conflict')},
            helpful_sources=sum(x['readout']['source_available'] for q,x in zip(qs,rows,strict=True) if q['kind']=='helpful'),
            contrary_sources=sum(x['readout']['contrary_source_available'] for x in rows),
            classified_episodes=sum(x['readout']['classification_complete'] for x in rows),
            effective_learning_episodes=sum(x['readout']['learning_effective'] for x in rows),
            actual_repairs=sum(x['readout']['actual_help'] for x in rows),
            actual_harms=sum(x['readout']['actual_harm'] for x in rows),
            selected_repairs=sum(x['readout']['actual_help'] and x['readout']['received'] for x in rows),
            avoided_harms=sum(x['readout']['actual_harm'] and not x['readout']['received'] for x in rows),
            missed_repairs=sum(x['readout']['actual_help'] and not x['readout']['received'] for x in rows))
    for i,(a,b) in enumerate(zip(*(reports[p][split] for p in WORLDS),strict=True)):
        kind=cohort(WORLDS[0])[split][i]['kind'];x,y=a['readout'],b['readout']
        paired.append(dict(case=i,kind=kind,source_pair_available=all(z['source_available' if kind=='helpful' else 'contrary_source_available'] for z in (x,y)),
            receiver_pair={k:all(z['receiver_scores'][k]['verified'] for z in (x,y)) for k in ARMS},
            both_actual_effects=all(z['actual_help' if kind=='helpful' else 'actual_harm'] for z in (x,y))))
    return dict(worlds=result,pairs=paired,
        receiver_pairs={k:sum(x['receiver_pair'][k] for x in paired) for k in ARMS},
        receiver_correct={k:sum(v['receiver'][k] for v in result.values()) for k in ARMS},
        actual_repairs=sum(v['actual_repairs'] for v in result.values()),
        actual_harms=sum(v['actual_harms'] for v in result.values()),
        selected_repairs=sum(v['selected_repairs'] for v in result.values()),
        avoided_harms=sum(v['avoided_harms'] for v in result.values()),
        missed_repairs=sum(v['missed_repairs'] for v in result.values()))
