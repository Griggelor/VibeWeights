"""Fictional incompatible private premises: actual helpful and conflicting reports."""
from vibeweights.dialogue_learning import require
from cohort_paired_observation_reception import (OWNERS,BUDGET,WORLDS,ARMS,context,refine,oracle,assess,
    readout as paired_readout)

def cohort(pattern):
    require(pattern in WORLDS,'fixed counterworld')
    opposite=next(x for x in WORLDS if x!=pattern)
    out={}
    for split,scopes in [
        ('practice',('fictional-halven-618','fictional-rasten-618','fictional-nervan-618','fictional-kelvar-618')),
        ('held',('fictional-sarnek-618','fictional-dralven-618','fictional-berven-618','fictional-torval-618'))]:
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
