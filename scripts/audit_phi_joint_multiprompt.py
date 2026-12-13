"""Independent dev448 joint-fit saved-array audit, disabled until exact evidence exists.
No model/tokenizer/gradient execution. Original initial material and full fitted states
are reconstructed from raw FP32 bytes; projection checks are numerical, not a
claim of cross-host kernel identity.
"""
import argparse,hashlib,json,math,re,zipfile
from pathlib import Path
import numpy as np
import torch
import audit_phi_greedy_saved_arrays as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev449-multiprompt-audit.json'
CONTRACT='dev449-independent-multiprompt-audit-v1'
SOURCE_BLOB='5793a591c54595d8db13cea01831dee3bb24a1ce'
SOURCE_PATH='scripts/probe_phi_joint_multiprompt_fit.py'
BASELINE=dict(run=48782915201,id=16522982341,name='one',sha256='41916f08675f1b46fb76248670eb3c19e42e82c0393616a28f30def1e104b6ab',report_sha256='1a66b62d6a79c0891b8e22774bbb0e16b34d20beae9133c5e3da5078eec21dff')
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
def check_plan(p):
    check(set(p)=={'contract','scope','baseline','source_blob','pre','final','qualification_plan_sha256'} and p['contract']==CONTRACT and p['baseline']==BASELINE and p['source_blob']==SOURCE_BLOB and p['scope'] in ('disabled','pre-cold','final'),'fixed prospective audit scope')
    if p['scope']=='disabled':
        check(p['pre'] is p['final'] is p['qualification_plan_sha256'] is None,'disabled without evidence');return False
    check(digest(p['qualification_plan_sha256']),'exact executed plan digest')
    for key in ('pre','final') if p['scope']=='final' else ('pre',):
        v=p[key];check(isinstance(v,dict) and set(v)=={'run','head','id','name','sha256','bytes'} and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and type(v['bytes']) is int and v['bytes']>0 and digest(v['head'],40) and digest(v['sha256']) and v['name']==('phi-joint-multiprompt-fit-pre-cold' if key=='pre' else 'phi-joint-multiprompt-fit'),'exact original artifact')
    if p['scope']=='final':
        check(p['pre']['run']==p['final']['run'] and p['pre']['head']==p['final']['head'] and p['pre']['id']!=p['final']['id'],'same original run pair')
    else:check(p['final'] is None,'no premature final pin')
    return True
def check_source():
    v=(ROOT/SOURCE_PATH).read_bytes()
    check(hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()==SOURCE_BLOB,'exact executed source')
def word(row,arm,corrupt=True):
    i=int(row.rsplit('-',1)[1]);bit=i%2
    return WORDS[bit^int(arm[0]=='b')^int(corrupt and arm.endswith('-control') and i in (0,1,4,5))]
def scope(row):
    return 'fit' if row in FIT else ('new-template' if int(row.rsplit('-',1)[1])<4 else 'new-practice-identity')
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
def baseline(folder):
    p=folder/f"github-actions-artifact-{BASELINE['id']}.zip"
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==BASELINE['sha256'],'exact historical baseline ZIP')
    with zipfile.ZipFile(p) as z:
        check(set(z.namelist())=={'backend.json','report.json'} and z.testzip() is None,'baseline members')
        raw=z.read('report.json');check(sha(raw)==BASELINE['report_sha256'],'exact baseline report')
        b=json.loads(raw)['baseline']
    check(b['initial_adapter_sha256']==INITIAL and b['target_tokens']==TARGETS and set(b['practice_tokens'])==set(ROWS),'original token and initialization binding')
    return b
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
def candidate_check(c,H,g,req,q,n,rec):
    h,y=c['native'],c['actual'];v=-g.astype(np.float64)
    check(g.shape==h.shape==req.shape==q.shape and all(x.dtype==np.float32 and np.isfinite(x).all() for x in (g,req,q)),'construction candidate ABI')
    room=np.maximum(.125*np.linalg.norm(h.astype(np.float64),axis=-1,keepdims=True)-np.linalg.norm(y.astype(np.float64)-h.astype(np.float64),axis=-1,keepdims=True),0.)
    lengths=np.linalg.norm(v,axis=-1,keepdims=True);expected=np.where(lengths>0,v/np.maximum(lengths,1e-300)*room*.5,0.).astype(np.float32);expected[:,n:]=0
    check(norm(expected-req)<=1e-6*max(norm(expected),1e-20) and not np.any(req[:,n:]) and eq(q[:,n:],y[:,n:]) and eq(np.where(req==0,y,prior.bf(y+req)),q),'fixed descent request and exact prompt-only BF16 realization')
    disp=q.astype(np.float64)-y.astype(np.float64)
    check(rec['cap_pass']==cap(h,q) and rec['changed']==int(np.count_nonzero(disp)) and close(norm(req),rec['requested_l2']) and close(norm(disp),rec['realized_displacement_l2']) and close(float((g.astype(np.float64)*disp).sum()),rec['linear_prediction']),'original direct geometry')
    return eq(expected,req)
def ridge_check(examples,w,update,fitted,goal,rec):
    H,h,y,d,q=(np.concatenate([x[k] for x in examples],axis=0).astype(np.float64) for k in ('H','h','y','d','q'))
    expected=np.where(q!=y,q-h,d);gram=H@H.T;ridge=.001*float(np.diag(gram).mean())
    check(eq(expected.astype(np.float32),goal) and eq(w+update,fitted) and rec['feature_rows']==len(goal) and close(ridge,rec['ridge']) and close(norm(fitted.astype(np.float64)-w),rec['weight_change_l2']),'exact common fit goal and fitted state')
    calc=(H.T@np.linalg.solve(gram+ridge*np.eye(len(H)),expected-H@w.astype(np.float64).T)).T.astype(np.float32)
    rel=norm(calc-update)/max(norm(update),1e-20)
    check(rel<1e-6,'independent common ridge numerical consistency')
    # Saved-feature reachability, not native replay.
    pred=H@fitted.astype(np.float64).T;error=norm(pred-expected)/max(norm(expected),1e-20)
    return dict(ridge_exact=eq(calc,update),ridge_relative_error=rel,feature_rank=int(np.linalg.matrix_rank(H)),feature_rows=len(H),goal_relative_error=error)
def readout(A,key,ids,first_base,first_H,w,eos,r):
    tokens=[];prefixes=[];reason=None;checks=[]
    for i in range(2):
        tag=key+('.first' if i==0 else '.second');prefixes.append(ids+tokens)
        base=first_base if i==0 else A.capture(key+'.second.base',len(ids)+1,1)
        H=A.get(tag+'.features');p=A.get(tag+'.projected');d=A.get(tag+'.delta');z=A.get(tag+'.realized')
        if i==0:check(eq(H,first_H),'first-prefix actual projection input equals saved feature')
        rec=projection_check(H,w,p,base['native'],d,z);checks.append(rec)
        if not rec['physical_cap']:
            reason='first-cap' if i==0 else 'second-cap';A.absent(tag+'.logits');break
        logits=A.get(tag+'.logits');check(logits.shape==(1,200064) and np.isfinite(logits).all(),'greedy native logit ABI')
        tokens.append(int(logits[0].argmax()))
        if tokens[-1] in eos:break
    check(r==dict(tokens=tokens,terminated=bool(tokens and tokens[-1] in eos),blocked_reason=reason,prefixes=prefixes),'actual generated-prefix token/EOS receipt')
    return checks
def exact(r,target):return r['blocked_reason'] is None and r['terminated'] and r['tokens']==target
def audit_arrays(r,a,b):
    A=Arrays(a);check(r['contract']=='dev448-joint-multiprompt-fit-v1' and r['status']=='COMPLETED' and r['source']==b['source'] and r['initial_state']==b['initial_adapter_sha256']==INITIAL and r['initial_adapter_tensors']==7 and r['all_fits_fixed_before_readout'] is True and r['fit_ids']==list(FIT) and r['readout_ids']==list(ROWS) and r['prompt_tokens']==b['practice_tokens'] and r['targets']==TARGETS and r['fraction']==.5 and r['ridge_relative']==.001 and r['all_transient_states_discarded'] is True and r['training_steps']==r['retained_training_updates']==0 and not any(r[k] for k in ('held_model_read','validation_model_read','semantic_gain_pass','admission')),'fixed construction scope')
    initial={k:A.get('initial.'+k) for k in SHAPES};w=A.get('original_output_weight')
    check(state_hash(initial)==INITIAL and eq(w,initial['output.weight']) and not np.any(w),'exact complete initial state and zero projection')
    check([(v['row'],v['word']) for v in r['construction']]==[(k,word) for k in FIT for word in WORDS],'all eight fixed construction targets')
    construction={};counts=dict(ce=0,repeated_arrays=0,construction_casts=0,requested_exact=0,projection_checks=0,scale_exact=0,projection_cap_pass=0,readouts=0,full_state_hashes=1,ridge=0)
    for rec in r['construction']:
        k,label=rec['row'],rec['word'];n=len(r['prompt_tokens'][k]);key=f'construct.{k}.{label}';c,H=A.repeat(key,n+1,2);counts['repeated_arrays']+=7
        target=TARGETS[label];l=c['logits'];loss=prior.ce(l,target);check(loss==rec['baseline_loss']==rec['objective_value'],'exact complete CE objective');counts['ce']+=1
        g=A.get(key+'.gradient');req=A.get(key+'.requested');q=A.get(key+'.candidate')
        counts['requested_exact']+=int(candidate_check(c,H,g,req,q,n,rec['cap']));counts['construction_casts']+=1
        if rec['cap']['cap_pass']:
            dl=A.get(key+'.direct.logits');dm=rec['direct'];rival=int(np.argmax(np.where(np.arange(l.shape[1])==target[0],-np.inf,l[0])));prior.metrics(dl,target,rival,dm['metrics']);ce=prior.ce(dl,target);check(dm['loss']==ce and dm['loss_delta']==ce-loss,'exact direct CE');counts['ce']+=1
        else:check(rec['direct'] is None,'blocked construction');A.absent(key+'.direct.logits')
        construction[(k,label)]=dict(H=H[0],h=c['native'][0],y=c['actual'][0],d=c['delta'][0],q=q[0],receipt=rec)
    bases={}
    for k in ROWS:
        bases[k]=A.repeat('readout.'+k,len(r['prompt_tokens'][k]),1);counts['repeated_arrays']+=7
    check(set(r['baseline'])==set(ROWS),'complete baseline readout')
    eos=r['source']['eos']
    def consume(k,key,w,receipt):
        c,H=bases[k];checks=readout(A,key,r['prompt_tokens'][k],c,H,w,eos,receipt)
        counts['projection_checks']+=len(checks);counts['scale_exact']+=sum(x['scale_exact'] for x in checks);counts['projection_cap_pass']+=sum(x['physical_cap'] for x in checks);counts['readouts']+=1
        return max(x['projection_max_abs'] for x in checks)
    max_proj=max(consume(k,'baseline.'+k,w,r['baseline'][k]) for k in ROWS)
    check([x['arm'] for x in r['arms']]==list(ARMS),'four fixed matched arms')
    out={};by_arm={}
    for arm,rec in zip(ARMS,r['arms'],strict=True):
        examples=[construction[(k,word(k,arm))] for k in FIT];eligible=all(x['receipt']['cap']['cap_pass'] for x in examples)
        check(rec['construction']==[x['receipt'] for x in examples] and rec['eligible']==eligible,'all four construction examples or blocked')
        if not eligible:
            check(not rec['rows'],'blocked whole fit');out[arm]=dict(eligible=False);continue
        key='fit.'+arm;update=A.get(key+'.weight_displacement');fitted=A.get(key+'.fitted_output_weight');goal=A.get(key+'.requested_goal')
        ridge=ridge_check(examples,w,update,fitted,goal,rec);counts['ridge']+=1
        check(state_hash({**initial,'output.weight':fitted})==rec['fit_state_sha256'],'complete fitted state reconstructed');counts['full_state_hashes']+=1
        check([v['row'] for v in rec['rows']]==list(ROWS),'all fixed readouts')
        by_arm[arm]={}
        for v in rec['rows']:
            k=v['row'];semantic=TARGETS[word(k,arm,False)];assigned=TARGETS[word(k,arm)] if k in FIT else None
            check(v['scope']==scope(k) and v['semantic_target']==semantic and v['assigned_fit_target']==assigned,'independent fixed readout targets')
            max_proj=max(max_proj,consume(k,key+'.'+k,fitted,v['greedy']))
            check(v['semantic_exact']==exact(v['greedy'],semantic) and v['assigned_fit_exact']==(exact(v['greedy'],assigned) if assigned else None),'independent readout classification')
            by_arm[arm][k]=v
        out[arm]=dict(eligible=True,**ridge,scopes={s:dict(total=sum(scope(k)==s for k in ROWS),semantic_exact=sum(v['semantic_exact'] for k,v in by_arm[arm].items() if scope(k)==s)) for s in ('fit','new-template','new-practice-identity')},assigned_fit_exact=sum(by_arm[arm][k]['assigned_fit_exact'] for k in FIT))
    check(r['transient_fit_count']==counts['ridge'] and set(a)==A.used,'complete raw tensor consumption')
    paired=None
    if len(by_arm)==4:
        paired={}
        for s in ('fit','new-template','new-practice-identity'):
            keys=[k for k in ROWS if scope(k)==s];paired[s]=dict(total=len(keys),learned_pair=sum(all(by_arm[arm][k]['semantic_exact'] for arm in ('a','b')) for k in keys),control_pair=sum(all(by_arm[arm][k]['semantic_exact'] for arm in ('a-control','b-control')) for k in keys),baseline_pair=sum(all(exact(r['baseline'][k],TARGETS[word(k,arm,False)]) for arm in ('a','b')) for k in keys))
    return dict(counts=counts,arms=out,paired=paired,max_projection_abs_error=max_proj,raw_tensors=len(a))
def audit(folder,p):
    check_source();check(check_plan(p),'BLOCKED: exact original evidence required')
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    check(torch.__version__=='2.10.0+cpu' and torch.backends.cpu.get_cpu_capability()=='AVX2','explicit exact CE profile')
    def load(pin,pre):
        path=folder/f"github-actions-artifact-{pin['id']}.zip";check(path.stat().st_size==pin['bytes'],'exact original length')
        prior.PINS[pin['id']]=pin['sha256'];return prior.load(folder,pin['id'],pre)
    r,a,receipt=load(p['pre'],True);final=None
    check(r['qualification_plan_sha256']==p['qualification_plan_sha256'],'exact executed plan binding')
    if p['final']:
        rr,aa,final=load(p['final'],False);check(rr==r and final['report_sha256']==receipt['report_sha256'] and final['raw_sha256']==receipt['raw_sha256'],'exact pre/final report/raw/cold');del aa,rr
    result=audit_arrays(r,a,baseline(folder))
    return dict(contract=CONTRACT,scope=p['scope'],pre=receipt,final=final,**result,model_reexecution=False,tokenizer_reexecution=False,gradient_reexecution=False,full_adapter_state_reconstruction=True,rollback_receipt_only=True,training_steps=0,admission=False)
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','audit'));q.add_argument('--folder',type=Path);q.add_argument('--output',type=Path);a=q.parse_args();p=json.loads(PLAN.read_bytes())
    if a.phase=='check':check_source();print('qualified='+str(check_plan(p)).lower())
    else:a.output.write_text(json.dumps(audit(a.folder,p),sort_keys=True,indent=2,allow_nan=False)+'\n')
