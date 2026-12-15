"""Actual local publication learning with exact frozen Phi parent/old specialist.
Only publication decisions are assessed here; private native work is equal.
Existing SocialPopulation journal, no alternate runtime or answer selector.
"""
import argparse,json,zipfile
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import pin,require
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_native_text import POLICY
from vibeweights.social_native_communication import head,install
from probe_actual_local_reception import peers,cohort as prior548
from probe_actual_specialist_social_maturation import prepare as prepare_original,stimulus,WIDTH,IMPULSE,STRATIFIED_POLICY,setup,sha,dump
from probe_native_bootstrap_comparison import load_candidate
from cohort_context_publication import cohort,oracle,readout,totals,OWNERS,BUDGET
CONTRACT='dev595-native-context-publication-v1'
SESSION='native-context-publication-595'
def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    rows=cohort()
    with zipfile.ZipFile(archive) as z:prior=json.loads(z.read('report.json'))
    require(not {q['question'] for q in prior['cohort']}&{q['question'] for v in rows.values() for q in v}
        and not {q['question'] for v in prior548().values() for q in v}&{q['question'] for v in rows.values() for q in v},
        'fresh questions relative to original material and prior receiver')
    prepare_original(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=rows,cohort_sha256=pin(rows),
        material_report_sha256=sha(output/'material'/'report.json'),budget=BUDGET,practice=[],held=[],admission=False))
def population(c,cores):
    return SocialPopulation(c,cores,width=WIDTH,credit_policy=POLICY,impulse_source_sha256=IMPULSE,head_policy=STRATIFIED_POLICY)
def snapshot(c):
    install(c.db)
    return {k:dict(weights=w.tolist(),revision=rev,sha256=h) for k in OWNERS
        for w,rev,h in [head(c.db,SESSION,k,WIDTH+66)]}
def episode(p,q,learn):
    return p.run(SESSION,q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id='fixed-context-publication-595',
        text_budget=BUDGET,all_active=True,learn=learn)
def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact prospective publication cohort')
    cores=peers(output,r);c=Cooperation(output/'episodes.sqlite')
    try:
        p=population(c,cores);r['initial_heads']=snapshot(c);c.db.commit()
        for q in cohort()['practice']:
            x=episode(p,q,True);r['practice'].append(dict(receipt=x,readout=readout(q,x)));dump(output/'report.json',r)
        r['heads_before_held']=snapshot(c);c.db.commit()
        for q in cohort()['held']:
            x=episode(p,q,False);v=readout(q,x)
            require(not v['updates'] and not x['updates'] and x['released'] is None,'frozen held publication')
            r['held'].append(dict(receipt=x,readout=v));dump(output/'report.json',r)
        require(snapshot(c)==r['heads_before_held'],'exact frozen publication heads')
        require(sum(p.calls for p in cores)==sum(x['receipt']['core_calls'] for v in (r['practice'],r['held']) for x in v)==32,'all actual native calls accounted')
        require(c.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact publication journal')
        r.update(status='COMPLETED',totals=totals(r['held']),native_calls=32,
            publication_updates=sum(len(x['readout']['updates']) for x in r['practice']),
            frozen_core_material=True,held_heads_frozen=True,all_private_proposals_before_feedback=True,
            same_actual_proposals_for_all_readouts=True,independent_native_runs_per_arm=False,
            native_core_training_steps=0,semantic_perception_proven=False,admission=False)
        dump(output/'report.json',r)
    finally:c.close()
def cold(output):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact completed report')
    cores=peers(output,r);c=Cooperation(output/'episodes.sqlite')
    try:
        p=population(c,cores);require(snapshot(c)==r['heads_before_held'],'exact cold publication heads')
        c.db.commit()
        for split in ('practice','held'):
            for q,v in zip(cohort()[split],r[split],strict=True):
                x=episode(p,q,split=='practice')
                require(x=={**v['receipt'],'historical':True} and readout(q,x)==v['readout'],'exact archived publication receipt')
        require(snapshot(c)==r['heads_before_held'] and sum(p.calls for p in cores)==0,'historical readback without native regeneration')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
            native_outputs_regenerated=False,admission=False))
    finally:c.close()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
