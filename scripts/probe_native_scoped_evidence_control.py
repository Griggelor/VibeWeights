"""Actual frozen Phi positive control: explicit scoped evidence, not expert-output synthesis."""
import argparse,json
from pathlib import Path
from vibeweights.dialogue_learning import require,pin
from probe_actual_local_reception import peers
from probe_actual_specialist_social_maturation import prepare as prepare_original,setup,sha,dump
from probe_native_bootstrap_comparison import load_candidate
from cohort_scoped_evidence_control import cohort,assess,totals,OWNERS,LIMIT,CALLS

CONTRACT='dev582-native-scoped-evidence-control-v1'

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False);prepare_original(archive,output/'material')
    rows=cohort()
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=rows,cohort_sha256=pin(rows),
        material_report_sha256=sha(output/'material'/'report.json'),max_native_calls=CALLS,max_output_tokens=LIMIT,
        max_total_output_tokens=CALLS*LIMIT,rows=[],admission=False))

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact prospective positive control')
    cs={p.id:p for p in peers(output,r)};require(set(cs)==set(OWNERS),'exact frozen native owners')
    for row in cohort():
        # Explicit stipulated observation is the experimental intervention.
        # No expected-answer object, verifier or previous arm output supplied.
        answers={k:cs[k].propose_text(row['prompt'],LIMIT) for k in OWNERS}
        r['rows'].append(dict(id=row['id'],world=row['world'],arm=row['arm'],answers=answers,
            raw_sha256=pin(answers),assessments={k:assess(row,v) for k,v in answers.items()}))
        dump(output/'report.json',r)
    outputs=[v for x in r['rows'] for v in x['answers'].values()]
    require(len(outputs)==sum(p.calls for p in cs.values())==CALLS and sum(len(v['tokens']) for v in outputs)<=r['max_total_output_tokens'],'exact native cost')
    for p in cs.values():p.assert_live()
    r.update(status='COMPLETED',totals=totals(r['rows']),actual_native_calls=CALLS,
        actual_output_tokens=sum(len(v['tokens']) for v in outputs),actual_prefix_tokens=sum(v['prefix_tokens'] for v in outputs),
        native_cores_unchanged=True,training_steps=0,explicit_observation_in_prompt=True,
        reception_learning=False,semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact completed report')
    cs=peers(output,r)
    for p in cs:p.assert_live()
    for q,x in zip(cohort(),r['rows'],strict=True):
        require((q['id'],q['arm'],q['world'])==(x['id'],x['arm'],x['world']) and pin(x['answers'])==x['raw_sha256']
            and {k:assess(q,v) for k,v in x['answers'].items()}==x['assessments'],'exact historical assessment')
    require(totals(r['rows'])==r['totals'] and sum(len(x['answers']) for x in r['rows'])==r['actual_native_calls']==CALLS
        and sum(p.calls for p in cs)==0,'exact historical readback')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
        native_outputs_regenerated=False,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
