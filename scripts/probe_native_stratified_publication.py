"""Two independent native policy arms, matched actual frozen private proposals."""
import argparse,json,zipfile
from pathlib import Path
from vibeweights.coalition import Cooperation
from vibeweights.dialogue_learning import require,pin
from vibeweights.social_publication_replay import audit
from probe_native_context_publication import population,peers,prepare_original,stimulus,WIDTH,setup,sha,dump,head,install
from probe_native_bootstrap_comparison import load_candidate
from cohort_context_publication import cohort as prior596
from cohort_stratified_publication import cohort,oracle,readout,totals,OWNERS,POLICIES,BUDGETS
CONTRACT='dev606-native-stratified-publication-v1'
def session(arm):return 'native-publication-606-'+arm
def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    rows=cohort()
    with zipfile.ZipFile(archive) as z:old=json.loads(z.read('report.json'))
    previous={q['question'] for q in old['cohort']}|{q['question'] for v in prior596().values() for q in v}
    require(not previous&{q['question'] for v in rows.values() for q in v},'fresh questions relative to original material and dev596')
    prepare_original(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=rows,cohort_sha256=pin(rows),
        material_report_sha256=sha(output/'material'/'report.json'),budgets=BUDGETS,arms={},admission=False))
def snapshot(c,arm):
    install(c.db)
    return {k:dict(weights=w.tolist(),revision=rev,sha256=h) for k in OWNERS
        for w,rev,h in [head(c.db,session(arm),k,WIDTH+66)]}
def episode(p,arm,q,learn):
    return p.run(session(arm),q['id'],stimulus(q['question']),q['question'],oracle(q),oracle_id='fixed-publication-606',
        text_budget=BUDGETS[arm],all_active=True,learn=learn)
def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()) and r['budgets']==BUDGETS,'exact prospective comparison')
    for arm in POLICIES:
        cs=peers(output,r);c=Cooperation(output/(arm+'.sqlite'))
        try:
            p=population(c,cs);v=dict(initial_heads=snapshot(c,arm),practice=[],held=[]);r['arms'][arm]=v;c.db.commit()
            for split in ('practice','held'):
                if split=='held':v['heads_before_held']=snapshot(c,arm);c.db.commit()
                for q in cohort()[split]:
                    x=episode(p,arm,q,split=='practice')
                    if split=='held':require(not x['updates'] and not x['native_text']['communication']['updates'],'frozen held')
                    if arm=='stratified':
                        reference=r['arms']['sgd'][split][len(v[split])]['receipt']
                        require(reference['contributions']==x['contributions'],'identical independently regenerated native proposals')
                    v[split].append(dict(receipt=x,readout=readout(q,x)));dump(output/'report.json',r)
            require(snapshot(c,arm)==v['heads_before_held'] and sum(x.calls for x in cs)==32,'exact frozen material and native work')
            v['replay']=audit(c.db,session(arm))
            require(v['replay']['final_heads']==v['heads_before_held'] and v['replay']['native_calls']==32,'exact chronological publication replay')
            v['totals']=totals(v['held']);dump(output/'report.json',r)
        finally:c.close()
    r.update(status='COMPLETED',native_calls=64,independently_regenerated_matched_proposals=True,
        native_core_training_steps=0,held_heads_frozen=True,automatic_selection=False,semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)
def cold(output):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact completed report')
    for arm in POLICIES:
        cs=peers(output,r);c=Cooperation(output/(arm+'.sqlite'));v=r['arms'][arm]
        try:
            p=population(c,cs);require(snapshot(c,arm)==v['heads_before_held'] and audit(c.db,session(arm))==v['replay'],'exact cold publication history')
            c.db.commit()
            for split in ('practice','held'):
                for q,x in zip(cohort()[split],v[split],strict=True):
                    y=episode(p,arm,q,split=='practice')
                    require(y=={**x['receipt'],'historical':True} and readout(q,y)==x['readout'],'exact original receipt')
            require(sum(x.calls for x in cs)==0 and totals(v['held'])==v['totals'],'cold historical no native regeneration')
        finally:c.close()
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
        native_outputs_regenerated=False,admission=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
