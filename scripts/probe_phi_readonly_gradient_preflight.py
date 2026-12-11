"""dev387: actual frozen Phi read-only practice gradient preflight, not training."""
import argparse
import os
from pathlib import Path
import probe_phi_format_bound_semantic_baseline as task
import probe_phi_local_rule_acquisition as previous
import probe_phi_matched_contrastive_training as training
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args
import probe_theta_decoder_order_diagnostic as backend

CONTRACT='dev387-phi-readonly-practice-gradient-v1'
PINS={'report.json':'261caa642bd0dcb70a95ce7d9af4cbf92624b0eae53b07dd19d09964bd124f0c',
      'cold.json':'ab543eb4fc67e1747c1e4a9de83b944f080b5cdfd70192b048254823f147aeb5'}
# Fixed balanced practice identities; validation/held are never forwarded.
IDS=('practice-0-0','practice-0-1','practice-1-2','practice-1-3')

def selected():
    rows=task.preflight()['practice']
    result=[next(r for r in rows if r['id']==k) for k in IDS]
    require(len({r['noun'] for r in result})==4 and all(r['kind']=='rule' for r in result)
        and sum(r['labels']['a']=='red' for r in result)==2,'balanced practice only')
    return result

def dependency(folder,transport):
    require(set(p.name for p in folder.iterdir())==set(PINS)
        and all(sha_file(folder/k)==v for k,v in PINS.items()),'exact independently audited dev374 final')
    r=read(folder/'report.json');c=read(folder/'cold.json')
    require(r['contract']==task.CONTRACT and r['cohort']==task.COHORT and r['status']=='COMPLETED'
        and r['positive_control_gate'] and previous.baseline_gate(r['validation']['summary'])
        and previous.baseline_summary(r['validation']['rows'])==r['validation']['summary']
        and r['source_unchanged'] and not r['held_model_read'] and r['training_steps']==0
        and not r['admission'] and not r['dev372_gate_waiver']
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==PINS['report.json']
        and c['training_steps']==0 and r['source']==verify_transport(transport),'qualified baseline, not training permission')
    require(training.gate(read(training.MANIFEST)) is False,'explicit still-blocked training contract')
    return r

def execute(folder,transport,offline=False):
    import torch
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_bf16_native_transport import logit_dtype
    if offline:require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    b=dependency(folder,transport);torch.set_num_threads(2);torch.manual_seed(task.SEED)
    m,tok,info=load_candidate('phi',offline=offline,expected=b['source'])
    dtype=logit_dtype(m,tok);a=task.adapter(info['hidden_size'])
    init=model_hash(a)
    require(init==b['initial_adapter_sha256'],'exact initial adapter')
    targets=task.target_tokens(tok,info)
    require(targets==b['target_tokens'],'exact target ABI')
    boundary=NativeLocalTrainingBoundary(m,a,**model_args(m,info,dtype))
    rows=[]
    for row in selected():
        ids=tuple(encode(tok,row['prompt']))
        require(list(ids)==b['practice_tokens'][row['id']],'exact practice token binding')
        receipts={}
        for word in task.WORDS:
            result=boundary.inspect_gradient(ids,tuple(targets[word]))
            require(result['steps']==result['source_parameters_updated']==result['local_parameters_updated']==0
                and result['target_tokens']==len(targets[word]) and result['gradient_norm']>0
                and result['parameter_gradient_norms']['output.weight']>0
                and result['residual']==0 and model_hash(a)==init,'read-only nonzero local gradient from exact zero adapter')
            receipts[word]=result
        rows.append(dict(id=row['id'],input_tokens=list(ids),targets=targets,receipts=receipts))
        print(row['id'],flush=True)
    require(model_hash(m)==info['state_sha256'] and model_hash(a)==init
        and all(p.grad is None for p in (*m.parameters(),*a.parameters()))
        and all(not l._forward_hooks for l in m.model.layers),'immutable actual source/local state and no leaked hooks')
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=task.COHORT,
        baseline_pins=PINS,initial_adapter_sha256=init,rows=rows,gradient_calls=8,
        source_and_adapter_unchanged=True,training_steps=0,local_parameters_updated=0,
        source_parameters_updated=0,held_model_read=False,validation_model_read=False,
        historical_diagnostic_gate_waived=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('baseline','transport','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':print([r['id'] for r in selected()]);return
    require(all(v is not None for v in (a.baseline,a.transport,a.output)),'explicit dependencies')
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        r=execute(a.baseline,a.transport)
        dump(a.output/'report.json',r)
        dump(a.output/'backend.json',backend.cpu_receipt())
    else:
        r=execute(a.baseline,a.transport,offline=True)
        exact=r==read(a.output/'report.json')
        dump(a.output/'cold.json',dict(cold_exact=exact,actual=r,report_sha256=sha_file(a.output/'report.json'),
            backend=backend.cpu_receipt(),training_steps=0,admission=False))
        require(exact,'exact same-runner cold read-only gradient replay')
if __name__=='__main__':main()
