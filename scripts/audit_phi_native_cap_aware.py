"""Independent saved-array auditor for native paired cap-aware dev453.
No model/gradient/tokenizer replay. Projection is a numerical arithmetic check.
"""
import argparse,hashlib,json,re
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
import audit_phi_bf16_cap_repair as geometry

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev454-native-cap-audit.json'
CONTRACT='dev454-independent-native-cap-audit-v1'
SOURCE_PATH='scripts/probe_phi_native_cap_aware_readout.py'
SOURCE_BLOB='c0da1dddf7e1be81b40cf80f7553b8fec9180557'
ORIGINAL=dict(run=49133968556,head='e806376cc95fc0fc0f37a27e7f7794d2a33b70f8',id=16689231705,name='phi-joint-multiprompt-fit',sha256='dcf2f6d76bb6550f0ffc5a02df8eefefe76ccf2995930c37c82cbf3dce4c741b',bytes=218821442)
EXECUTED_HEAD='d737ba58a2b1d9a65721d6adc5532d595f2e7599'
KINDS=('original','repaired')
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

def check_plan(p):
    check(set(p)=={'contract','scope','source_blob','original','pre','final','qualification_plan_sha256'} and p['contract']==CONTRACT and p['source_blob']==SOURCE_BLOB and p['original']==ORIGINAL and p['scope'] in ('disabled','pre-cold','final'),'fixed prospective scope')
    if p['scope']=='disabled':
        check(p['pre'] is p['final'] is p['qualification_plan_sha256'] is None,'disabled without evidence');return False
    check(digest(p['qualification_plan_sha256']),'exact executed plan digest')
    for k in ('pre','final') if p['scope']=='final' else ('pre',):
        v=p[k]
        check(isinstance(v,dict) and set(v)==set(ORIGINAL) and v['head']==EXECUTED_HEAD and type(v['run']) is int and v['run']>0 and type(v['id']) is int and v['id']>0 and type(v['bytes']) is int and v['bytes']>0 and digest(v['sha256']) and v['name']==('phi-native-cap-aware-readout-pre-cold' if k=='pre' else 'phi-native-cap-aware-readout'),'exact executed artifact pin')
    if p['scope']=='final':
        check(p['pre']['run']==p['final']['run'] and p['pre']['id']!=p['final']['id'],'same native run pair')
    else:check(p['final'] is None,'no premature final pin')
    return True
def check_source():
    v=(ROOT/SOURCE_PATH).read_bytes()
    check(hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()==SOURCE_BLOB,'exact executed source')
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
def audit_arrays(r,a,hist,ha,hreceipt):
    A=Arrays(a)
    check(r['contract']=='dev453-native-cap-aware-readout-v1' and r['status']=='COMPLETED' and r['source']==hist['source'] and r['original_receipt']==hreceipt and r['initial_state']==hist['initial_state']==INITIAL and r['fit_ids']==hist['fit_ids']==list(FIT) and r['readout_ids']==hist['readout_ids']==list(ROWS) and r['prompt_tokens']==hist['prompt_tokens'] and r['targets']==hist['targets']==TARGETS and r['fraction']==.125 and r['iterations']==20 and r['transient_fit_count']==r['training_steps']==r['retained_training_updates']==0 and r['all_transient_states_discarded'] and not any(r[k] for k in ('held_model_read','validation_model_read','semantic_gain_pass','admission')),'fixed immutable original scope')
    initial={k:A.get('initial.'+k) for k in SHAPES}
    check(state_hash(initial)==INITIAL and all(eq(v,ha['initial.'+k]) for k,v in initial.items()) and not np.any(initial['output.weight']),'exact original full initial state')
    bases={};counts=dict(states=1,readouts=0,projections=0,original_cap_pass=0,actual_cap_pass=0,exact_scale=0,repeated_arrays=0,repair_prefixes=0,repair_rows=0,changed_rows=0,common_prefixes=0,unchanged_common_prefixes=0,historical_capture_exact=0)
    check(set(r['historical_prompt_capture'])==set(ROWS),'fixed historical captures')
    for k in ROWS:
        c,H=A.repeat('readout.'+k,len(r['prompt_tokens'][k]),1);bases[k]=(c,H);counts['repeated_arrays']+=7
        comparison={v:eq(c[v],ha['readout.'+k+'.base.'+v]) for v in CAPTURE};comparison['features']=eq(H,ha['readout.'+k+'.features'])
        check(comparison==r['historical_prompt_capture'][k],'independent historical comparison');counts['historical_capture_exact']+=sum(comparison.values())
    eos=r['source']['eos'];max_proj=0.
    def consume(k,key,w,g,kind):
        nonlocal max_proj
        c,H=bases[k];checks=readout(A,key,r['prompt_tokens'][k],c,H,w,eos,g,kind)
        counts['readouts']+=1;counts['projections']+=len(checks)
        for rec in checks:
            for field in ('original_cap_pass','actual_cap_pass','exact_scale'):
                counts[field]+=int(rec[{'original_cap_pass':'original_cap','actual_cap_pass':'actual_cap','exact_scale':'scale_exact'}[field]])
            max_proj=max(max_proj,rec['projection_max_abs'])
        counts['repair_prefixes']+=len(g['repairs']);counts['repair_rows']+=sum(x['rows'] for x in g['repairs']);counts['changed_rows']+=sum(x['changed'] for x in g['repairs'])
    check(set(r['baseline'])==set(ROWS),'complete baseline readout')
    for k in ROWS:consume(k,'baseline.'+k,initial['output.weight'],r['baseline'][k],'original')
    check([x['arm'] for x in r['arms']]==[x['arm'] for x in hist['arms']]==list(ARMS),'all four immutable worlds')
    out={};all_rows={}
    for arm,rec,old in zip(ARMS,r['arms'],hist['arms'],strict=True):
        key='fit.'+arm;w=A.get(key+'.fitted_output_weight')
        check(eq(w,ha[key+'.fitted_output_weight']) and state_hash({**initial,'output.weight':w})==rec['fit_state_sha256']==old['fit_state_sha256'] and old['eligible'],'exact complete original fitted state');counts['states']+=1
        check([v['row'] for v in rec['rows']]==[v['row'] for v in old['rows']]==list(ROWS),'all fixed readouts')
        all_rows[arm]={}
        for v,p in zip(rec['rows'],old['rows'],strict=True):
            k=v['row'];check(all(v[t]==p[t] for t in ('row','scope','semantic_target','assigned_fit_target')) and set(v['controls'])==set(KINDS),'exact original target/scope')
            for kind in KINDS:consume(k,key+'.'+kind+'.'+k,w,v['controls'][kind],kind)
            # Pair key layout has kind before row; compare directly.
            c,u=v['controls']['original'],v['controls']['repaired'];common=0;same=0
            for i,suf in enumerate(('first','second')):
                if not(i<len(c['prefixes']) and i<len(u['prefixes']) and c['prefixes'][i]==u['prefixes'][i]):continue
                common+=1;o=key+'.original.'+k+'.'+suf;q=key+'.repaired.'+k+'.'+suf
                check(eq(a[o+'.delta'],a[q+'.unrepaired_delta']),'matched same-host unrepaired delta')
                if u['repairs'][i]['changed']==0:
                    check(all(eq(a[o+'.'+s],a[q+'.'+s]) for s in ('delta','realized','logits','features','projected')),'exact common already-feasible prefix');same+=1
            check(same==v['unchanged_common_prefixes'],'exact unchanged prefix count');counts['common_prefixes']+=common;counts['unchanged_common_prefixes']+=same
            check(v['historical_original_exact']=={t:c[t]==p['greedy'][t] for t in p['greedy']},'historical original readout comparison')
            for kind,g in v['controls'].items():
                check(v['semantic_exact'][kind]==exact(g,v['semantic_target']) and v['assigned_fit_exact'][kind]==(None if v['assigned_fit_target'] is None else exact(g,v['assigned_fit_target'])),'independent exact target classification')
            all_rows[arm][k]=v
        out[arm]={s:{kind:dict(total=sum(v['scope']==s for v in rec['rows']),semantic_exact=sum(v['semantic_exact'][kind] for v in rec['rows'] if v['scope']==s),blocked=sum(v['controls'][kind]['blocked_reason'] is not None for v in rec['rows'] if v['scope']==s),assigned_fit_exact=sum(v['assigned_fit_exact'][kind] is True for v in rec['rows'] if v['scope']==s)) for kind in KINDS} for s in ('fit','new-template','new-practice-identity')}
    check(set(a)==A.used and counts['readouts']==144 and counts['states']==5,'complete raw coverage')
    paired={}
    for s in ('fit','new-template','new-practice-identity'):
        keys=[k for k in ROWS if all_rows['a'][k]['scope']==s]
        paired[s]={kind:dict(total=len(keys),learned_pair=sum(all(all_rows[arm][k]['semantic_exact'][kind] for arm in ('a','b')) for k in keys),control_pair=sum(all(all_rows[arm][k]['semantic_exact'][kind] for arm in ('a-control','b-control')) for k in keys)) for kind in KINDS}
    return dict(counts=counts,arms=out,paired=paired,max_projection_abs_error=max_proj,raw_tensors=len(a))
def audit(folder,p):
    check_source();check(check_plan(p),'BLOCKED: exact evidence required')
    def load(pin,pre):
        path=folder/f"github-actions-artifact-{pin['id']}.zip";check(path.stat().st_size==pin['bytes'],'exact original length')
        prior.PINS[pin['id']]=pin['sha256'];return prior.load(folder,pin['id'],pre)
    h,ha,hr=load(ORIGINAL,False);r,a,pr=load(p['pre'],True);final=None
    check(r['qualification_plan_sha256']==p['qualification_plan_sha256'],'exact executed qualification plan')
    if p['final']:
        rr,aa,final=load(p['final'],False);check(rr==r and final['report_sha256']==pr['report_sha256'] and final['raw_sha256']==pr['raw_sha256'],'exact pre/final cold');del aa,rr
    return dict(contract=CONTRACT,scope=p['scope'],original=hr,pre=pr,final=final,**audit_arrays(r,a,h,ha,hr),model_reexecution=False,tokenizer_reexecution=False,gradient_reexecution=False,rollback_receipt_only=True,training_steps=0,admission=False)
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','audit'));q.add_argument('--folder',type=Path);q.add_argument('--output',type=Path);a=q.parse_args();p=json.loads(PLAN.read_bytes())
    if a.phase=='check':check_source();print('qualified='+str(check_plan(p)).lower())
    else:a.output.write_text(json.dumps(audit(a.folder,p),sort_keys=True,indent=2,allow_nan=False)+'\n')
