"""Original rejected Phi mutation amplitude vs contextual responsiveness.
No fit, selection or new learned core. Actual independent full model loads.
"""
import argparse,gc,json,zipfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.dialogue_learning import require,pin
from vibeweights.native_semantic_offspring import frob
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection,state_parts
from audit_actual_update_geometry import inspect,PINS,PARENT,sha
from probe_native_amplitude_repair import scaled
from probe_scoped_causal_learning import generate
from probe_conversational_fact_offspring import dump
from cohort_context_amplitude import cohort,assess,totals,SCALES,LIMIT

CONTRACT='dev590-context-responsive-amplitude-v1'
def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(590)
def stage(archive,output):
    setup();output.mkdir(parents=True,exist_ok=False)
    weights,relative,source=inspect(archive,'a')
    with zipfile.ZipFile(archive) as z:old=json.loads(z.read('report.json'))
    original=weights['a-aligned']
    m,t,info=load_candidate('phi',offline=True,expected=source)
    name,module=projection(m);parent=module.weight.detach().clone();before=state_parts(m)
    require(model_hash(m)==PARENT and name==old['construction']['aligned']['projection']
        and tensor_hash(original)==old['construction']['aligned']['weight_tensor_sha256'],'exact original mutation and parent')
    r=dict(contract=CONTRACT,status='FROZEN',source=info,original_archive_sha256=PINS['a'][0],
        original_report_sha256=PINS['a'][1],projection=name,cohort=cohort(),cohort_sha256=pin(cohort()),
        candidates={},arms={},training_steps=0,admission=False)
    for arm,a in SCALES.items():
        w=scaled(parent,original,a);rel=frob(w.float()-parent.float())/frob(parent)
        rec=dict(scale=a,relative_change=rel,tensor_sha256=tensor_hash(w))
        try:
            with torch.no_grad():module.weight.copy_(w)
            rec['state_sha256']=model_hash(m);after=state_parts(m)
            require(set(before)==set(after) and [k for k in before if before[k]!=after[k]]==([] if a==0. else [name]),'only intended native tensor differs')
            if a==1.:require(rec['state_sha256']==old['construction']['aligned']['state_sha256'],'exact original child')
            if a:
                f=output/(arm+'.safetensors');save_file({'weight':w.contiguous()},str(f));rec['file_sha256']=sha(f)
        finally:
            with torch.no_grad():module.weight.copy_(parent)
        require(model_hash(m)==PARENT,'restored disposable ancestor')
        r['candidates'][arm]=rec
    require(len({x['state_sha256'] for x in r['candidates'].values()})==4,'distinct frozen material')
    require([x['relative_change'] for x in r['candidates'].values()]==sorted(x['relative_change'] for x in r['candidates'].values()),'ordered rounded amplitudes')
    dump(output/'report.json',r)
def evaluate(output,r,arm):
    m,t,info=load_candidate('phi',offline=True,expected=r['source'])
    require(model_hash(m)==PARENT,'exact independently loaded parent')
    c=r['candidates'][arm];name,module=projection(m)
    require(c['scale']==SCALES[arm] and name==r['projection'],'fixed candidate binding')
    if arm!='parent':
        f=output/(arm+'.safetensors');require(sha(f)==c['file_sha256'],'exact candidate bytes')
        w=load_file(str(f));require(set(w)=={'weight'} and w['weight'].dtype==module.weight.dtype and w['weight'].shape==module.weight.shape
            and tensor_hash(w['weight'])==c['tensor_sha256'],'exact native rounded tensor')
        with torch.no_grad():module.weight.copy_(w['weight'])
    require(model_hash(m)==c['state_sha256'],'exact complete candidate')
    rows=[]
    for q in cohort():
        a=generate(m,t,info,q['prompt'],limit=LIMIT)
        rows.append(dict(id=q['id'],answer=a,assessment=assess(q,a)))
    require(model_hash(m)==c['state_sha256'],'unchanged candidate')
    del m,t;gc.collect()
    return dict(rows=rows,totals=totals(rows),state_sha256=c['state_sha256'])
def run(output,cold=False):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort())
        and r['status']==('COMPLETED' if cold else 'FROZEN'),'exact prospective amplitude experiment')
    arms={}
    for arm in SCALES:
        arms[arm]=evaluate(output,r,arm)
        if not cold:r['arms'][arm]=arms[arm];dump(output/'report.json',r)
    require(all([x['answer']['prefix_sha256'] for x in v['rows']]==[x['answer']['prefix_sha256'] for x in arms['parent']['rows']] for v in arms.values()),'matched actual prompt prefixes')
    if cold:
        require(arms==r['arms'],'exact cold native responses')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),native_generation_calls=32,admission=False))
    else:
        r.update(status='COMPLETED',native_generation_calls=32,all_candidates_frozen_before_held=True,
            automatic_selection=False,native_core_training_steps=0,admission=False)
        dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','stage','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='stage':stage(a.archive,a.output)
    else:run(a.output,cold=a.phase=='cold')
