"""dev386: isolate frozen Phi first-logit differences across CPU dispatch profiles."""
import argparse
import os
from pathlib import Path
import probe_phi_rule_causal_diagnosis as diag
import recover_phi_rule_diagnostic_cold as recovery
import probe_theta_decoder_order_diagnostic as backend
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read,tensor_hash
from probe_phi_local_fact_acquisition import encode
CONTRACT='dev386-phi-native-backend-diagnostic-v1'
PROFILES=('default','avx2')
REPLICAS=('one','two')
ARMS=('base','zero','a','b','a-control','b-control')

def selected(saved):
    # Fixed first row of each of two original retrospective splits.
    return [(s,saved['result'][s][0]) for s in ('practice','held')]

def execute(prior,transport,diagnostic,profile,replica,out):
    import torch
    from safetensors.torch import load_file,save_file
    from probe_phi_bf16_native_transport import logit_dtype
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(diag.original.SEED)
    env={k:os.environ.get(k) for k in ('ATEN_CPU_CAPABILITY','ONEDNN_MAX_CPU_ISA','DNNL_MAX_CPU_ISA','OMP_NUM_THREADS','MKL_NUM_THREADS')}
    if profile=='avx2':
        require(env['ATEN_CPU_CAPABILITY']=='avx2' and env['ONEDNN_MAX_CPU_ISA']=='AVX2'
            and torch.backends.cpu.get_cpu_capability()=='AVX2','explicit constrained CPU profile')
    else:
        require(all(env[k] is None for k in ('ATEN_CPU_CAPABILITY','ONEDNN_MAX_CPU_ISA','DNNL_MAX_CPU_ISA')),
            'default CPU profile only')
    saved=recovery.validate(diagnostic)
    p=diag.dependency(prior,transport)
    m,tok,info=load_candidate('phi',offline=True,expected=p['source'])
    require(info==saved['source'],'same historical frozen source metadata')
    dtype=logit_dtype(m,tok);mat={}
    for arm in diag.original.TRAIN_ARMS:
        a=diag.original.adapter(info['hidden_size'])
        a.load_state_dict(load_file(str(prior/(arm+'.safetensors'))),strict=True)
        require(model_hash(a)==p['material'][arm]['state_sha256'],'exact saved local material')
        mat[arm]=a.eval().requires_grad_(False)
    gs=diag.original.generators(m,info,dtype,mat);require(tuple(gs)==ARMS,'all original arms')
    out.mkdir(parents=True,exist_ok=False);raw={};rows=[]
    for split,row in selected(saved):
        ids=encode(tok,row['prompt']);require(list(ids)==row['input_tokens'],'exact original prompt token IDs')
        targets={w:diag.target_tokens(tok,w,info)[0] for w in diag.original.WORDS}
        capitals={w:diag.target_tokens(tok,w.capitalize(),info)[0] for w in diag.original.WORDS}
        measures={};base=None
        for arm,g in gs.items():
            tokens,scores,count=diag.capture(g,ids,1)
            t2,s2,c2=diag.capture(g,ids,1)
            require(tokens==t2 and count==c2 and torch.equal(scores,s2),'exact same-process first-logit replay')
            key=f'{split}-{arm}';raw[key]=scores.detach().cpu().contiguous().clone()
            if arm=='base':base=scores
            if arm=='zero':require(torch.equal(base,scores),'exact base/zero')
            now=dict(forced_first={w:diag.measure(scores,t) for w,t in targets.items()},
                capital_first={w:diag.measure(scores,t) for w,t in capitals.items()},
                delta=diag.first_delta(scores,base),first_token=tokens[0])
            hist=row['arms'][arm]
            before=dict(forced_first={w:hist['forced'][w]['steps'][0] for w in targets},
                capital_first=hist['capital_first'],delta=hist['delta'],first_token=hist['free']['tokens'][0])
            measures[arm]=dict(sha256=tensor_hash(scores),now=now,historical=before,
                exact_historical_metrics=now==before,token_identical=now['first_token']==before['first_token'])
        rows.append(dict(split=split,id=row['id'],input_tokens=list(ids),arms=measures))
    require(model_hash(m)==info['state_sha256'] and all(model_hash(v)==p['material'][k]['state_sha256'] for k,v in mat.items()),
        'frozen source and material unchanged')
    f=out/'first-logits.safetensors';save_file(raw,str(f))
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',profile=profile,replica=replica,
        historical_report_sha256=recovery.PIN,source=info,backend=backend.cpu_receipt(),env=env,
        rows=rows,first_logits_file_sha256=sha_file(f),same_process_exact=True,
        source_and_material_unchanged=True,training_steps=0,full_diagnostic_replay=False,admission=False))

def aggregate(folder,out):
    import torch
    from safetensors.torch import load_file
    names=[f'{p}-{r}' for p in PROFILES for r in REPLICAS]
    require(set(p.name for p in folder.iterdir())==set(names),'all independent profile/replica receipts')
    raw={};reports={}
    for n in names:
        d=folder/n;require(set(p.name for p in d.iterdir())=={'report.json','first-logits.safetensors'},'exact artifact members')
        r=read(d/'report.json')
        require(r['contract']==CONTRACT and r['status']=='COMPLETED' and n==r['profile']+'-'+r['replica']
            and r['historical_report_sha256']==recovery.PIN and r['same_process_exact']
            and r['source_and_material_unchanged'] and not r['admission'] and r['training_steps']==0
            and sha_file(d/'first-logits.safetensors')==r['first_logits_file_sha256'],'exact profile receipt')
        s=load_file(str(d/'first-logits.safetensors'))
        require(len(r['rows'])==2 and set(s)=={f'{row["split"]}-{arm}' for row in r['rows'] for arm in ARMS}
            and all(tensor_hash(s[f'{row["split"]}-{arm}'])==row['arms'][arm]['sha256']
                and int(s[f'{row["split"]}-{arm}'].argmax())==row['arms'][arm]['now']['first_token']
                for row in r['rows'] for arm in ARMS),'raw tensor binding')
        raw[n]=s;reports[n]=r
    require(all(r['source']==reports[names[0]]['source'] for r in reports.values()),'same exact frozen source')
    pairs={}
    for i,a in enumerate(names):
        for b in names[i+1:]:
            stats={}
            for k,x in raw[a].items():
                y=raw[b][k];d=x.double()-y.double()
                stats[k]=dict(exact=torch.equal(x,y),unequal=int(x.ne(y).sum()),max_abs=float(d.abs().max()),
                    rms=float(d.square().mean().sqrt()),argmax_equal=int(x.argmax())==int(y.argmax()))
            pairs[a+'__'+b]=stats
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',pairs=pairs,
        backends={k:r['backend'] for k,r in reports.items()},historical_exact_counts={
            k:sum(a['exact_historical_metrics'] for row in r['rows'] for a in row['arms'].values())
            for k,r in reports.items()},raw_receipts={k:sha_file(folder/k/'report.json') for k in names},
        full_diagnostic_replay=False,old_gate_waived=False,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','aggregate'))
    for k in ('prior','transport','diagnostic','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--profile',choices=PROFILES);p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args()
    require(a.output is not None,'explicit output')
    if a.phase=='run':
        require(all(v is not None for v in (a.prior,a.transport,a.diagnostic,a.profile,a.replica)),'explicit dependencies')
        execute(a.prior,a.transport,a.diagnostic,a.profile,a.replica,a.output)
    else:
        require(a.material is not None,'material required');aggregate(a.material,a.output)
if __name__=='__main__':main()
