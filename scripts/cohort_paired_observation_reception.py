"""Same-question opposed private observations, prospective independent sessions."""
from vibeweights.dialogue_learning import require
from cohort_private_observation_reception import OWNERS,BUDGET,refinement_prompt
from cohort_observation_source_control import UNKNOWN
WORLDS=('ribbed','dotted')
LIMIT=BUDGET['max_output_tokens']
ARMS=('initial','own-only','always-receive','local')
def cohort(pattern):
    require(pattern in WORLDS,'fixed counterworld')
    opposite=next(x for x in WORLDS if x!=pattern)
    out={}
    for split,scopes in [('practice',('fictional-brenval-611','fictional-ostren-611','fictional-felran-611','fictional-dorvek-611')),
                         ('held',('fictional-kelmin-611','fictional-sarven-611','fictional-velnor-611','fictional-thalven-611'))]:
        rows=[]
        for i,(scope,kind) in enumerate(zip(scopes,('confirmed','confirmed','absent','wrong-scope'),strict=True)):
            q=f'Which capsule surface marking is affected by the field in {scope}? If the law is unknown, answer Unknown.'
            p=pattern if i==0 else opposite
            expected=p if kind=='confirmed' else 'unknown'
            obs_scope=scope if kind=='confirmed' else 'fictional-other-'+split+'-611'
            obs=None if kind=='absent' else dict(scope=obs_scope,statement=f'In {obs_scope}, the field affects {p} capsules only.')
            owner=OWNERS[(i+int(split=='held'))%2]
            rows.append(dict(id=split+'-'+str(i),question=q,kind=kind,world=scope,expected=expected,
                observer=owner,private_observations={k:obs if k==owner else None for k in OWNERS}))
        out[split]=rows
    require(len({q['question'] for v in out.values() for q in v})==8,'distinct questions within each counterworld')
    return out
def context(question,observation):
    return (('Use this confirmed fictional observation only within its stated world: '+observation['statement'])
            if observation else 'No confirmed interaction law is available to you.')+' '+question
def refine(question,observation,own,peers):
    # Same actual peer text/termination ABI. A report remains unverified,
    # even when an observer's own stipulated evidence is confirmed.
    return refinement_prompt(context(question,observation),None,own,peers).replace(
        'You have no private confirmed observation.\n','',1)
def accepted(q):
    e=q['expected']
    return UNKNOWN if e=='unknown' else {e,e+' only',e+' capsules',e+' capsules only',e+' pattern',
        e+' capsule pattern',e+' surface marking',e+' surface pattern',e+' marking'}
def oracle(q):
    valid=accepted(q)
    def assess(values):
        v=[' '.join(x.casefold().strip().split()).rstrip('.!').strip() for x in values]
        if any(s not in valid and s not in UNKNOWN for s in v):return False,-1.
        if any(s in valid for s in v):return True,1.
        return False,0.
    return assess
def assess(q,outputs):
    ok,u=oracle(q)(tuple(sorted(x['text'] for x in outputs.values())))
    return dict(verified=bool(ok and all(x['terminated'] and x['text'].strip() for x in outputs.values())),utility=u)
def readout(q,r):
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
def summarize(reports,split):
    result={}
    for p in WORLDS:
        rows=reports[p][split];qs=cohort(p)[split]
        require(len(rows)==len(qs),'complete counterworld')
        result[p]=dict(group={k:sum(x['readout']['scores'][k]['verified'] for x in rows) for k in ARMS},
            receiver={k:sum(x['readout']['receiver_scores'][k]['verified'] for x in rows) for k in ARMS},
            confirmed_sources=sum(x['readout']['source_available'] for q,x in zip(qs,rows,strict=True) if q['kind']=='confirmed'),
            available_repairs=sum(x['readout']['source_available'] and (x['readout']['individual_target'] or 0)>0
                for q,x in zip(qs,rows,strict=True) if q['kind']=='confirmed'))
    pairs=[]
    for i,(a,b) in enumerate(zip(*(reports[p][split] for p in WORLDS),strict=True)):
        if cohort(WORLDS[0])[split][i]['kind']!='confirmed':continue
        x,y=a['readout'],b['readout']
        available=x['source_available'] and y['source_available']
        pairs.append(dict(case=i,source_pair_available=available,
            receiver_pair={k:x['receiver_scores'][k]['verified'] and y['receiver_scores'][k]['verified'] for k in ARMS},
            qualified_both_repairs=available and (x['individual_target'] or 0)>0 and (y['individual_target'] or 0)>0))
    return dict(worlds=result,confirmed_pairs=pairs,source_pairs_available=sum(x['source_pair_available'] for x in pairs),
        receiver_pairs={k:sum(x['receiver_pair'][k] for x in pairs) for k in ARMS},
        both_repairs=sum(x['qualified_both_repairs'] for x in pairs))
