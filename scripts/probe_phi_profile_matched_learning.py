"""dev392: prospective explicit AVX2 matched native learning, fail closed."""
import argparse
import hashlib
import math
import os
import random
import re
from pathlib import Path
import probe_phi_format_bound_semantic_baseline as task
import probe_phi_local_rule_acquisition as previous
import probe_phi_rule_causal_diagnosis as diag
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args

import probe_phi_matched_contrastive_training as historical
import probe_phi_avx2_sequence_gradient_parity as profile
import probe_phi_avx2_cross_cpu_confirmation as confirm
import probe_phi_profile_semantic_baseline as profile_baseline

CONTRACT='dev392-phi-profile-matched-learning-v1'
ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'evidence/v08-dev392-profile-learning-prerequisites.json'
METHODS=historical.METHODS
ARMS=historical.ARMS
STEPS=historical.STEPS
CORE_BLOB='27d37452eec743ade6288d58b695b1a6fc852cc8'
BASELINE={'run':48782915201,'aggregate_artifact_id':16524765703,
          'aggregate_sha256':'890d3ba58066af394ca8ecbbd875c58012a0ef8731af95c676a5159e26964736',
          'one_artifact_id':16522982341,'two_artifact_id':16524920508,
          'report_sha256':'1a66b62d6a79c0891b8e22774bbb0e16b34d20beae9133c5e3da5078eec21dff'}
CONFIRM_RUN=48802329699
HISTORICAL_REPORT='cb61846a9881adfb63966a2556c640c499ea1dc41bfaa7e0e3c75900b1357183'

def gate(m):
    require(m['contract']=='dev392-profile-learning-prerequisites-v1'
        and type(m['qualified']) is bool and m['profile']==profile.PROFILE
        and m['baseline']==BASELINE and m['core_blob']==CORE_BLOB and m['boundary']==historical.BOUNDARY
        and m['historical']=={'dev376_activated':False,'dev371_cancelled':True,
            'dev384_exact_shards':0,'diagnostic_report_sha256':HISTORICAL_REPORT},
        'explicit separate prospective profile contract')
    require(historical.blob(ROOT/'scripts/probe_phi_matched_contrastive_training.py')==CORE_BLOB,
        'immutable historical core')
    require(historical.gate(read(historical.MANIFEST)) is False,'original dev376 must remain unqualified')
    c=m['confirmation'];require(c['run']==CONFIRM_RUN,'fixed prospective confirmation run')
    if m['qualified']:
        require(type(c['artifact_id']) is int and c['artifact_id']>0
            and type(c['report_sha256']) is str and re.fullmatch('[0-9a-f]{64}',c['report_sha256']) is not None,
            'independently audited final cross-CPU confirmation pin')
    else:
        require(c['artifact_id'] is None and c['report_sha256'] is None,'unqualified manifest fail closed')
    return m['qualified']

def dependencies(baseline,diagnostic,transport):
    profile.verify_profile()
    m=read(MANIFEST);require(gate(m),'BLOCKED: independent final dev391 cross-CPU audit required')
    d=diagnostic/'report.json'
    require(set(p.name for p in diagnostic.iterdir())=={'report.json'} and
        sha_file(d)==m['confirmation']['report_sha256'],'exact final confirmation artifact')
    c=read(d)
    require(c['contract']==confirm.CONTRACT and c['status']=='COMPLETED' and c['profile']==profile.PROFILE
        and c['reference_sha256']==confirm.REFERENCE and c['previous_sha256']==confirm.PREVIOUS
        and c['complete_exact'] and c['distinct_cpu_models'] and c['cross_cpu_profile_pass']
        and set(c['results'])==set(confirm.REPLICAS)
        and all(all(v[k] is True for k in ('report_exact','first_vectors_exact','sequence_exact','gradients_exact'))
            for v in c['results'].values())
        and len(set(c['cpu_models']))>=2 and c['calls']==60 and c['observed_steps']==168 and c['gradient_calls']==8
        and not c['historical_gate_waived'] and c['training_steps']==0 and not c['admission'],
        'full prospective profile qualification')
    require(set(p.name for p in baseline.iterdir())=={'one','two','aggregate','historical'},'exact baseline evidence set')
    a=baseline/'aggregate'/'report.json'
    require(sha_file(a)==BASELINE['aggregate_sha256'],'exact independently audited profile baseline aggregate')
    ar=read(a)
    require(ar['contract']==profile_baseline.CONTRACT and ar['status']=='COMPLETED' and ar['profile']==profile.PROFILE
        and ar['baseline_exact'] and ar['distinct_cpu_models'] and ar['positive_control_gate']
        and ar['bounded_profile_baseline_pass'] and not ar['historical_gate_waived']
        and not ar['historical_dev376_activated'] and not ar['held_model_read'] and ar['training_steps']==0
        and not ar['admission'],'new profile positive control')
    rr={}
    for name in ('one','two'):
        p=baseline/name/'report.json'
        require(sha_file(p)==BASELINE['report_sha256']==ar['reports'][name],'exact independent baseline report')
        rr[name]=read(p)
        require(read(baseline/name/'backend.json')==ar['backends'][name],'exact backend receipt')
    require(rr['one']==rr['two'],'exact cross-CPU full baseline')
    v=rr['one'];b=v['baseline']
    old=profile_baseline.prior.dependency(baseline/'historical',transport)
    require(v['contract']==profile_baseline.CONTRACT and v['status']=='COMPLETED' and v['profile']==profile.PROFILE
        and v['historical_report_exact'] and b==old and v['positive_control_gate']
        and b['cohort']==task.COHORT and b['positive_control_gate'] is True
        and previous.baseline_summary(b['validation']['rows'])==b['validation']['summary']
        and previous.baseline_gate(b['validation']['summary']) and not b['held_model_read']
        and b['source']==verify_transport(transport),'unchanged qualified task ABI and scientific thresholds')
    return b,sha_file(MANIFEST)

def prepare(baseline,transport):
    # Explicit snapshot preparation, before offline execution. No inference or learning.
    profile_baseline.prepare(baseline/'historical',transport)

def schedule(rows):
    require(len(rows)==16 and len({r['id'] for r in rows})==16,'fixed practice rows only')
    rng=random.Random(task.SEED)
    result=[]
    for epoch in range(task.EPOCHS):
        order=list(range(len(rows)));rng.shuffle(order)
        result.extend((epoch,rows[i]) for i in order)
    require(len(result)==STEPS,'matched update counts')
    return result

def targets(row,arm):
    require(arm in ARMS and row['kind']=='rule','explicit training arm')
    pos=row['controls' if arm.endswith('-control') else 'labels'][arm[0]]
    require(pos in task.WORDS,'positive target')
    return pos,next(w for w in task.WORDS if w!=pos)

def train(baseline,diagnostic,transport,method,arm,out):
    import torch
    from safetensors.torch import save_file
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from probe_phi_bf16_native_transport import logit_dtype
    b,pin=dependencies(baseline,diagnostic,transport)
    parts=task.preflight()
    out.mkdir(parents=True,exist_ok=False)
    r=dict(contract=CONTRACT,status='FAILED',cohort=task.COHORT,method=method,arm=arm,
        prerequisites_sha256=pin,source=b['source'],steps=[],training_steps=0,held_model_read=False,admission=False)
    try:
        torch.set_num_threads(2);torch.manual_seed(task.SEED)
        model,tok,info=load_candidate('phi',offline=True,expected=b['source']);dtype=logit_dtype(model,tok)
        a=task.adapter(info['hidden_size'])
        init=model_hash(a)
        require(init==b['initial_adapter_sha256'],'same qualified initial adapter')
        tokens=task.target_tokens(tok,info)
        require(tokens==b['target_tokens'],'exact target ABI')
        practice={row['id']:list(encode(tok,row['prompt'])) for row in parts['practice']}
        require(practice==b['practice_tokens'],'exact practice token binding')
        boundary=NativeLocalTrainingBoundary(model,a,**model_args(model,info,dtype))
        r['initial_adapter_sha256']=init
        for epoch,row in schedule(parts['practice']):
            pos,neg=targets(row,arm)
            p=tuple(practice[row['id']]);positive=tuple(tokens[pos]);negative=tuple(tokens[neg])
            before=model_hash(a)
            if method=='ce':
                rec=boundary.step(p,positive,learning_rate=task.LR,max_grad_norm=task.CLIP)
            else:
                rec=boundary.contrastive_step(p,positive,negative,learning_rate=task.LR,
                    max_grad_norm=task.CLIP,contrast_weight=task.CONTRAST_WEIGHT,margin=task.MARGIN)
            after=model_hash(a)
            require(rec['steps']==1 and rec['source_parameters_updated']==0 and before!=after,'actual local-only update')
            r['steps'].append(dict(row=row['id'],epoch=epoch,positive=pos,negative=neg,
                target_tokens=list(positive),wrong_tokens=list(negative),before=before,after=after,receipt=rec))
            r['training_steps']=len(r['steps'])
            dump(out/'progress.json',r)
            print(method,arm,r['training_steps'],flush=True)
        require(r['training_steps']==STEPS and model_hash(model)==info['state_sha256'],'frozen source and matched steps')
        a.eval().requires_grad_(False)
        save_file(a.state_dict(),str(out/'adapter.safetensors'))
        r.update(status='COMPLETED',source_unchanged=True,source=b['source'],
            file_sha256=sha_file(out/'adapter.safetensors'),state_sha256=model_hash(a))
    except BaseException as e:
        r.update(error=type(e).__name__+': '+str(e))
        raise
    finally:
        dump(out/'preheld.json',r)

def checked_receipt(folder,b,pin,method,arm):
    r=read(folder/'preheld.json')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED'
        and r['method']==method and r['arm']==arm and r['cohort']==task.COHORT
        and r['prerequisites_sha256']==pin and r['source']==b['source']
        and r['initial_adapter_sha256']==b['initial_adapter_sha256'] and r['source_unchanged']
        and not r['held_model_read'] and not r['admission'] and r['training_steps']==STEPS
        and sha_file(folder/'adapter.safetensors')==r['file_sha256'],'exact frozen preheld material')
    wanted=schedule(task.cohort('practice'))
    require(len(r['steps'])==len(wanted),'complete update chain')
    last=r['initial_adapter_sha256']
    for step,(epoch,row) in zip(r['steps'],wanted):
        pos,neg=targets(row,arm);rec=step['receipt']
        require(step['row']==row['id'] and step['epoch']==epoch and step['positive']==pos and step['negative']==neg
            and step['target_tokens']==b['target_tokens'][pos] and step['wrong_tokens']==b['target_tokens'][neg]
            and step['before']==last and step['after']!=last and rec['steps']==1 and rec['source_parameters_updated']==0,
            'exact matched update chain')
        if method=='contrastive':
            require(rec['serial_gradient_passes']==2 and rec['native_forward_passes']==5
                and rec['contrast_weight']==task.CONTRAST_WEIGHT and rec['margin']==task.MARGIN,
                'corrected contrastive boundary receipt')
        last=step['after']
    require(last==r['state_sha256'],'final local state chain')
    return r

def read_materials(folder,b,pin,method):
    from safetensors.torch import load_file
    require(set(p.name for p in folder.iterdir())=={f'trained-{method}-{arm}' for arm in ARMS},'all four frozen arms required')
    mat={};receipts={}
    for arm in ARMS:
        p=folder/f'trained-{method}-{arm}'
        r=checked_receipt(p,b,pin,method,arm)
        a=task.adapter(b['source']['hidden_size'])
        a.load_state_dict(load_file(str(p/'adapter.safetensors')),strict=True)
        require(model_hash(a)==r['state_sha256'],'exact loaded preheld state')
        mat[arm]=a.eval().requires_grad_(False)
        receipts[arm]=dict(preheld_sha256=sha_file(p/'preheld.json'),file_sha256=r['file_sha256'],state_sha256=r['state_sha256'])
    require(len({v['state_sha256'] for v in receipts.values()})==4,'distinct frozen arms')
    return mat,receipts

def score(g,tok,info,row,targets):
    ids=tuple(encode(tok,row['prompt']))
    tokens,first,count=diag.capture(g,ids,previous.BUDGET)
    out=dict(input_tokens=list(ids),tokens=list(tokens),text=tok.decode(tokens,skip_special_tokens=True),
        terminated=tokens[-1] in info['eos'],processed_tokens=count)
    forced=None
    if row['kind']=='rule':
        def next_score(prefix):return diag.capture(g,prefix,1)[1]
        forced={w:diag.forced_target(ids,tuple(v),first,next_score,diag.measure) for w,v in targets.items()}
    return out,forced

def likelihood_summary(rows):
    rule=[r for r in rows if r['kind']=='rule']
    def pair(r,suffix):
        return all(r['forced'][w+suffix][r['labels'][w]]['logp']>
            r['forced'][w+suffix][r['labels']['b' if w=='a' else 'a']]['logp'] for w in ('a','b'))
    return dict(rule=len(rule),true_paired=sum(pair(r,'') for r in rule),
        corrupt_paired=sum(pair(r,'-control') for r in rule))

def evaluate(baseline,diagnostic,transport,method,split,materials,out,cold):
    import torch
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    if cold:require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline cold')
    b,pin=dependencies(baseline,diagnostic,transport)
    torch.set_num_threads(2);torch.manual_seed(task.SEED)
    mat,receipts=read_materials(materials,b,pin,method)
    model,tok,info=load_candidate('phi',offline=True,expected=b['source'])
    dtype=logit_dtype(model,tok);args=model_args(model,info,dtype)
    zero=task.adapter(info['hidden_size']).eval().requires_grad_(False)
    require(model_hash(zero)==b['initial_adapter_sha256'],'exact initial zero arm')
    gs={k:CachedNativeGenerator(model,adapter=a,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,a in {'base':None,'zero':zero,**mat}.items()}
    targets_=task.target_tokens(tok,info);require(targets_==b['target_tokens'],'exact target ABI')
    rows=[];explicit_rows=[]
    for row in task.cohort(split):
        free={};forced={}
        for name,g in gs.items():
            free[name],forced[name]=score(g,tok,info,row,targets_)
        require(free['base']==free['zero'] and forced['base']==forced['zero'],'exact zero parity')
        a={'base':free['base'],'zero':free['zero']}
        if row['kind']=='rule':
            a.update({'explicit-'+w:previous.generate(gs['base'],tok,info,task.explicit(row,w)) for w in ('a','b')})
        explicit_rows.append(dict(**row,arms=a))
        rows.append(dict(**row,arms=free,forced=forced))
        print(method,split,row['id'],flush=True)
    bs=previous.baseline_summary(explicit_rows)
    if split=='validation':
        require(bs==b['validation']['summary'],'qualified validation baseline summary unchanged')
        for actual,prior in zip(explicit_rows,b['validation']['rows']):
            require(actual['id']==prior['id'] and all(prior['arms'][k]==v for k,v in actual['arms'].items()),
                'exact qualified validation baseline rows')
    s=previous.summary(rows);ls=likelihood_summary(rows)
    require(model_hash(model)==info['state_sha256'] and model_hash(zero)==b['initial_adapter_sha256']
        and all(model_hash(a)==receipts[k]['state_sha256'] for k,a in mat.items()),'frozen source and preheld material')
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=task.COHORT,method=method,split=split,
        prerequisites_sha256=pin,preheld=receipts,baseline=dict(rows=explicit_rows,summary=bs),
        rows=rows,summary=s,likelihood_summary=ls,bounded_split_free_gate=previous.baseline_gate(bs) and previous.learned_gate(s),
        source_and_material_unchanged=True,training_steps=0,semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','prepare','train','evaluate','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--method',choices=METHODS);p.add_argument('--arm',choices=ARMS)
    p.add_argument('--split',choices=('validation','held'))
    a=p.parse_args()
    if a.phase=='check':
        task.preflight();print('qualified='+str(gate(read(MANIFEST))).lower());return
    if a.phase=='prepare':
        require(gate(read(MANIFEST)),'BLOCKED: final confirmation not pinned')
        prepare(a.baseline,a.transport);return
    require(all(getattr(a,k) is not None for k in ('baseline','diagnostic','transport','output','method')),'explicit arguments')
    if a.phase=='train':
        require(a.arm in ARMS,'training arm');train(a.baseline,a.diagnostic,a.transport,a.method,a.arm,a.output);return
    require(a.split in ('validation','held') and a.materials is not None,'explicit frozen evaluation')
    if a.phase=='evaluate':a.output.mkdir(parents=True,exist_ok=False)
    r=evaluate(a.baseline,a.diagnostic,a.transport,a.method,a.split,a.materials,a.output,a.phase=='cold')
    if a.phase=='evaluate':dump(a.output/'report.json',r)
    else:
        exact=r==read(a.output/'report.json')
        dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=sha_file(a.output/'report.json'),training_steps=0,actual=r))
        require(exact,'exact frozen evaluation cold')

if __name__=='__main__':main()
