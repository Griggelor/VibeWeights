"""Prospective native construction and common calibration; no transfer inference.
Disabled without the new exact independently audited positive-control receipt.
"""
import argparse, hashlib, json, math, os, re, tempfile, zipfile
from pathlib import Path
import numpy as np
import phi_matched_causal_construction as mathcore
import probe_phi_fresh_matched_format_baseline as cohort
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev466-native-matched-construction.json'
CONTRACT='dev466-native-matched-construction-v1'
COHORT='2f4f01e502b25fdc339e8fffffaf0360ad876b9e223fafb327741b4ecf52ed58'
PINS={'scripts/phi_matched_causal_construction.py':'b85412b365d91e2963a04c566dbc6ae75605ecc2',
      'scripts/probe_phi_fresh_matched_format_baseline.py':'9a07c58fb047627d37c1bc2c85a43160c44ba692',
      'scripts/probe_phi_native_cap_aware_readout.py':'c0da1dddf7e1be81b40cf80f7553b8fec9180557',
      'scripts/probe_phi_complete_sequence_objective.py':'e06b45c3c76c61c2aa8bb2584255bf342a6c448d',
      'scripts/probe_phi_native_causal_joint_comparison.py':'a797be0fc50ce01154aa5184a7e1047174145278',
      'scripts/probe_phi_dense_fit_functional.py':'a6ead71fa22b353ace9e4eb89cbd4f98c607221f'}
AGG=dict(run=49155077819,head='970815b88a70f69ba86af31c8ca2448a98f6e755',id=16697498400,
         name='phi-native-causal-joint-aggregate',bytes=3015,sha256=cohort.AGGREGATE_SHA)
AUDIT=dict(run=49168852380,head='88d73eee66601b5721470d37bf6b8ac801355f58',id=16699805079,
           name='phi-independent-causal-joint-audit',bytes=1902,sha256='82d13f6397eed6fb5ff976af1f55da89b977d376c1f41742f7cd52a5c7be4cb3')
AUDIT_MEMBER='fa54b7c48df3b1235ed89dbaf5ff83923c2fe75c9dd9844b7d7ba9e7ac1e58e6'
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def pin(v,name):
    require(isinstance(v,dict) and set(v)==set(AGG) and v['name']==name
            and all(type(v[k]) is int and v[k]>0 for k in ('run','id','bytes'))
            and isinstance(v['head'],str) and re.fullmatch('[0-9a-f]{40}',v['head'])
            and isinstance(v['sha256'],str) and re.fullmatch('[0-9a-f]{64}',v['sha256']),'exact artifact identity')
def gate(p):
    require(set(p)=={'contract','enabled','aggregate','prior_audit','baseline','baseline_audit','cohort_sha256','retained_training_authorized','admission'}
            and p['contract']==CONTRACT and type(p['enabled']) is bool and p['aggregate']==AGG and p['prior_audit']==AUDIT
            and p['cohort_sha256']==COHORT and p['retained_training_authorized'] is False and p['admission'] is False,'fixed prospective scope')
    if not p['enabled']:
        require(p['baseline'] is p['baseline_audit'] is None,'disabled without independent final baseline');return False
    pin(p['baseline'],'dev463-fresh-format-final');pin(p['baseline_audit'],'phi-independent-fresh-format-audit')
    require(p['baseline']['run']==49169273234 and p['baseline']['head']=='817c7a81b943aac83aa620b425a8e5b8589fc21a'
            and len({v['id'] for v in (p['aggregate'],p['prior_audit'],p['baseline'],p['baseline_audit'])})==4
            and p['baseline_audit']['run'] not in (p['baseline']['run'],AGG['run'],AUDIT['run']),
            'exact distinct final study and independent audit')
    return True
def check():
    for path,sha in PINS.items():
        b=(ROOT/path).read_bytes()
        require(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha,'exact helper '+path)
    require(cohort.sha(cohort.canonical(cohort.cohort()))==COHORT,'frozen full prospective cohort')
    p=json.loads(PLAN.read_bytes());return p,gate(p)
def member(folder,p,n):
    f=folder/f"github-actions-artifact-{p['id']}.zip"
    with f.open('rb') as q:
        require(f.stat().st_size==p['bytes'] and hashlib.file_digest(q,'sha256').hexdigest()==p['sha256'],'exact original ZIP')
    with zipfile.ZipFile(f) as z:
        require(z.namelist()==[n] and z.testzip() is None,'exact member/CRC')
        return z.read(n)
def positive(summary):
    require(set(summary)=={'templates','positive_control_pass'} and summary['positive_control_pass'] is True
            and set(summary['templates'])=={'0','1','2'}
            and all(v['total']==8 and type(v['paired']) is int and 7<=v['paired']<=8 for v in summary['templates'].values()),
            'BLOCKED: new absolute paired baseline not qualified')
def dependencies(folder):
    p,enabled=check();require(enabled,'BLOCKED: exact dev463/464 final positive-control qualification required')
    source=cohort.dependency(folder/f"github-actions-artifact-{AGG['id']}.zip")
    ag=json.loads(member(folder,AGG,'report.json'))
    ab=member(folder,AUDIT,'audit.json');require(cohort.sha(ab)==AUDIT_MEMBER,'exact final dev458 member')
    a=json.loads(ab)
    require(a['contract']=='dev458-independent-causal-joint-audit-v1' and a['scope']=='final'
            and a['modes']==ag['modes'] and a['receipts']==ag['receipts'] and a['totals']['raw_tensors']==7032
            and a['totals']['readouts']==256 and a['per_shard_same_host_cold_exact'] and not a['admission'],'exact final predecessor audit')
    v=p['baseline'];f=folder/f"github-actions-artifact-{v['id']}.zip"
    with f.open('rb') as q:
        require(f.stat().st_size==v['bytes'] and hashlib.file_digest(q,'sha256').hexdigest()==v['sha256'],'exact final baseline ZIP')
    with zipfile.ZipFile(f) as z:
        require(set(z.namelist())=={'report.json','raw.safetensors','cold.json'} and len(z.namelist())==3,'exact baseline members')
        rb=z.read('report.json');cb=z.read('cold.json');r=json.loads(rb)
        with z.open('raw.safetensors') as q:raw=hashlib.file_digest(q,'sha256').hexdigest()
    receipt=dict(report_sha256=cohort.sha(rb),raw_sha256=raw,cold_sha256=cohort.sha(cb),tensor_count=len(r['raw_tensor_hashes']))
    require(r['raw_sha256']==raw and json.loads(cb)==dict(cold_exact=True,report_sha256=receipt['report_sha256'],raw_sha256=raw,actual=r,training_steps=0),'exact baseline strict cold')
    require(r['contract']==cohort.CONTRACT and r['status']=='COMPLETED' and r['source']==source and r['cohort_sha256']==COHORT
            and r['training_steps']==r['retained_training_updates']==0 and not any(r[k] for k in ('held_model_read','validation_model_read','admission')),'fixed baseline scope')
    positive(r['summary'])
    ib=member(folder,p['baseline_audit'],'audit.json');i=json.loads(ib)
    require(i['contract']=='dev464-independent-fresh-format-audit-v1' and i['scope']=='final' and i['final']==receipt
            and i['cohort_sha256']==COHORT and i['summary']==r['summary'] and i['strict_same_host_cold']
            and i['native_generations']==72 and i['raw_logits']==receipt['tensor_count']
            and i['training_steps']==0 and not any(i[k] for k in ('model_reexecution','tokenizer_reexecution','held_model_read','admission')),
            'exact independent final baseline receipt')
    return source,r,dict(baseline=receipt,baseline_audit_sha256=cohort.sha(ib),prior_audit_sha256=AUDIT_MEMBER)
def tag(k): return '.'.join(k)
def execute(a):
    import torch
    from safetensors.torch import save_file
    import probe_phi_profile_matched_learning as old
    import probe_phi_native_causal_joint_comparison as joint
    import probe_phi_complete_sequence_objective as seq
    from probe_phi_native_causal_joint_comparison import original,dense,suffix,train
    from probe_native_bootstrap_comparison import model_hash,load_candidate,tensor_hash
    from probe_phi_bf16_native_transport import logit_dtype
    from probe_phi_same_host_sequence_fit import capture_repeat_exact
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    source,fresh,receipts=dependencies(a.materials)
    require(os.environ.get('HF_HUB_OFFLINE')==os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(old.task.SEED)
    require(np.__version__=='2.3.5' and torch.backends.cpu.get_cpu_capability()=='AVX2'
            and all(os.environ.get(k)==v for k,v in old.profile.PROFILE.items())
            and os.environ.get('OPENBLAS_NUM_THREADS')=='1','explicit profile')
    b,pin=old.dependencies(a.baseline,a.diagnostic,a.transport);require(pin==train.PROFILE and b['source']==source,'exact source dependencies')
    m,t,info=load_candidate('phi',offline=True,expected=source)
    require(info==source and old.task.target_tokens(t,info)==cohort.TARGETS==b['target_tokens'],'fixed target ABI')
    args=old.model_args(m,info,logit_dtype(m,t));zero=old.task.adapter(info['hidden_size']);initial=model_hash(zero)
    require(initial==b['initial_adapter_sha256']==fresh['initial_state'] and not bool(zero.output.weight.detach().any()),'exact zero state')
    zb=NativeLocalTrainingBoundary(m,zero,**args)
    practice=cohort.cohort()['practice'];ids={r['id']:tuple(old.encode(t,r['prompt'])) for r in practice}
    require({k:list(v) for k,v in ids.items()}=={r['id']:r['arms']['zero']['prompt_tokens'] for r in fresh['rows']},'exact original fresh practice tokens')
    raw={};cases={};fit={};cal={};w0=zero.output.weight.detach().clone()
    for k,v in zero.state_dict().items():raw['initial.'+k]=v.detach().contiguous().clone()
    for r in practice:
        k=r['id'];p=ids[k]
        for word in cohort.WORDS:
            target=tuple(cohort.TARGETS[word]);key=f'construct.{k}.{word}'
            base,H=dense.observe_features(zb,zero,p,target);again,G=dense.observe_features(zb,zero,p,target)
            require(capture_repeat_exact(base,H,again,G),'exact repeated native construction features')
            suffix.save_capture(raw,key+'.base',base);suffix.save_capture(raw,key+'.repeat',again)
            raw[key+'.features']=H;raw[key+'.features_repeat']=G
            x=base['logits'][0].float().clone();x[target[0]]=-torch.inf
            g,value=seq.gradient(zb,p,target,base,'complete-ce',int(x.argmax()))
            require(math.isfinite(value),'finite actual native gradient objective')
            raw[key+'.gradient']=g
            keys=tuple(p+target[:1]);prefixes=tuple(keys[:i+1] for i in range(len(keys)))
            mask=np.array([i<len(p) for i in range(len(keys))],dtype=bool)
            cases[k,word]=(H[0].numpy(),base['native'][0].float().numpy(),g[0].float().numpy(),mask,prefixes)
        if r['template']==0:
            base,H=dense.observe_features(zb,zero,p,(info['eos'][0],));again,G=dense.observe_features(zb,zero,p,(info['eos'][0],))
            require(capture_repeat_exact(base,H,again,G),'exact common prompt calibration features')
            suffix.save_capture(raw,'cal.'+k+'.base',base);suffix.save_capture(raw,'cal.'+k+'.repeat',again)
            raw['cal.'+k+'.features']=H;raw['cal.'+k+'.features_repeat']=G;cal[k]=(base,H)
        print('construction',k,flush=True)
    require(len(cases)==48 and len(cal)==8,'exact practice-only capture grid')
    require(model_hash(zero)==initial,'original adapter unchanged by gradient captures')
    fit_error=None;calibration=None;native={};states={};weights={}
    try:
        for arm,design in mathcore.KEYS:
            rows=[r for r in practice if r['template'] in cohort.DESIGNS[design]]
            require(len(rows)==16,'exact matched design count')
            examples=[cases[r['id'],r['controls' if arm.endswith('-control') else 'labels'][arm[0]]] for r in rows]
            H,h,g,mask=[np.concatenate([v[j] for v in examples],axis=0) for j in range(4)]
            keys=tuple(k for v in examples for k in v[4])
            W,rec=mathcore.construct(H,h,g,mask,keys);weights[arm,design]=W;fit[tag((arm,design))]=rec
            raw['unscaled.'+tag((arm,design))]=torch.from_numpy(W.copy())
        CH=np.concatenate([v[1][0].numpy() for v in cal.values()]);Ch=np.concatenate([v[0]['native'][0].float().numpy() for v in cal.values()])
        matched,calibration=mathcore.equalize(CH,Ch,weights)
        calibration['receipts']={tag(k):v for k,v in calibration['receipts'].items()}
    except (RuntimeError,np.linalg.LinAlgError) as e:
        fit_error=str(e);matched={}
    if matched:
        # All eight matrices fixed before observing any native fitted calibration.
        for k in mathcore.KEYS:raw['weight.'+tag(k)]=torch.from_numpy(matched[k].copy())
        for k in mathcore.KEYS:
            adapter=old.task.adapter(info['hidden_size']);require(model_hash(adapter)==initial,'matched original initialization')
            with torch.no_grad():adapter.output.weight.copy_(raw['weight.'+tag(k)])
            state=model_hash(adapter);states[tag(k)]=state;boundary=NativeLocalTrainingBoundary(m,adapter,**args)
            squared=0.;rows=[]
            for row,(base,H) in cal.items():
                key='native-cal.'+tag(k)+'.'+row
                rec=joint.measure_teacher(boundary,adapter,ids[row],(info['eos'][0],),base,raw,key)
                # The dummy EOS loss is saved for evidence only, never used for fit, scale or eligibility.
                q=raw[key+'.realized'];h=base['native'];d=float((q.double()-h.double()).square().sum())
                squared+=d;rows.append(dict(row=row,squared_displacement=d,repair=rec))
            n=math.sqrt(squared);budget=calibration['budget'];gap=abs(n-budget)/budget
            native[tag(k)]=dict(norm=n,relative_gap=gap,within_tolerance=gap<=mathcore.MATCH_TOL,rows=rows)
            require(model_hash(adapter)==state,'immutable transient fitted state')
            with torch.no_grad():adapter.output.weight.copy_(w0)
            require(model_hash(adapter)==initial,'exact transient rollback');del adapter,boundary
    require(model_hash(m)==source['state_sha256'] and model_hash(zero)==initial,'unchanged source and original material')
    eligible=fit_error is None and len(native)==8 and all(v['within_tolerance'] for v in native.values())
    a.output.mkdir(parents=True,exist_ok=False);f=a.output/'raw.safetensors';save_file(dict(sorted(raw.items())),str(f))
    with f.open('rb') as q:raw_sha=hashlib.file_digest(q,'sha256').hexdigest()
    report=dict(contract=CONTRACT,status='COMPLETED',eligible_for_readout=eligible,fit_error=fit_error,
                native_budget_failure=bool(native) and not all(v['within_tolerance'] for v in native.values()),
                source=source,profile=old.profile.PROFILE,cohort_sha256=COHORT,qualification_plan_sha256=cohort.sha(PLAN.read_bytes()),
                dependencies=receipts,initial_state=initial,practice_tokens={k:list(v) for k,v in ids.items()},
                gradient_captures=48,fit=fit,calibration=calibration,native_calibration=native,states=states,
                raw_sha256=raw_sha,raw_tensor_hashes={k:tensor_hash(v) for k,v in sorted(raw.items())},
                transient_fit_count=len(fit),training_steps=0,retained_training_updates=0,all_transient_states_discarded=True,
                held_model_read=False,validation_model_read=False,transfer_model_read=False,admission=False)
    (a.output/'report.json').write_bytes(cohort.canonical(report)+b'\n')
def cold(a):
    b=(a.output/'report.json').read_bytes();r=json.loads(b)
    with tempfile.TemporaryDirectory() as d:
        args=argparse.Namespace(**vars(a));args.output=Path(d)/'cold';execute(args);n=(args.output/'report.json').read_bytes()
        with (args.output/'raw.safetensors').open('rb') as f:raw=hashlib.file_digest(f,'sha256').hexdigest()
        same=b==n and raw==r['raw_sha256']
        (a.output/'cold.json').write_bytes(cohort.canonical(dict(cold_exact=same,report_sha256=cohort.sha(b),raw_sha256=raw,actual=json.loads(n),training_steps=0))+b'\n')
        require(same,'exact same-host strict cold')
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('baseline','diagnostic','transport','materials','output'):q.add_argument('--'+k,type=Path)
    a=q.parse_args()
    if a.phase=='check':print('qualified='+str(check()[1]).lower())
    elif a.phase=='run':execute(a)
    else:cold(a)
