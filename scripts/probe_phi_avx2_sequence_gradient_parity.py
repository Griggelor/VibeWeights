"""dev388: prospective exact CPU profile parity for complete native readouts and gradients."""
import argparse
import gc
import os
from pathlib import Path
import probe_phi_rule_causal_diagnosis as diag
import recover_phi_rule_diagnostic_cold as recovery
import probe_phi_native_backend_diagnostic as previous
import probe_phi_readonly_gradient_preflight as gradient
from probe_native_bootstrap_comparison import read,dump,require,sha_file,tensor_hash

CONTRACT='dev388-phi-avx2-sequence-gradient-parity-v1'
PROFILE={'ATEN_CPU_CAPABILITY':'avx2','ONEDNN_MAX_CPU_ISA':'AVX2','DNNL_MAX_CPU_ISA':'AVX2','OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2'}
PRIOR='a1756096b2e6bffb1cb56fdf47b6bbf0eb4a18d35b874ff159329f9882282e82'
GRADIENT_PINS={'report.json':'0d4bf7875cc1141d41ac977ca100b8681457247324f808b1d393aa3e3ba205fe',
    'cold.json':'b9585b017b79e8ff33da99bc8d402aea64ce52c104c7f422595b2fc0bd32ea68'}

def dependencies(profile,grad):
    p=read(profile/'report.json')
    require(sha_file(profile/'report.json')==PRIOR and p['contract']==previous.CONTRACT
        and p['status']=='COMPLETED' and all(v['exact'] for v in p['pairs']['avx2-one__avx2-two'].values())
        and len(p['pairs']['avx2-one__avx2-two'])==12 and not p['old_gate_waived'] and not p['admission'],
        'exact independently audited dev386 first-logit profile evidence')
    require(all(sha_file(grad/k)==h for k,h in GRADIENT_PINS.items()),'exact audited dev387')
    g=read(grad/'report.json');c=read(grad/'cold.json')
    require(c['cold_exact'] and c['actual']==g and c['report_sha256']==GRADIENT_PINS['report.json']
        and g['contract']==gradient.CONTRACT and g['gradient_calls']==8 and g['source_and_adapter_unchanged']
        and g['training_steps']==g['local_parameters_updated']==g['source_parameters_updated']==0
        and not g['validation_model_read'] and not g['held_model_read'] and not g['admission'],
        'read-only gradient technical receipt')

def verify_profile():
    import torch
    require(all(os.environ.get(k)==v for k,v in PROFILE.items()) and
        torch.backends.cpu.get_cpu_capability()=='AVX2','explicit CPU dispatch profile')
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')

def execute(prior,transport,diagnostic,baseline,profile,grad,out,replica):
    import torch
    from safetensors.torch import save_file
    dependencies(profile,grad);verify_profile()
    torch.set_num_threads(2);torch.manual_seed(diag.original.SEED)
    saved=recovery.validate(diagnostic)
    # First row of each historical practice/held split, same as dev386. All six
    # native arms and complete original free and forced continuations, not a new held test.
    selection={s:[next(v for v in diag.cohort()[s] if v['id']==row['id'])]
        for s,row in previous.selected(saved)}
    captures=[];raw={}
    original_capture=diag.capture;original_cohort=diag.cohort
    def capture(g,ids,limit):
        vectors=[];first=[]
        def observe(scores):
            if not first:first.append(scores.detach().clone())
            vectors.append(tensor_hash(scores))
        tokens,count=g.generate(ids,limit,observe=observe)
        require(len(first)==1 and len(vectors)==len(tokens) and count==sum(len(ids)+j for j in range(len(tokens))),
            'exact full-prefix observed token accounting')
        # Store all first logits from every generation/forced continuation call,
        # and a hash of every observed step. No approximation or rank-only gate.
        key=f'call-{len(captures):03d}'
        raw[key]=first[0].detach().cpu().contiguous().clone()
        captures.append(dict(key=key,prefix=list(ids),limit=limit,tokens=list(tokens),processed_tokens=count,
            step_logits_sha256=vectors))
        return tokens,first[0],count
    try:
        diag.cohort=lambda:selection
        diag.capture=capture
        result=diag.execute(prior,transport,offline=True)
    finally:
        diag.capture=original_capture;diag.cohort=original_cohort
    require(result['source']==saved['source'] and result['source_and_material_unchanged']
        and result['training_steps']==0 and not result['admission'],'exact frozen diagnostic material')
    require(len(result['result'])==2 and all(len(v)==1 for v in result['result'].values()),'fixed sequence scope')
    gc.collect()
    g=gradient.execute(baseline,transport,offline=True)
    require(g['source']==result['source'] and g['gradient_calls']==8 and g['training_steps']==0
        and g['source_and_adapter_unchanged'] and not g['held_model_read'] and not g['validation_model_read'],
        'actual read-only practice gradients')
    out.mkdir(parents=True,exist_ok=False)
    f=out/'first-logits.safetensors';save_file(raw,str(f))
    payload=dict(contract=CONTRACT,status='COMPLETED',profile=PROFILE,source=result['source'],
        upstream_profile_sha256=PRIOR,upstream_gradient_pins=GRADIENT_PINS,
        diagnostic_report_sha256=recovery.PIN,sequence_result=result,captures=captures,
        first_logits_file_sha256=sha_file(f),gradient_result=g,
        historical_exact_rows=sum(row==saved['result'][split][0] for split,rows in result['result'].items() for row in rows),
        total_observed_steps=sum(len(x['step_logits_sha256']) for x in captures),
        training_steps=0,historical_gate_waived=False,admission=False)
    dump(out/'report.json',payload)
    dump(out/'backend.json',dict(replica=replica,**previous.backend.cpu_receipt()))

def aggregate(folder,out):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in folder.iterdir())=={'one','two'},'two independent runs')
    reports={};backends={};raw={}
    for name in ('one','two'):
        d=folder/name;r=read(d/'report.json');b=read(d/'backend.json')
        require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['profile']==PROFILE
            and r['upstream_profile_sha256']==PRIOR and r['upstream_gradient_pins']==GRADIENT_PINS
            and r['diagnostic_report_sha256']==recovery.PIN and not r['historical_gate_waived']
            and r['training_steps']==0 and not r['admission'] and b['replica']==name
            and b['capability']=='AVX2' and sha_file(d/'first-logits.safetensors')==r['first_logits_file_sha256'],
            'exact profile result binding')
        s=load_file(str(d/'first-logits.safetensors'))
        require(set(s)=={c['key'] for c in r['captures']} and all(
            tensor_hash(s[c['key']])==c['step_logits_sha256'][0] and int(s[c['key']].argmax())==c['tokens'][0]
            for c in r['captures']),'raw first logits and complete step hash receipts')
        reports[name]=r;backends[name]=b;raw[name]=s
    a,b=reports['one'],reports['two']
    vectors=set(raw['one'])==set(raw['two']) and all(torch.equal(t,raw['two'][k]) for k,t in raw['one'].items())
    sequence=a['sequence_result']==b['sequence_result'] and a['captures']==b['captures']
    gradients=a['gradient_result']==b['gradient_result']
    exact=a==b and vectors and sequence and gradients
    distinct=backends['one']['cpu'].get('model name')!=backends['two']['cpu'].get('model name')
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',profile=PROFILE,
        report_sha256={k:sha_file(folder/k/'report.json') for k in reports},backends=backends,
        sequence_exact=sequence,gradient_receipts_exact=gradients,first_vectors_exact=vectors,
        complete_exact=exact,distinct_cpu_models=distinct,cross_cpu_profile_pass=exact and distinct,
        calls=len(a['captures']),observed_steps=a['total_observed_steps'],gradient_calls=a['gradient_result']['gradient_calls'],
        historical_gate_waived=False,training_steps=0,admission=False))
    require(exact,'prospective exact profile mismatch')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('prior','transport','diagnostic','baseline','profile','gradient','material','output'):
        p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=('one','two'))
    a=p.parse_args()
    require(a.output is not None,'explicit output')
    if a.phase=='run':
        require(all(v is not None for v in (a.prior,a.transport,a.diagnostic,a.baseline,a.profile,a.gradient,a.replica)),'explicit dependencies')
        execute(a.prior,a.transport,a.diagnostic,a.baseline,a.profile,a.gradient,a.output,a.replica)
    else:
        require(a.material is not None,'material required');aggregate(a.material,a.output)
if __name__=='__main__':main()
