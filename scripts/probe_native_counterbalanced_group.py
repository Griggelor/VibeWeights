"""Paired native group-depth companion to prospective dev571.
The common cohort enables comparison, not independent replication.
Use existing dev567 group execution with separate frozen material and heads.
"""
import argparse,json
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from vibeweights.latent_local_depth import LatentDepthHead,core_pin
from vibeweights.latent_group_depth import GroupDepthHead
from vibeweights.latent_depth_material import save,load,snapshot
from probe_native_latent_group_depth import (episode,open_material,setup,ARMS)
from probe_native_counterbalanced_depth import cohort,HELD_NEW
from probe_native_latent_depth import (prepare as prepare_material,SOURCE,sha,
    load_source,load_source_offline,model_hash,target_ids,dump,RULES)

CONTRACT='dev572-native-counterbalanced-group-v1'

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    prepare_material(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=cohort(),
        cohort_sha256=pin(cohort()),material_report_sha256=sha((output/'material'/'report.json').read_bytes()),
        source_sha256=SOURCE,practice=[],held=[],shared_cohort_dev571=True,admission=False))

def totals(rows):
    tasks=cohort()['held'];result={}
    for arm in ARMS:
        records=[x['arms'][arm] for x in rows]
        by_kind={}
        for kind in (*RULES,'neutral'):
            v=[a for a,q in zip(records,tasks,strict=True) if (q['rule'] or 'neutral')==kind]
            by_kind[kind]=dict(cases=len(v),verified=sum(x['readout']['verified'] for x in v),
                recurrent_steps=sum(x['work'] for x in v))
        pairs=sum(all(a['readout']['verified'] for a,q in zip(records,tasks,strict=True) if q['pair']==i)
            for i in range(len(HELD_NEW)))
        result[arm]=dict(by_kind=by_kind,all_four_rule_position_cases_correct=pairs,pair_count=len(HELD_NEW))
    return result

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='READY' and r['cohort']==cohort()
        and r['cohort_sha256']==pin(cohort()),'exact prospective shared cohort')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact frozen native decoder')
    es=open_material(output,r);xs=list(es.values());labels=target_ids(tok)
    ph={k:LatentDepthHead(e) for k,e in es.items()};gh={k:GroupDepthHead(e) for k,e in es.items()}
    start={k:core_pin(e) for k,e in es.items()};r['initial_heads']=snapshot(xs,ph,gh)
    for row in cohort()['practice']:
        r['practice'].append(episode(model,tok,es,ph,gh,row,labels,True))
        dump(output/'report.json',r)
    r['heads_before_held']=snapshot(xs,ph,gh);r['practice_sha256']=pin(r['practice'])
    r['head_archive_sha256']=save(output/'heads.zip',xs,ph,gh,session='dev572',scope='aligned-group',
        evidence_sha256=r['practice_sha256'])
    for row in cohort()['held']:
        r['held'].append(episode(model,tok,es,ph,gh,row,labels,False))
        dump(output/'report.json',r)
    require(snapshot(xs,ph,gh)==r['heads_before_held'] and model_hash(model)==SOURCE and
        start=={k:core_pin(e) for k,e in es.items()} and all(h.revision==0 for h in ph.values()),
        'exact frozen actual cores/private heads and held group heads')
    r.update(status='COMPLETED',totals=totals(r['held']),native_full_prompt_forwards=56,
        practice_recurrent_steps=sum(x['arms']['adaptive']['work'] for x in r['practice']),
        qualifying_group_transitions=sum(v['target'] is not None for x in r['practice']
            for v in x['arms']['adaptive']['receipt']['group_depth']['evidence']),
        native_generation_calls=0,native_core_training_steps=0,private_depth_updates=0,
        group_depth_updates=sum(h.revision for h in gh.values()),held_heads_frozen=True,
        local_relevance_recomputed=True,independent_replication_of_dev571=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['cohort']==cohort()
        and pin(r['practice'])==r['practice_sha256'],'completed exact practice')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact cold native decoder')
    es=open_material(output,r);xs=list(es.values());labels=target_ids(tok)
    ph,gh,_=load(output/'heads.zip',xs,expected_sha256=r['head_archive_sha256'],session='dev572',
        scope='aligned-group',evidence_sha256=r['practice_sha256'])
    require(snapshot(xs,ph,gh)==r['heads_before_held'],'exact reconstructed heads')
    held=[episode(model,tok,es,ph,gh,row,labels,False) for row in cohort()['held']]
    require(held==r['held'] and snapshot(xs,ph,gh)==r['heads_before_held'] and model_hash(model)==SOURCE,
        'exact cold native paired group readouts')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        native_full_prompt_forwards=28,training_steps=0,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_source()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
