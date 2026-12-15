"""Native frozen Phi source accessibility, actual full generation and cold reproduction."""
import argparse,json
from pathlib import Path
from vibeweights.dialogue_learning import require,pin
from probe_actual_specialist_social_maturation import setup,sha,dump,PARENT,INSTRUCTION
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_scoped_causal_learning import generate
from cohort_observation_source_control import cohort,assess,totals,FORMATS,LIMIT
CONTRACT='dev607-native-observation-source-control-v1'
def evaluate(m,t,info):
    rows=[]
    for q in cohort():
        formats={}
        for f in FORMATS:
            a=generate(m,t,info,q['prompts'][f]+INSTRUCTION,limit=LIMIT)
            formats[f]=dict(answer=a,assessment=assess(q,a))
        rows.append(dict(id=q['id'],world=q['world'],arm=q['arm'],formats=formats))
    return rows
def run(output,cold=False):
    setup()
    old=json.loads((output/'report.json').read_text(encoding='utf-8')) if cold else None
    if cold:
        require(old['contract']==CONTRACT and old['status']=='COMPLETED' and old['cohort']==cohort()
            and old['cohort_sha256']==pin(cohort()),'exact prospective report')
    else:output.mkdir(parents=True,exist_ok=False)
    m,t,info=load_candidate('phi',offline=True,expected=old['source'] if cold else None)
    require(model_hash(m)==PARENT,'exact frozen native source')
    m.eval().requires_grad_(False)
    rows=evaluate(m,t,info)
    require(model_hash(m)==PARENT,'unchanged native source')
    values=[v['answer'] for x in rows for v in x['formats'].values()]
    require(len(values)==16 and sum(len(x['tokens']) for x in values)<=16*LIMIT,'exact bounded native cost')
    if cold:
        require(rows==old['rows'] and totals(rows)==old['totals'],'exact native cold reproduction')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
            native_generation_calls=16,training_steps=0,admission=False))
    else:
        dump(output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=cohort(),
            cohort_sha256=pin(cohort()),rows=rows,totals=totals(rows),native_generation_calls=16,
            actual_output_tokens=sum(len(x['tokens']) for x in values),actual_prefix_tokens=sum(x['prefix_tokens'] for x in values),
            training_steps=0,explicit_stipulated_information=True,receiver_learning=False,admission=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    else:run(a.output,cold=a.phase=='cold')
