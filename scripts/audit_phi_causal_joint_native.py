"""Independent raw-array audit for dev457 final causal comparison.
Reuses dev454 independent numerical primitives, never imports native probe.
"""
import argparse,hashlib,json,re,zipfile,math
from pathlib import Path
import numpy as np
import torch
import audit_phi_greedy_saved_arrays as prior
import audit_phi_bf16_cap_repair as geometry
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev458-causal-joint-audit.json'
CONTRACT='dev458-independent-causal-joint-audit-v1'
SOURCE_PATH='scripts/probe_phi_native_causal_joint_comparison.py'
SOURCE_BLOB='a797be0fc50ce01154aa5184a7e1047174145278'
ORIGINAL=dict(run=49133968556,head='e806376cc95fc0fc0f37a27e7f7794d2a33b70f8',id=16689231705,name='phi-joint-multiprompt-fit',sha256='dcf2f6d76bb6550f0ffc5a02df8eefefe76ccf2995930c37c82cbf3dce4c741b',bytes=218821442)
SURROGATE=dict(run=49151739905,head='3bdbaca4568a57a2a8d59c1c617107b0394a8eb2',id=16691094324,name='phi-saved-causal-joint-gradient',sha256='dbfc9f77f1ccb5c9f8d7c4d9a795a1b4096eb308e917a401324515a32f5d5421',bytes=39684402)
MODES=('original','aggregate-raw','renorm-mean-request')
INITIAL='e05f0f380f96d7fa6aa5caf0b0b0a096d8a8634a40badeb43070020a9d823044'
SHAPES={'instruction':(64,),'key.weight':(64,3072),'mix.bias':(64,),'mix.weight':(64,128),'output.weight':(3072,64),'query.weight':(64,3072),'value.weight':(64,3072)}
ROWS=tuple(f'practice-{f}-{i}' for f in range(2) for i in range(8))
FIT=ROWS[:4]
ARMS=('a','b','a-control','b-control')
WORDS=('red','blue')
TARGETS={'red':[1291,200020],'blue':[18789,200020]}
CAPTURE=('native','delta','original','actual','source','logits')
check=prior.check;eq=prior.eq;norm=prior.norm;cap=prior.cap;close=prior.close;sha=prior.sha
def digest(s,n=64):return isinstance(s,str) and re.fullmatch('[0-9a-f]{'+str(n)+'}',s) is not None
def state_hash(arr):
    check(set(arr)==set(SHAPES),'all seven adapter tensors');h=hashlib.sha256()
    for k,x in sorted(arr.items()):
        check(x.dtype==np.dtype('<f4') and x.shape==SHAPES[k] and np.isfinite(x).all(),'exact initial/fitted tensor ABI')
        th=sha(b'torch.float32'+json.dumps(list(x.shape)).encode()+x.tobytes(order='C'))
        h.update(k.encode()+b'\0'+th.encode()+b'\0')
    return h.hexdigest()
def projection_check(H,w,p,h,d,z):
    check(H.ndim==3 and H.shape[:2]==h.shape[:2] and H.shape[-1]==64 and w.shape==(3072,64) and p.shape==h.shape==d.shape==z.shape and h.shape[-1]==3072 and all(x.dtype==np.float32 and np.isfinite(x).all() for x in (H,w,p,h,d,z)),'projection ABI')
    # FP32 dot-product forward error bound (conservative, 2n+2 rounded operations).
    # Saved projected value is the actual kernel result; not assumed cross-host exact.
    x=H.astype(np.float64);v=w.astype(np.float64);expected=x@v.T
    u=2.**-24;gamma=(130*u)/(1-130*u);bound=gamma*(np.abs(x)@np.abs(v).T)+130*2.**-149
    err=np.abs(expected-p.astype(np.float64))
    check(np.all(err<=bound),'actual FP32 projection within arithmetic bound')
    # Independently recompute the original physical scale from saved kernel output.
    hd=h.astype(np.float64);pd=p.astype(np.float64);lim=np.linalg.norm(hd,axis=-1,keepdims=True)*.125
    scale=np.minimum(1.,lim/np.maximum(np.linalg.norm(pd,axis=-1,keepdims=True),1e-12))
    want=(pd*scale).astype(np.float32)
    check(norm(want-d)<=1e-6*max(norm(want),1e-20),'bounded FP32 residual scaling')
    check(eq(np.where(d==0,h,prior.bf(h+d)),z),'exact BF16 realization from saved delta')
    return dict(projection_max_abs=float(err.max()),scale_exact=eq(want,d),physical_cap=cap(h,z))
class Arrays:
    def __init__(self,a):self.a=a;self.used=set()
    def get(self,k):
        self.used.add(k);return self.a[k]
    def absent(self,k):check(k not in self.a,'unexpected array '+k)
    def capture(self,key,n,positions):
        c={k:self.get(key+'.'+k) for k in CAPTURE}
        check(all(c[k].shape==(1,n,3072) and c[k].dtype==np.float32 and np.isfinite(c[k]).all() for k in ('native','delta','original','actual','source')) and c['logits'].shape==(positions,200064) and np.isfinite(c['logits']).all(),'native capture ABI')
        check(not np.any(c['delta']) and eq(c['native'],c['actual']) and eq(c['native'],c['original']),'zero initial adapter realization')
        return c
    def repeat(self,key,n,positions):
        c=self.capture(key+'.base',n,positions);r=self.capture(key+'.repeat',n,positions)
        H=self.get(key+'.features');G=self.get(key+'.features_repeat')
        check(H.shape==(1,n,64) and H.dtype==np.float32 and np.isfinite(H).all() and eq(H,G) and all(eq(c[k],r[k]) for k in CAPTURE),'exact repeated capture and features')
        return c,H

def repair_check(h,incoming,d,z,scale,safe):
    # Independent NumPy replay of the fixed 20 bisection steps, not the Torch hook.
    check(safe.dtype==np.int8 and scale.dtype==np.float64 and safe.shape==scale.shape==h.shape[:-1] and np.isin(safe,[0,1]).all(),'repair receipt ABI')
    out,q,sc,sf=geometry.repair(h,incoming)
    check(eq(safe,sf.astype(np.int8)) and eq(scale,sc) and eq(out,d) and eq(q,z),'exact independent bisection and BF16 realization')
    check(cap(h,z),'unchanged physical cap')
    return dict(rows=int(safe.size),changed=int((~sf).sum()),minimum_scale=float(scale.min()))
def readout(A,key,ids,first_base,first_H,w,eos,r,kind):
    tokens=[];prefixes=[];reason=None;repairs=[];checks=[]
    for i in range(2):
        tag=key+('.first' if i==0 else '.second');prefixes.append(ids+tokens)
        base=first_base if i==0 else A.capture(key+'.second.base',len(ids)+1,1)
        H=A.get(tag+'.features');p=A.get(tag+'.projected');d=A.get(tag+'.delta');z=A.get(tag+'.realized')
        if i==0:check(eq(H,first_H),'first actual features equal saved repeated features')
        h=base['native']
        if kind=='repaired':
            incoming=A.get(tag+'.unrepaired_delta')
            rec=projection_check(H,w,p,h,incoming,geometry.rounded(h,incoming))
            repairs.append(repair_check(h,incoming,d,z,A.get(tag+'.scale'),A.get(tag+'.safe')))
            allowed=True
        else:
            rec=projection_check(H,w,p,h,d,z);allowed=rec['physical_cap']
        checks.append(dict(original_cap=rec['physical_cap'],actual_cap=allowed,projection_max_abs=rec['projection_max_abs'],scale_exact=rec['scale_exact']))
        if not allowed:
            reason='first-cap' if i==0 else 'second-cap';A.absent(tag+'.logits');break
        logits=A.get(tag+'.logits');check(logits.shape==(1,200064) and np.isfinite(logits).all(),'actual native logit ABI')
        tokens.append(int(logits[0].argmax()))
        if tokens[-1] in eos:break
    check(r==dict(tokens=tokens,terminated=bool(tokens and tokens[-1] in eos),blocked_reason=reason,prefixes=prefixes,repairs=repairs),'actual generated-prefix/EOS/repair receipt')
    return checks
def exact(g,t):return g['blocked_reason'] is None and g['terminated'] and g['tokens']==t

def pin(v,name):
    check(isinstance(v,dict) and set(v)==set(ORIGINAL) and v['name']==name and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and type(v['bytes']) is int and v['bytes']>0 and digest(v['head'],40) and digest(v['sha256']),'exact artifact identity')
EXECUTED_RUN=49155077819
EXECUTED_HEAD='970815b88a70f69ba86af31c8ca2448a98f6e755'
EXECUTED_PLAN_SHA='855dfa43f5347dba19f481f6494a18b9dcc8879ed54a439e1e39e24805fed61b'
NATIVE=dict(run=49148680564,head='d737ba58a2b1d9a65721d6adc5532d595f2e7599',id=16693381671,name='phi-native-cap-aware-readout',sha256='ca182dc0fdd8c7027a78163b3eccc794f48d4b0b9e739a232c96daafe37dac25',bytes=426073540)
NATIVE_AUDIT=dict(run=49154837913,head='bb1257727d0345176aa7307e4db24dcbac2bf490',id=16693466598,name='phi-independent-native-cap-audit',sha256='ca8fdb727ea43f4693861d353397c24ffe6c8a9a46c7f4f31dbb58a595997274',bytes=1092)
def check_plan(p):
    check(set(p)=={'contract','scope','source_blob','original','surrogate','native','native_audit','shards','aggregate','qualification_plan_sha256'} and p['contract']==CONTRACT and p['source_blob']==SOURCE_BLOB and p['original']==ORIGINAL and p['surrogate']==SURROGATE and p['scope'] in ('disabled','pre-cold','final'),'fixed prospective scope')
    if p['scope']=='disabled':
        check(p['native'] is p['native_audit'] is p['shards'] is p['aggregate'] is p['qualification_plan_sha256'] is None,'disabled without evidence');return False
    final=p['scope']=='final'
    check(p['qualification_plan_sha256']==EXECUTED_PLAN_SHA and isinstance(p['shards'],dict) and bool(p['shards']) and set(p['shards'])<=set(ARMS),'exact executed plan and nonempty fixed worlds')
    check(p['native']==NATIVE and p['native_audit']==NATIVE_AUDIT,'exact final native dependency pins')
    if final:
        check(set(p['shards'])==set(ARMS),'all four worlds for final')
        pin(p['aggregate'],'phi-native-causal-joint-aggregate')
        check(p['aggregate']['run']==EXECUTED_RUN and p['aggregate']['head']==EXECUTED_HEAD,'exact executed aggregate identity')
    else:check(p['aggregate'] is None,'no premature aggregate')
    ids=[]
    for arm in ARMS:
        if arm not in p['shards']:continue
        pair=p['shards'][arm];check(isinstance(pair,dict) and set(pair)==({'pre','final'} if final else {'pre'}),'exact stage-specific artifact set')
        for k,name in (('pre','pre-cold'),('final','final')) if final else (('pre','pre-cold'),):
            v=pair[k];pin(v,f'dev457-{arm}-{name}')
            check(v['run']==EXECUTED_RUN and v['head']==EXECUTED_HEAD,'exact executed native study');ids.append(v['id'])
    if final:ids.append(p['aggregate']['id'])
    check(len(set(ids))==len(ids) and not set(ids)&{ORIGINAL['id'],SURROGATE['id'],NATIVE['id'],NATIVE_AUDIT['id']},'distinct original artifacts')
    return True
def check_source():
    v=(ROOT/SOURCE_PATH).read_bytes();check(hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()==SOURCE_BLOB,'exact executed native source')
def path_for(folder,p):
    f=folder/f"github-actions-artifact-{p['id']}.zip"
    check(f.stat().st_size==p['bytes'],'exact archive length');return f
def load(folder,p,pre):
    path_for(folder,p);prior.PINS[p['id']]=p['sha256'];return prior.load(folder,p['id'],pre)
def report_only(folder,p,kind):
    f=path_for(folder,p)
    with f.open('rb') as q:check(hashlib.file_digest(q,'sha256').hexdigest()==p['sha256'],'exact outer ZIP')
    with zipfile.ZipFile(f) as z:
        if kind in ('audit','aggregate'):
            name='audit.json' if kind=='audit' else 'report.json';check(z.namelist()==[name] and z.testzip() is None,'exact member');return json.loads(z.read(name))
        cold=kind=='final';wanted={'report.json','raw.safetensors'}|({'cold.json'} if cold else set())
        check(set(z.namelist())==wanted and len(z.namelist())==len(wanted),'exact native member set')
        rb=z.read('report.json');r=json.loads(rb)
        with z.open('raw.safetensors') as q:raw=hashlib.file_digest(q,'sha256').hexdigest()
        check(raw==r['raw_sha256'],'exact raw hash and CRC');cb=z.read('cold.json') if cold else None
        receipt=dict(report_sha256=sha(rb),raw_sha256=raw,cold_sha256=None if cb is None else sha(cb),tensor_count=len(r['raw_tensor_hashes']))
        if cold:check(json.loads(cb)==dict(cold_exact=True,report_sha256=receipt['report_sha256'],raw_sha256=raw,actual=r,training_steps=0),'exact strict cold')
        return r,receipt
def teacher(A,key,base,H,w,target,rec):
    h=base['native'];F=A.get(key+'.features');p=A.get(key+'.projected');incoming=A.get(key+'.unrepaired_delta');d=A.get(key+'.delta');q=A.get(key+'.realized')
    check(eq(F,H),'exact repeated teacher feature input')
    proj=projection_check(F,w,p,h,incoming,geometry.rounded(h,incoming))
    rep=repair_check(h,incoming,d,q,A.get(key+'.scale'),A.get(key+'.safe'))
    actual={k:A.get(key+'.actual.'+k) for k in CAPTURE}
    check(eq(actual['native'],h) and eq(actual['source'],base['source']) and eq(actual['delta'],d) and eq(actual['original'],q) and eq(actual['actual'],q),'exact actual native teacher boundary')
    check(actual['logits'].shape==(2,200064) and np.isfinite(actual['logits']).all(),'teacher logit ABI')
    base_loss=prior.ce(base['logits'],target);loss=prior.ce(actual['logits'],target)
    check(rec==dict(target=target,loss=loss,baseline_loss=base_loss,loss_delta=loss-base_loss,teacher_forced_top1=actual['logits'].argmax(axis=-1).tolist(),changed_rows=rep['changed'],rows=rep['rows']),'exact actual teacher CE/argmax/repair receipt')
    return proj,rep
def audit_arm(r,a,h,ha,s,sa,n,material,plan_digest):
    A=Arrays(a);arm=r['arm'];eos=r['source']['eos']
    check(arm in ARMS and r['contract']=='dev457-native-causal-joint-comparison-v1' and r['status']=='COMPLETED' and r['materials']==material and r['qualification_plan_sha256']==plan_digest and all(r[k]==h[k]==n[k] for k in ('source','initial_state','fit_ids','readout_ids','prompt_tokens','targets')) and r['fit_ids']==list(FIT) and r['readout_ids']==list(ROWS) and r['targets']==TARGETS and r['fraction']==.125 and r['iterations']==20 and r['transient_fit_count']==r['training_steps']==r['retained_training_updates']==0 and r['all_transient_states_discarded'] and not any(r[k] for k in ('held_model_read','validation_model_read','semantic_gain_pass','admission')),'fixed immutable arm scope')
    oa=next(v for v in h['arms'] if v['arm']==arm);na=next(v for v in n['arms'] if v['arm']==arm)
    init={k:A.get('initial.'+k) for k in SHAPES};check(state_hash(init)==INITIAL==r['initial_state'] and all(eq(v,ha['initial.'+k]) for k,v in init.items()),'exact initial state')
    bases={};teachers={};counts=dict(states=1,readouts=0,projections=0,scale_exact=0,physical_cap=0,repaired_prefixes=0,repair_rows=0,changed_rows=0,teacher_evaluations=0,teacher_ce_checks=0,repeated_arrays=0)
    for k in ROWS:
        c,H=A.repeat('readout.'+k,len(r['prompt_tokens'][k]),1);bases[k]=(c,H);counts['repeated_arrays']+=7
        cmp={v:eq(c[v],ha['readout.'+k+'.base.'+v]) for v in CAPTURE};cmp['features']=eq(H,ha['readout.'+k+'.features'])
        check(cmp==r['historical_prompt_capture'][k],'historical feature/capture receipt')
        if k in FIT:teachers[k]=A.repeat('teacher.'+k,len(r['prompt_tokens'][k])+1,2);counts['repeated_arrays']+=7
    check(set(r['baseline'])==set(ROWS),'all fixed baseline readouts')
    def consume(k,key,w,g,kind):
        c,H=bases[k];cs=readout(A,key,r['prompt_tokens'][k],c,H,w,eos,g,kind);counts['readouts']+=1;counts['projections']+=len(cs)
        counts['scale_exact']+=sum(v['scale_exact'] for v in cs);counts['physical_cap']+=sum(v['actual_cap'] for v in cs)
        counts['repaired_prefixes']+=len(g['repairs']);counts['repair_rows']+=sum(v['rows'] for v in g['repairs']);counts['changed_rows']+=sum(v['changed'] for v in g['repairs'])
    for k in ROWS:consume(k,'baseline.'+k,init['output.weight'],r['baseline'][k],'original')
    check([m['mode'] for m in r['modes']]==list(MODES),'all fixed modes')
    for m in r['modes']:
        mode=m['mode'];key='mode.'+mode;w=A.get('weight.'+mode)
        check(eq(w,sa[f'{arm}.{mode}.weight']) and state_hash({**init,'output.weight':w})==m['state_sha256'],'exact immutable full candidate state')
        if mode=='original':check(eq(w,ha[f'fit.{arm}.fitted_output_weight']) and m['state_sha256']==oa['fit_state_sha256']==na['fit_state_sha256'],'exact original full fitted state')
        counts['states']+=1
        check([v['row'] for v in m['rows']]==[v['row'] for v in oa['rows']]==[v['row'] for v in na['rows']]==list(ROWS) and m['linear_prediction']==s['arms'][arm][mode]['linear_prediction_by_prompt'],'fixed rows and saved prediction')
        losses=[]
        for v,hv,nv in zip(m['rows'],oa['rows'],na['rows'],strict=True):
            k=v['row'];check(all(v[t]==hv[t]==nv[t] for t in ('row','scope','semantic_target','assigned_fit_target')),'fixed original target binding')
            g=v['greedy'];consume(k,key+'.'+k,w,g,'repaired');check(g['blocked_reason'] is None and v['semantic_exact']==exact(g,v['semantic_target']) and v['assigned_fit_exact']==(None if v['assigned_fit_target'] is None else exact(g,v['assigned_fit_target'])),'actual repaired classification')
            check(v['historical_repaired_exact']==({t:g[t]==nv['controls']['repaired'][t] for t in g} if mode=='original' else None),'historical repaired comparison')
            if k in FIT:
                check(v['teacher'] is not None and v['assigned_fit_target'] is not None,'fixed teacher target')
                c,H=teachers[k];proj,rep=teacher(A,key+'.teacher.'+k,c,H,w,v['assigned_fit_target'],v['teacher'])
                counts['teacher_evaluations']+=1;counts['teacher_ce_checks']+=2;counts['projections']+=1;counts['scale_exact']+=int(proj['scale_exact']);counts['physical_cap']+=1;counts['repaired_prefixes']+=1;counts['repair_rows']+=rep['rows'];counts['changed_rows']+=rep['changed'];losses.append(v['teacher']['loss_delta'])
            else:check(v['teacher'] is None and v['assigned_fit_target'] is None,'no readout-only teacher target')
        check(m['actual_teacher_loss_delta']==sum(losses),'exact aggregate actual teacher loss')
    check(set(a)==A.used and counts['states']==4 and counts['readouts']==64 and counts['teacher_evaluations']==12 and counts['teacher_ce_checks']==24 and counts['repeated_arrays']==140,'complete raw coverage')
    counts['raw_tensors']=len(a);return counts
def summary(reports):
    out={}
    for i,mode in enumerate(MODES):
        arms={r['arm']:{v['row']:v for v in r['modes'][i]['rows']} for r in reports}
        scopes={}
        for scope in ('fit','new-template','new-practice-identity'):
            keys=[k for k in ROWS if arms['a'][k]['scope']==scope];check(all(arms[a][k]['scope']==scope for a in ARMS for k in keys),'matched scope')
            scopes[scope]=dict(total=len(keys),learned_pair=sum(all(arms[a][k]['semantic_exact'] for a in ('a','b')) for k in keys),control_pair=sum(all(arms[a][k]['semantic_exact'] for a in ('a-control','b-control')) for k in keys),per_arm={a:sum(arms[a][k]['semantic_exact'] for k in keys) for a in ARMS})
        out[mode]=dict(scopes=scopes,teacher_loss_delta={r['arm']:r['modes'][i]['actual_teacher_loss_delta'] for r in reports},assigned_fit_exact={a:sum(v['assigned_fit_exact'] is True for v in arms[a].values()) for a in ARMS})
    return out
def audit(folder,p):
    check_source();check(check_plan(p),'BLOCKED: exact complete evidence')
    torch.set_num_threads(2);torch.set_num_interop_threads(1);check(torch.__version__=='2.10.0+cpu' and torch.backends.cpu.get_cpu_capability()=='AVX2','exact CE profile')
    h,ha,hr=load(folder,ORIGINAL,False);s,sa,sr=load(folder,SURROGATE,True);n,nr=report_only(folder,p['native'],'final');na=report_only(folder,p['native_audit'],'audit')
    check(s['original']==n['original_receipt']==na['original']==hr and na['scope']=='final' and na['final']==nr and na['counts']['repair_prefixes']==128 and not na['admission'],'exact original and native qualification')
    material=dict(original=hr,surrogate=sr,native=nr);receipts={};reports=[];counts={}
    for arm in ARMS:
        if arm not in p['shards']:continue
        pair=p['shards'][arm]
        if p['scope']=='final':
            rp,pr=report_only(folder,pair['pre'],'pre');r,a,rr=load(folder,pair['final'],False)
            check(rp==r and rr['report_sha256']==pr['report_sha256'] and rr['raw_sha256']==pr['raw_sha256'],'exact same-host pre/final report and raw')
        else:r,a,rr=load(folder,pair['pre'],True)
        check(r['arm']==arm,'exact world identity')
        counts[arm]=audit_arm(r,a,h,ha,s,sa,n,material,p['qualification_plan_sha256']);receipts[arm]=rr;reports.append(r);del a
    if p['scope']=='pre-cold':
        per_arm={}
        for r in reports:
            per_arm[r['arm']]={}
            for m in r['modes']:
                per_arm[r['arm']][m['mode']]=dict(teacher_loss_delta=m['actual_teacher_loss_delta'],linear_prediction=m['linear_prediction'],scopes={scope:dict(total=sum(v['scope']==scope for v in m['rows']),semantic_exact=sum(v['semantic_exact'] for v in m['rows'] if v['scope']==scope),assigned_fit_exact=sum(v['assigned_fit_exact'] is True for v in m['rows'] if v['scope']==scope)) for scope in ('fit','new-template','new-practice-identity')})
        return dict(contract=CONTRACT,scope='pre-cold',original=hr,surrogate=sr,native=nr,receipts=receipts,counts=counts,totals={k:sum(c[k] for c in counts.values()) for k in next(iter(counts.values()))},per_arm=per_arm,completed_worlds=list(counts),paired_aggregate=None,per_shard_same_host_cold_exact=False,single_host_study=False,model_reexecution=False,tokenizer_reexecution=False,gradient_reexecution=False,rollback_receipt_only=True,training_steps=0,admission=False)
    v=summary(reports);ag=report_only(folder,p['aggregate'],'aggregate')
    check(ag==dict(contract='dev457-native-causal-joint-aggregate-v1',status='COMPLETED',qualification_plan_sha256=p['qualification_plan_sha256'],source=h['source'],materials=material,receipts=receipts,modes=v,per_shard_same_host_cold_exact=True,single_host_study=False,profiles={r['arm']:r['environment'] for r in reports},training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,admission=False),'independent aggregate exact')
    return dict(contract=CONTRACT,scope='final',original=hr,surrogate=sr,native=nr,receipts=receipts,counts=counts,totals={k:sum(c[k] for c in counts.values()) for k in counts['a']},modes=v,per_shard_same_host_cold_exact=True,single_host_study=False,model_reexecution=False,tokenizer_reexecution=False,gradient_reexecution=False,rollback_receipt_only=True,training_steps=0,admission=False)
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','audit'));q.add_argument('--folder',type=Path);q.add_argument('--output',type=Path);a=q.parse_args();p=json.loads(PLAN.read_bytes())
    if a.phase=='check':check_source();print('qualified='+str(check_plan(p)).lower())
    else:a.output.write_text(json.dumps(audit(a.folder,p),sort_keys=True,indent=2,allow_nan=False)+'\n')
