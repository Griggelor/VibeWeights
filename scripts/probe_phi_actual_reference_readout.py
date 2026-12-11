"""dev406: corrected bridge qualified reference arithmetic to actual native Phi hidden states."""
import argparse,math,os
from pathlib import Path
import probe_theta_cross_vendor_readout as cross
import probe_theta_fixed_order_readout as fixed
import probe_phi_avx2_sequence_gradient_parity as profile
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read,tensor_hash
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args
old=fixed.old
CONTRACT='dev406-phi-actual-reference-readout-v1'
CROSS='36c1faad79fa1bf40b3fc859c44e732261a9ef1856fde054fa0a235d847a8873'
CROSS_CORE='aa588bfcaf1d959a63bc4c695289fa8b51d7259f'
PROMPTS=('Give the first month of the year.','What is the opposite of shallow?','Name a common kitchen utensil.','Complete the sequence: 5, 10, 15,')
ARMS=('base','zero','native','reference')
REPLICAS=('one','two')
FIELDS=('source','target','native_delta','reference_delta')
def check_reference(folder):
    cross.core()
    require(old.blob(Path(cross.__file__))==CROSS_CORE,'exact audited cross-vendor source')
    p=folder/'report.json';require(sha_file(p)==CROSS,'exact audited dev404 aggregate')
    q=read(p)
    require(q['contract']==cross.CONTRACT and q['status']=='COMPLETED'
        and q['cross_vendor_profile_pass'] and q['all_stages_exact']
        and {'amd','intel'}<=set(q['vendors']) and q['state_sha256']==old.STATE
        and not q['historical_gate_waived'] and not q['admission'],'bounded synthetic reference prerequisite')
def error(a,b):
    import torch
    d=(a.double()-b.double());n=float(a.double().norm())
    require(bool(torch.isfinite(d).all()),'finite residual difference')
    return dict(relative_l2=float(d.norm())/n if n else None,max_abs=float(d.abs().max()),exact=torch.equal(a,b))
def reference_hook(adapter,args,native,records):
    import torch
    require(len(args)==2 and len(records)==0,'exact single adapter call')
    source,target=args
    reference=fixed.reference(adapter,source,target)['delta']
    require(reference.shape==native.shape and reference.dtype==native.dtype,'exact reference ABI')
    m=error(native,reference)
    require((m['relative_l2'] is not None and m['relative_l2']<=fixed.LIMIT) or m['exact'],'bounded actual hidden-state readout fidelity')
    records.append(dict(source=source.detach().clone(),target=target.detach().clone(),
        native_delta=native.detach().clone(),reference_delta=reference.detach().clone()))
    return reference
def bind_actual_calls(native,reference):
    import torch
    require(len(native)==len(reference)==1 and len(native[0])==3,'both actual adapter calls')
    p=reference[0]
    require(set(p)==set(FIELDS),'exact reference record fields')
    require(all(torch.equal(v,p[k]) for v,k in zip(native[0],('source','target','native_delta'))),
        'same actual source and native readout in both arms')
    return p

def prepare(transport):
    from huggingface_hub import snapshot_download
    s=verify_transport(transport)
    folder=Path(snapshot_download(repo_id=s['repo'],revision=s['revision'],allow_patterns=list(s['files'])))
    require(folder.name==s['revision'] and all(sha_file(folder/n)==h for n,h in s['files'].items()),'exact pinned snapshot')
def execute(transport,weights,qualified,replica,out):
    import torch,importlib.util
    from safetensors.torch import load_file,save_file
    import vibeweights.causal_instruction as core
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    from probe_phi_rule_causal_diagnosis import capture
    check_reference(qualified);profile.verify_profile()
    require(torch.__version__=='2.10.0+cpu' and old.blob(Path(core.__file__))==old.CORE
        and importlib.util.find_spec('theta') is None,'explicit native Phi profile, no Theta or production change')
    torch.set_num_threads(2);torch.manual_seed(405)
    f=weights/'restored.safetensors'
    require(sha_file(weights/'report.json')==old.PINS['one'] and sha_file(f)==old.FILE,'exact dev400 restored weights')
    state=load_file(str(f));require(old.state_hash(state)==old.STATE,'exact restored tensor state')
    source=verify_transport(transport)
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    require(info['hidden_size']==3072 and model_hash(model)==info['state_sha256'],'exact native source')
    dtype=logit_dtype(model,tok)
    a=core.CausalInstructionAdapter(3072,width=64,max_fraction=.125).eval().requires_grad_(False)
    a.load_state_dict(state,strict=True)
    z=core.CausalInstructionAdapter(3072,width=64,max_fraction=.125).eval().requires_grad_(False)
    require(not bool(z.output.weight.any()),'true zero adapter')
    pins={'adapter':old.state_hash(a.state_dict()),'zero':old.state_hash(z.state_dict())}
    opts=dict(execution='full-prefix',mode='midpoint',eos_ids=tuple(info['eos']),**model_args(model,info,dtype))
    gs={k:CachedNativeGenerator(model,adapter=v,**opts) for k,v in [('base',None),('zero',z),('native',a),('reference',a)]}
    rows=[];raw={}
    with torch.inference_mode():
        for i,prompt in enumerate(PROMPTS):
            ids=tuple(encode(tok,prompt));require(1<=len(ids)<=64,'bounded novel diagnostic prompt')
            arms={};logits={};native=[];reference=[]
            def native_hook(_m,args,output):
                require(len(native)==0 and len(args)==2,'single native readout')
                native.append((args[0].detach().clone(),args[1].detach().clone(),output.detach().clone()))
            for k,g in gs.items():
                h=None
                if k=='native':h=a.register_forward_hook(native_hook)
                if k=='reference':h=a.register_forward_hook(lambda m,x,y:reference_hook(m,x,y,reference))
                try:tokens,scores,count=capture(g,ids,1)
                finally:
                    if h is not None:h.remove()
                require(len(tokens)==1 and count==len(ids) and bool(torch.isfinite(scores).all()),'actual native first-logit binding')
                logits[k]=scores.detach().clone()
                raw[f'{i}.logits.{k}']=logits[k].cpu().contiguous().clone()
                arms[k]=dict(token=tokens[0],processed=count,sha256=old.vector(logits[k]))
            require(torch.equal(logits['base'],logits['zero']) and arms['base']==arms['zero'],'exact zero baseline')
            p=bind_actual_calls(native,reference)
            for k,v in p.items():raw[f'{i}.{k}']=v.cpu().contiguous().clone()
            rows.append(dict(id=i,prompt=prompt,input_tokens=list(ids),arms=arms,
                hashes={k:old.vector(v) for k,v in p.items()},readout_error=error(p['native_delta'],p['reference_delta']),
                full_logit_error=error(logits['native'],logits['reference']),
                effect_error=error(logits['native'].double()-logits['base'].double(),logits['reference'].double()-logits['base'].double())))
            print(replica,i,flush=True)
    require(model_hash(model)==info['state_sha256'] and pins=={'adapter':old.state_hash(a.state_dict()),'zero':old.state_hash(z.state_dict())},'frozen actual source and adapters')
    cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    out.mkdir(parents=True,exist_ok=False);file=out/'raw.safetensors';save_file(raw,str(file))
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',replica=replica,cpu_model=cpu,source=info,profile=profile.PROFILE,
        reference_sha256=CROSS,restored_state_sha256=old.STATE,raw_sha256=sha_file(file),rows=rows,
        source_and_material_unchanged=True,theta_executed=False,training_steps=0,held_rule_inference=False,
        historical_gate_waived=False,semantic_gain_pass=False,assimilation_pass=False,admission=False))
def load(folder,name):
    import torch
    from safetensors.torch import load_file
    r=read(folder/'report.json');file=folder/'raw.safetensors'
    require(set(p.name for p in folder.iterdir())=={'report.json','raw.safetensors'}
        and r['contract']==CONTRACT and r['replica']==name and r['status']=='COMPLETED'
        and r['reference_sha256']==CROSS and r['restored_state_sha256']==old.STATE
        and r['profile']==profile.PROFILE and r['raw_sha256']==sha_file(file)
        and r['source_and_material_unchanged'] and not r['theta_executed'] and r['training_steps']==0
        and not r['held_rule_inference'] and not r['historical_gate_waived'] and not r['admission'],'exact native diagnostic receipt')
    s=load_file(str(file));keys=(*FIELDS,*(f'logits.{k}' for k in ARMS))
    require(set(s)=={f'{i}.{k}' for i in range(len(PROMPTS)) for k in keys},'complete raw native tensor set')
    require([q['prompt'] for q in r['rows']]==list(PROMPTS),'fixed diagnostic prompts')
    for i,q in enumerate(r['rows']):
        require(q['id']==i and q['hashes']=={k:old.vector(s[f'{i}.{k}']) for k in FIELDS}
            and set(q['arms'])==set(ARMS),'raw tensor binding')
        for k in ARMS:
            t=s[f'{i}.logits.{k}'];a=q['arms'][k]
            require(a['sha256']==old.vector(t) and a['token']==int(t.argmax()) and a['processed']==len(q['input_tokens']),'actual logit binding')
        require(torch.equal(s[f'{i}.logits.base'],s[f'{i}.logits.zero']),'exact zero material')
        m=error(s[f'{i}.native_delta'],s[f'{i}.reference_delta'])
        require(m['exact'] or (m['relative_l2'] is not None and m['relative_l2']<=fixed.LIMIT),'actual readout fidelity')
    return r,s
def aggregate(folder,out):
    import torch
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both prescribed replicas')
    a,x=load(folder/'one','one');b,y=load(folder/'two','two')
    require(a['source']==b['source'],'same exact frozen source')
    cases=[]
    for i,p in enumerate(PROMPTS):
        require(a['rows'][i]['input_tokens']==b['rows'][i]['input_tokens'],'same actual prompt tokens')
        exact={k:torch.equal(x[f'{i}.{k}'],y[f'{i}.{k}']) for k in (*FIELDS,*(f'logits.{k}' for k in ARMS))}
        cases.append(dict(id=i,exact=exact,reference_delta_error=error(x[f'{i}.reference_delta'],y[f'{i}.reference_delta']),
            reference_logit_error=error(x[f'{i}.logits.reference'],y[f'{i}.logits.reference'])))
    models=[a['cpu_model'],b['cpu_model']]
    distinct= {'amd','intel'}<=set(map(cross.vendor,models))
    exact=all(all(c['exact'][k] for k in ('source','target','reference_delta','logits.reference','logits.base')) for c in cases)
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',reference_sha256=CROSS,restored_state_sha256=old.STATE,
        receipts={k:sha_file(folder/k/'report.json') for k in REPLICAS},cpu_models=models,distinct_vendors=distinct,cases=cases,
        actual_first_logit_cross_vendor_pass=distinct and exact,synthetic_only=False,full_sequence_qualified=False,
        historical_gate_waived=False,training_steps=0,admission=False))
def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','run','aggregate'))
    for k in ('transport','weights','qualified','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS);a=p.parse_args()
    if a.phase=='prepare':prepare(a.transport)
    elif a.phase=='run':
        try:execute(a.transport,a.weights,a.qualified,a.replica,a.output)
        except Exception as exc:
            a.output.mkdir(parents=True,exist_ok=True)
            dump(a.output/'failure.json',dict(contract=CONTRACT,status='FAILED',replica=a.replica,
                error_type=type(exc).__name__,error=str(exc),training_steps=0,admission=False))
            raise
    else:aggregate(a.material,a.output)
if __name__=='__main__':main()
