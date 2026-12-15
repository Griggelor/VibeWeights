"""Frozen native Granite FP32 and Phi BF16, full greedy outputs under explicit rules."""
import argparse,gc,json
from pathlib import Path
import torch
from vibeweights.dialogue_learning import require,pin
from probe_native_latent_depth import SOURCE,sha,load_source,load_source_offline,model_hash as granite_hash,dump
from probe_native_bootstrap_comparison import load_candidate,model_hash as phi_hash
from probe_scoped_causal_learning import generate
from cohort_core_format_control import cohort,assess,summarize,MODELS,FORMATS,LIMIT

CONTRACT='dev587-native-core-format-control-v1'
PHI='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(587)

def state_hash(key,m):
    require(key in MODELS,'known exact native hash ABI')
    return (phi_hash if key=='phi' else granite_hash)(m)

def model(key,offline,expected=None):
    if key=='phi':
        m,t,info=load_candidate('phi',offline=offline,expected=expected)
        require(state_hash(key,m)==PHI,'exact frozen Phi source')
    else:
        m,t,p=(load_source_offline if offline else load_source)()
        require(state_hash(key,m)==SOURCE,'exact frozen Granite source')
        ends=m.generation_config.eos_token_id;ends=[ends] if type(ends) is int else list(ends or [])
        pad=m.generation_config.pad_token_id
        if pad is None:pad=t.pad_token_id
        if pad is None:pad=ends[0]
        require(bool(ends) and all(type(e) is int for e in ends) and type(pad) is int,'native generation ABI')
        info=dict(state_sha256=SOURCE,revision=p.name,dtype=str(next(m.parameters()).dtype),eos=ends,pad=pad)
        require(expected is None or expected==info,'exact frozen Granite identity')
    return m,t,info

def evaluate(m,t,info):
    rows=[]
    for q in cohort():
        formats={}
        for f in FORMATS:
            a=generate(m,t,info,q['prompts'][f],limit=LIMIT)
            formats[f]=dict(answer=a,assessment=assess(q,f,a))
        rows.append(dict(id=q['id'],pair=q['pair'],formats=formats))
    return rows

def run(output):
    setup();output.mkdir(parents=True,exist_ok=False)
    tasks=cohort();r=dict(contract=CONTRACT,status='IN_PROGRESS',cohort=tasks,cohort_sha256=pin(tasks),models={},admission=False)
    for k in MODELS:
        m,t,info=model(k,True);rows=evaluate(m,t,info)
        require(state_hash(k,m)==info['state_sha256'],'unchanged frozen native source')
        r['models'][k]=dict(source=info,rows=rows,totals=summarize(rows),native_generation_calls=len(rows)*len(FORMATS),
            actual_output_tokens=sum(len(v['answer']['tokens']) for x in rows for v in x['formats'].values()))
        dump(output/'report.json',r);del m,t;gc.collect()
    r.update(status='COMPLETED',native_generation_calls=sum(v['native_generation_calls'] for v in r['models'].values()),
        native_training_steps=0,explicit_rule_in_prompt=True,matched_model_capacity=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact cohort')
    for k in MODELS:
        old=r['models'][k];m,t,info=model(k,True,expected=old['source'])
        rows=evaluate(m,t,info);require(rows==old['rows'] and summarize(rows)==old['totals'] and state_hash(k,m)==info['state_sha256'],'exact native cold output')
        del m,t;gc.collect()
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        training_steps=0,native_generation_calls=64,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':
        setup()
        for k in MODELS:
            m,t,_=model(k,False);del m,t;gc.collect()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
