"""Actual frozen Phi receiver framing comparison; no new policy or learning."""
import argparse,json,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from probe_actual_local_reception import (peers,assess,cohort as prior548)
from probe_actual_specialist_social_maturation import (prepare as prepare_original,
    cohort as prior545,setup,sha,dump)
from probe_native_bootstrap_comparison import load_candidate
from cohort_reception_reflection import (cohort,critical_prompt,compare,totals,MODES,OWNERS,LIMIT,CALLS_PER_CASE)

CONTRACT='dev577-native-reception-reflection-v1'

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    rows=cohort()
    with zipfile.ZipFile(archive) as z:old=json.loads(z.read('report.json'))
    previous={q['question'] for q in old['cohort']}
    previous|={q['question'] for v in prior545().values() for q in v}
    previous|={q['question'] for v in prior548().values() for q in v}
    require(len({q['question'] for q in rows})==len(rows) and not previous&{q['question'] for q in rows},'fresh prospective questions')
    prepare_original(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=rows,cohort_sha256=pin(rows),
        material_report_sha256=sha(output/'material'/'report.json'),budget=dict(max_cases=4,
        calls_per_case=CALLS_PER_CASE,max_native_calls=40,max_output_tokens=LIMIT,max_total_output_tokens=40*LIMIT),
        rows=[],admission=False))

def episode(cores,row):
    initial={k:cores[k].propose_text(row['question'],LIMIT) for k in OWNERS}
    def data(v):return (v['text'],v['terminated'])
    variants={}
    # Actual generations for both framings and both receiver conditions.
    # No verifier, expected answer, task kind or other arm output in prompt.
    for mode in MODES:
        variants[mode]={}
        for owner in OWNERS:
            core=cores[owner];other=next(k for k in OWNERS if k!=owner);own=data(initial[owner])
            pair={}
            for arm,ps in [('without',()),('with',(data(initial[other]),))]:
                core.assert_live()
                result=core.refine_text(row['question'],own,ps,LIMIT) if mode=='original' else core.propose_text(critical_prompt(row['question'],own,ps),LIMIT)
                core.assert_live();pair[arm]=result
            variants[mode][owner]=pair
    calls=len(initial)+sum(len(q) for v in variants.values() for q in v.values())
    require(calls==CALLS_PER_CASE,'complete actual matched native calls')
    return dict(id=row['id'],initial=initial,variants=variants,core_calls=calls,
        raw_sha256=pin([initial,variants]),assessment=compare(row,initial,variants,assess),
        all_generations_before_assessment=True)

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort())
        and len(cohort())*CALLS_PER_CASE==r['budget']['max_native_calls']==40,'exact prospective budget')
    cores={p.id:p for p in peers(output,r)}
    for row in cohort():
        r['rows'].append(episode(cores,row));dump(output/'report.json',r)
    calls=sum(x['core_calls'] for x in r['rows'])
    outputs=[v for x in r['rows'] for v in [*x['initial'].values(),*(q for m in x['variants'].values() for a in m.values() for q in a.values())]]
    count=sum(len(v['tokens']) for v in outputs)
    require(calls==sum(p.calls for p in cores.values())==40 and count<=r['budget']['max_total_output_tokens'],'exact native cost')
    for p in cores.values():p.assert_live()
    r.update(status='COMPLETED',totals=totals(r['rows']),actual_native_calls=calls,actual_output_tokens=count,
        actual_prefix_tokens=sum(v['prefix_tokens'] for v in outputs),native_cores_unchanged=True,
        native_core_training_steps=0,reception_head_updates=0,all_arms_actual=True,
        group_credit_contract_changed=False,semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    # Independent process validates archived raw outputs and material pins;
    # explicitly does not regenerate the forty expensive native outputs.
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact completed report')
    cs=peers(output,r)
    for p in cs:p.assert_live()
    for task,row in zip(cohort(),r['rows'],strict=True):
        require(task['id']==row['id'] and row['raw_sha256']==pin([row['initial'],row['variants']])
            and compare(task,row['initial'],row['variants'],assess)==row['assessment'],'exact original archived assessment')
    require(totals(r['rows'])==r['totals'] and sum(x['core_calls'] for x in r['rows'])==r['actual_native_calls']==40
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
