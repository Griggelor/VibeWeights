"""Separate staged dev343 recovery; immutable original experiment and canceled partials.
No resume from unreceipted historical weights, no admission or dev337 waiver.
"""
import argparse,hashlib,json,math,os,random,tempfile
from pathlib import Path
from unittest.mock import patch
import probe_phi_local_rule_acquisition as original
from probe_native_bootstrap_comparison import load_candidate,model_hash

CONTRACT='dev343-staged-rule-recovery-v1'
SOURCE_BLOB='c8f6775c02e1545eb146b409f69bd0f4222ff939'
CANCELED_RUN=49030866560
ARMS=original.TRAIN_ARMS

def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):
    # Atomic local receipt replacement, even for an interrupted arm.
    tmp=p.with_name(p.name+'.tmp')
    tmp.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    tmp.replace(p)
def source_check():
    data=Path(original.__file__).read_bytes()
    require(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==SOURCE_BLOB,'exact original source')
    return original.preflight()
def profile(torch):
    return dict(cpu=next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),
        capability=torch.backends.cpu.get_cpu_capability(),torch=torch.__version__,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),config_sha256=hashlib.sha256(torch.__config__.show().encode()).hexdigest(),runner=os.environ.get('RUNNER_NAME'),omp=os.environ.get('OMP_NUM_THREADS'),mkl=os.environ.get('MKL_NUM_THREADS'))
def setup(a,offline):
    import torch
    from probe_phi_bf16_native_transport import logit_dtype
    source_check();torch.set_num_threads(2);torch.manual_seed(original.SEED)
    source=original.dependency(a.prior,a.transport)
    model,tok,info=load_candidate('phi',offline=offline,expected=source)
    require(info==source,'exact original source')
    return model,tok,info,logit_dtype(model,tok),profile(torch)
def schedule(arm):
    require(arm in ARMS,'fixed training arm')
    rows=original.cohort('practice');rng=random.Random(original.SEED);out=[]
    for epoch in range(original.EPOCHS):
        order=list(range(len(rows)));rng.shuffle(order)
        for i in order:
            row=rows[i];out.append(dict(row=row['id'],epoch=epoch,wanted=row['controls' if arm.endswith('-control') else 'labels'][arm[0]]))
    return out
def validate_rows(rows,wanted,baseline):
    require(len(rows)==len(wanted),'fixed row count')
    for r,w in zip(rows,wanted,strict=True):
        arms={'base','zero'}|({'explicit-a','explicit-b'} if w['kind']=='rule' else set()) if baseline else set(original.ARMS)
        require({k:v for k,v in r.items() if k!='arms'}==w and set(r['arms'])==arms,'fixed rows and complete arms')
def check_baseline(b,rows):
    validate_rows(b['rows'],rows,True)
    require(b['summary']==original.baseline_summary(b['rows']),'exact baseline summary')
    return original.baseline_gate(b['summary'])
def check_assess(v,rows):
    validate_rows(v['rows'],rows,False)
    require(v['summary']==original.summary(v['rows']),'exact learned summary')
    return original.learned_gate(v['summary'])
def check_chain(log,chain,arm,initial,final):
    want=schedule(arm)
    require(len(chain)==len(log['steps'])==len(want)==48 and log['before']==initial and log['after']==final and initial!=final,'complete original training schedule')
    prev=initial
    for i,(l,c,w) in enumerate(zip(log['steps'],chain,want,strict=True)):
        require({k:l[k] for k in w}==w and c['index']==i and c['before']==prev and c['before']!=c['after'] and c['target']==l['target'] and c['receipt']=={k:v for k,v in l.items() if k not in ('row','epoch','target','wanted')},'exact step binding and state chain')
        q=c['receipt']
        require(q['steps']==1 and q['source_parameters_updated']==0 and q['target_tokens']==len(c['target']) and bool(c['prompt']) and bool(c['target']) and c['lr']==original.LR and c['clip']==original.CLIP,'original step budget')
        require(all(math.isfinite(q[k]) for k in ('loss_before','loss_after','gradient_norm','clip_scale','residual_before','residual_after')) and q['gradient_norm']>0 and q['clip_scale']==min(1.,original.CLIP/q['gradient_norm']) and min(q['loss_before'],q['loss_after'],q['residual_before'],q['residual_after'])>=0,'finite transactional step receipt')
        prev=c['after']
    require(prev==final,'final state chain')
def train(a):
    from safetensors.torch import save_file
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    require(a.arm in ARMS,'fixed arm')
    a.output.mkdir(parents=True,exist_ok=False)
    m,t,info,dtype,env=setup(a,False)
    b=original.baseline(m,t,info,dtype,original.cohort('validation'));gate=check_baseline(b,original.cohort('validation'))
    require(model_hash(m)==info['state_sha256'],'pretraining source unchanged')
    pre=dict(contract=CONTRACT,canceled_run=CANCELED_RUN,cohort=original.COHORT,arm=a.arm,source=info,profile=env,baseline=b,gate=gate,training_steps=0,admission=False)
    dump(a.output/'pretraining.json',pre)
    if not gate:
        dump(a.output/'report.json',dict(status='BLOCKED_BASELINE',pretraining_sha256=sha(a.output/'pretraining.json'),training_steps=0,admission=False))
        return
    initial=model_hash(original.adapter(info['hidden_size']))
    chain=[];log={};step=NativeLocalTrainingBoundary.step;want=schedule(a.arm)
    def captured(self,prompt,target,*,learning_rate,max_grad_norm):
        i=len(chain);require(i<len(want),'no extra step')
        before=model_hash(self._adapter);require(before==(initial if not chain else chain[-1]['after']),'incoming chain')
        if not chain:save_file(self._adapter.state_dict(),str(a.output/'initial.safetensors'))
        require(learning_rate==original.LR and max_grad_norm==original.CLIP,'exact optimizer parameters')
        rec=step(self,prompt,target,learning_rate=learning_rate,max_grad_norm=max_grad_norm);after=model_hash(self._adapter)
        chain.append(dict(index=i,before=before,after=after,prompt=list(prompt),target=list(target),lr=learning_rate,clip=max_grad_norm,receipt=rec))
        dump(a.output/'chain.json',chain)
        if (i+1)%len(original.cohort('practice'))==0:save_file(self._adapter.state_dict(),str(a.output/f'epoch-{(i+1)//24}.safetensors'))
        return rec
    with patch.object(NativeLocalTrainingBoundary,'step',captured):
        adapter=original.fit(m,t,info,dtype,a.arm,original.cohort('practice'),log)
    final=model_hash(adapter);check_chain(log,chain,a.arm,initial,final)
    require(model_hash(m)==info['state_sha256'],'frozen source unchanged')
    f=a.output/'material.safetensors';save_file(adapter.state_dict(),str(f))
    require(sha(f)==sha(a.output/'epoch-2.safetensors'),'exact final checkpoint bytes')
    dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=a.arm,source=info,cohort=original.COHORT,profile=env,pretraining_sha256=sha(a.output/'pretraining.json'),training=log,chain_sha256=sha(a.output/'chain.json'),initial_sha256=sha(a.output/'initial.safetensors'),epoch_sha256=[sha(a.output/f'epoch-{i}.safetensors') for i in (1,2)],material_sha256=sha(f),initial_state=initial,final_state=final,training_steps=48,source_unchanged=True,admission=False))
def check_arm(folder,arm,source,need_cold=True):
    from safetensors.torch import load_file
    pre=read(folder/'pretraining.json');r=read(folder/'report.json')
    require(pre['contract']==r['contract']==CONTRACT and pre['canceled_run']==CANCELED_RUN and pre['cohort']==r['cohort']==original.COHORT and pre['source']==r['source']==source and pre['arm']==r['arm']==arm and pre['profile']==r['profile'] and pre['gate'] is True and check_baseline(pre['baseline'],original.cohort('validation')) and pre['training_steps']==0 and r['status']=='COMPLETED' and r['training_steps']==48 and r['source_unchanged'] and not pre['admission'] and not r['admission'],'exact successful arm and prequalification')
    require(r['pretraining_sha256']==sha(folder/'pretraining.json') and r['chain_sha256']==sha(folder/'chain.json') and r['initial_sha256']==sha(folder/'initial.safetensors') and r['epoch_sha256']==[sha(folder/f'epoch-{i}.safetensors') for i in (1,2)] and r['material_sha256']==sha(folder/'material.safetensors')==r['epoch_sha256'][1],'exact checkpoint and receipt bytes')
    chain=read(folder/'chain.json');check_chain(r['training'],chain,arm,r['initial_state'],r['final_state'])
    for filename,wanted in (('initial.safetensors',r['initial_state']),('epoch-1.safetensors',chain[23]['after']),('epoch-2.safetensors',r['final_state']),('material.safetensors',r['final_state'])):
        a=original.adapter(source['hidden_size']);a.load_state_dict(load_file(str(folder/filename)),strict=True)
        require(model_hash(a)==wanted,'exact checkpoint state')
    require(model_hash(original.adapter(source['hidden_size']))==r['initial_state'],'original deterministic initialization')
    if need_cold:
        c=read(folder/'cold.json')
        require(c==dict(cold_exact=True,report_sha256=sha(folder/'report.json'),baseline=pre['baseline'],profile=pre['profile'],final_state=r['final_state'],training_steps=0),'strict arm cold baseline and checkpoint receipt')
    return r,a.eval().requires_grad_(False)
def cold_train(a):
    m,t,info,dtype,env=setup(a,True)
    pre=read(a.output/'pretraining.json');require(pre['profile']==env,'same host training cold')
    require(pre['gate'] is True,'blocked pretraining: zero updates, no arm qualification')
    r,adapter=check_arm(a.output,a.arm,info,False)
    practice={row['id']:row for row in original.cohort('practice')}
    for c,w in zip(read(a.output/'chain.json'),schedule(a.arm),strict=True):
        row=practice[w['row']];answer=t.encode(w['wanted'],add_special_tokens=False)
        require(c['prompt']==list(original.encode(t,row['prompt'])) and c['target']==answer+[info['eos'][0]] and original.normalize(t.decode(answer))==w['wanted'],'cold exact practice token binding')
    b=original.baseline(m,t,info,dtype,original.cohort('validation'));same=b==pre['baseline'] and model_hash(m)==info['state_sha256'] and model_hash(adapter)==r['final_state']
    dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=sha(a.output/'report.json'),baseline=b,profile=env,final_state=r['final_state'],training_steps=0))
    require(same,'exact same-host pretraining baseline and material cold')
def material_set(folder,source):
    require({p.name for p in folder.iterdir()}=={'dev343-arm-'+k for k in ARMS},'all four complete original arms')
    mat={};receipts={}
    for arm in ARMS:
        f=folder/('dev343-arm-'+arm);r,a=check_arm(f,arm,source);mat[arm]=a
        receipts[arm]=dict(report_sha256=sha(f/'report.json'),cold_sha256=sha(f/'cold.json'),material_sha256=r['material_sha256'],initial_state=r['initial_state'],final_state=r['final_state'],profile=r['profile'],training_steps=48)
    require(len({x['initial_state'] for x in receipts.values()})==1 and len({x['final_state'] for x in receipts.values()})==4,'matched initialization and distinct arms')
    matched=len({json.dumps({k:v for k,v in x['profile'].items() if k!='runner'},sort_keys=True) for x in receipts.values()})==1
    return mat,dict(contract=CONTRACT,cohort=original.COHORT,source=source,arms=receipts,training_steps=192,matched_training_profile=matched,single_host_training=False,admission=False)
def bind_material(a,source):
    mat,manifest=material_set(a.material,source)
    require(read(a.manifest)==manifest,'exact aggregate material binding')
    return mat,manifest
def parts(split):
    rows=original.cohort(split);return [rows[i:i+2] for i in range(0,len(rows),2)]
def bind_preheld(path,source,manifest_path):
    p=read(path);require(p['contract']==CONTRACT and p['source']==source and p['cohort']==original.COHORT and p['manifest_sha256']==sha(manifest_path) and p['training_steps']==192 and not p['admission'],'exact preheld binding')
    require(p['gate']==check_assess(p['validation'],original.cohort('validation')),'complete validation before held')
    return sha(path)
def shard(a,cold=False):
    m,t,info,dtype,env=setup(a,cold);mat,manifest=bind_material(a,info)
    require(a.split in ('validation','held') and 0<=a.shard<len(parts(a.split)),'fixed shard')
    wanted=parts(a.split)[a.shard];pre=bind_preheld(a.preheld,info,a.manifest) if a.split=='held' else None
    r=dict(contract=CONTRACT,cohort=original.COHORT,source=info,profile=env,split=a.split,shard=a.shard,row_ids=[x['id'] for x in wanted],manifest_sha256=sha(a.manifest),preheld_sha256=pre,training_steps=0,admission=False)
    if not cold:a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'attempt.json',r)
    else:require(read(a.output/'attempt.json')==r,'same host shard identity')
    v=original.assess(m,t,info,dtype,mat,wanted);check_assess(v,wanted)
    baseline=original.baseline(m,t,info,dtype,wanted) if a.split=='held' else None
    if baseline is not None:check_baseline(baseline,wanted)
    require(model_hash(m)==info['state_sha256'] and all(model_hash(x)==manifest['arms'][k]['final_state'] for k,x in mat.items()),'frozen source and material unchanged')
    r=dict(**r,status='COMPLETED',result=v,baseline=baseline)
    if cold:
        same=read(a.output/'report.json')==r
        dump(a.output/'cold.json',dict(cold_exact=same,report_sha256=sha(a.output/'report.json'),actual=r))
        require(same,'strict same-host shard cold')
    else:dump(a.output/'report.json',r)
def collect(a,split,source,pre):
    wanted=parts(split);prefix=f'dev343-{split}'
    require({p.name for p in a.input.iterdir()}=={f'{prefix}-final-{i}' for i in range(len(wanted))} and {p.name for p in a.pre_input.iterdir()}=={f'{prefix}-pre-{i}' for i in range(len(wanted))},'complete fixed artifact sets')
    rows=[];baseline=[];receipts=[]
    for i,w in enumerate(wanted):
        f=a.input/f'{prefix}-final-{i}';q=a.pre_input/f'{prefix}-pre-{i}'
        require({x.name for x in f.iterdir()}=={'attempt.json','report.json','cold.json'} and {x.name for x in q.iterdir()}=={'attempt.json','report.json'},'exact shard members')
        r=read(f/'report.json');t=read(f/'attempt.json')
        require(r['contract']==CONTRACT and r['cohort']==original.COHORT and r['source']==source and r['split']==split and r['shard']==i and r['row_ids']==[x['id'] for x in w] and r['status']=='COMPLETED' and r['manifest_sha256']==sha(a.manifest) and r['preheld_sha256']==pre and r['training_steps']==0 and not r['admission'],'fixed shard binding')
        require(t=={k:v for k,v in r.items() if k not in ('status','result','baseline')} and all((q/k).read_bytes()==(f/k).read_bytes() for k in ('attempt.json','report.json')) and read(f/'cold.json')==dict(cold_exact=True,report_sha256=sha(f/'report.json'),actual=r),'strict preserved pre/cold')
        check_assess(r['result'],w);rows.extend(r['result']['rows'])
        if split=='held':check_baseline(r['baseline'],w);baseline.extend(r['baseline']['rows'])
        else:require(r['baseline'] is None,'no extra validation baseline')
        receipts.append(dict(shard=i,row_ids=r['row_ids'],report_sha256=sha(f/'report.json'),cold_sha256=sha(f/'cold.json'),profile=r['profile']))
    validate_rows(rows,original.cohort(split),False)
    v=dict(rows=rows,summary=original.summary(rows));b=dict(rows=baseline,summary=original.baseline_summary(baseline)) if split=='held' else None
    if b is not None:validate_rows(baseline,original.cohort(split),True)
    return v,b,receipts
def aggregate(a):
    source=original.dependency(a.prior,a.transport);_,manifest=bind_material(a,source)
    pre=bind_preheld(a.preheld,source,a.manifest) if a.split=='held' else None
    v,b,receipts=collect(a,a.split,source,pre);a.output.mkdir(parents=True,exist_ok=False)
    if a.split=='validation':
        dump(a.output/'preheld.json',dict(contract=CONTRACT,cohort=original.COHORT,source=source,manifest_sha256=sha(a.manifest),validation=v,gate=original.learned_gate(v['summary']),shards=receipts,training_steps=192,admission=False))
    else:
        p=read(a.preheld);(a.output/'preheld.json').write_bytes(a.preheld.read_bytes())
        dump(a.output/'report.json',dict(contract=CONTRACT,status='COMPLETED',canceled_run=CANCELED_RUN,original_run_status='cancelled',cohort=original.COHORT,source=source,manifest_sha256=sha(a.manifest),preheld_sha256=pre,material=manifest,validation=p['validation'],validation_shards=p['shards'],held=v,held_baseline=b,held_shards=receipts,original_gate_arithmetic=original.baseline_gate(b['summary']) and p['gate'] and original.learned_gate(v['summary']),per_shard_same_host_cold_exact=True,single_host_study=False,training_steps=192,admission=False,dev337_gate_waiver=False))
def main():
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','train','cold-train','manifest','run','cold','aggregate'))
    q.add_argument('--arm',choices=ARMS);q.add_argument('--split',choices=('validation','held'));q.add_argument('--shard',type=int)
    for k in ('prior','transport','output','material','manifest','preheld','input','pre-input'):q.add_argument('--'+k,type=Path)
    a=q.parse_args();source_check()
    if a.phase=='check':print(dict(arms=list(ARMS),steps_per_arm=len(schedule(ARMS[0])),validation_shards=len(parts('validation')),held_shards=len(parts('held'))))
    elif a.phase=='train':train(a)
    elif a.phase=='cold-train':cold_train(a)
    elif a.phase=='manifest':
        _,m=material_set(a.material,original.dependency(a.prior,a.transport))
        require({p.name for p in a.pre_input.iterdir()}=={'dev343-arm-pre-'+k for k in ARMS},'all four preserved pre-cold artifacts')
        members={'pretraining.json','report.json','chain.json','initial.safetensors','epoch-1.safetensors','epoch-2.safetensors','material.safetensors'}
        for arm in ARMS:
            pre=a.pre_input/('dev343-arm-pre-'+arm);final=a.material/('dev343-arm-'+arm)
            require({p.name for p in pre.iterdir()}==members and {p.name for p in final.iterdir()}==members|{'cold.json'} and all((pre/k).read_bytes()==(final/k).read_bytes() for k in members),'exact preserved pre-cold training artifacts')
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/'manifest.json',m)
    elif a.phase=='aggregate':aggregate(a)
    else:shard(a,a.phase=='cold')
if __name__=='__main__':main()
