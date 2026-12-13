"""Post-hoc native dev457 pre-cold format and token-loss decomposition.
No model execution, new candidate, restricted decoder, held access or admission.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
check=prior.check
ARMS=('a','b','a-control','b-control')
MODES=('original','aggregate-raw','renorm-mean-request')
PINS={'a':(16695661298,'7dff16629c5fe4d2b2e3d490e8221627a1a84d2796efee2f2f7101572ebb1235'),'b':(16695206723,'dc7eb1c02bbdafc0f5dae2ae3d8971606ace19945fe72fc7eb7fa8a435c5052d'),'a-control':(16694306727,'5cff10e9e3d90d27e0fe13201dff01c7af297be0eacd223c484898c91c73b1f7'),'b-control':(16694606910,'9c99d21980491a0ef2655260ce4adb81e367093e22d3a1d62335eb559189e294')}
AUDIT=16696372580
AUDIT_SHA='33f0c0661621354f49d04426bd0dfe7580f7e0b7d9268dd920486007544bc22a'
AUDIT_MEMBER='1e39fa353d8cf4dfb434da2d65ba451597014a5caf690b3be57b6935d5da79f8'
PLAN_SHA='855dfa43f5347dba19f481f6494a18b9dcc8879ed54a439e1e39e24805fed61b'
def metric(l,t,o):
    check(l.shape==(200064,) and np.isfinite(l).all() and t!=o and 0<=t<len(l) and 0<=o<len(l),'finite full vocabulary')
    l=l.astype(np.float64);a=int(l.argmax())
    return dict(rank=1+int(np.sum(l>l[t])),gap=float(l[t]-l.max()),margin=float(l[t]-l[o]),first=a==t,label=a in (t,o),ties=int(np.sum(l==l[t])),argmax=a)
def logp(l,t):
    check(l.shape==(200064,) and np.isfinite(l).all() and 0<=t<len(l),'finite full vocabulary')
    l=l.astype(np.float64);mx=l.max()
    return float(l[t]-mx-np.log(np.exp(l-mx).sum()))
def first_logits(a,key,g,eos):
    tokens=[]
    for i,stage in enumerate(('first','second')):
        k=key+'.'+stage+'.logits';check(k in a and a[k].shape==(1,200064) and np.isfinite(a[k]).all(),'actual native prefix logits')
        tokens.append(int(a[k][0].argmax()))
        if tokens[-1] in eos:break
    check(g['blocked_reason'] is None and tokens==g['tokens'] and bool(tokens[-1] in eos)==g['terminated'],'exact original greedy receipt')
    return a[key+'.first.logits'][0]
def summary(rows):
    check(len(rows)==32,'fixed complete template rows')
    return dict(total=len(rows),label_first=sum(x['actual']['label'] for x in rows),target_first=sum(x['actual']['first'] for x in rows),relative_correct=sum(x['actual']['margin']>0 for x in rows),relative_ties=sum(x['actual']['margin']==0 for x in rows),median_rank=float(np.median([x['actual']['rank'] for x in rows])),median_gap=float(np.median([x['actual']['gap'] for x in rows])),exact_sequences=sum(x['exact'] for x in rows))
def pairs(rows,arms):
    q={(x['arm'],x['row']):x for x in rows};keys=[x['row'] for x in rows if x['arm']==arms[0]]
    check(len(keys)==8 and len(set(keys))==8,'fixed matched identities')
    lr=[(q[arms[0],k],q[arms[1],k]) for k in keys]
    check(all(x['target']==y['opposite'] and x['opposite']==y['target'] for x,y in lr),'opposite semantic labels')
    return dict(total=8,strict_relative_pair=sum(x['actual']['margin']>0 and y['actual']['margin']>0 for x,y in lr),strict_relative_gain_pair=sum(x['margin_gain']>0 and y['margin_gain']>0 for x,y in lr),exact_pair=sum(x['exact'] and y['exact'] for x,y in lr))
def audit(folder):
    f=folder/f'github-actions-artifact-{AUDIT}.zip'
    with f.open('rb') as q:check(hashlib.file_digest(q,'sha256').hexdigest()==AUDIT_SHA,'exact independent audit ZIP')
    with zipfile.ZipFile(f) as z:
        check(z.namelist()==['audit.json'] and z.testzip() is None,'exact independent audit member');b=z.read('audit.json')
    check(prior.sha(b)==AUDIT_MEMBER,'exact audit hash');ind=json.loads(b)
    check(ind['scope']=='pre-cold' and ind['completed_worlds']==list(ARMS) and ind['totals']['raw_tensors']==7032 and ind['totals']['readouts']==256 and ind['totals']['teacher_ce_checks']==96 and ind['paired_aggregate'] is None and not ind['admission'],'exact independent pre-cold evidence')
    rows=[];receipts={};ce={}
    for arm in ARMS:
        i,d=PINS[arm];prior.PINS[i]=d;r,a,rr=prior.load(folder,i,True)
        check(rr==ind['receipts'][arm] and r['arm']==arm and r['qualification_plan_sha256']==PLAN_SHA and rr['tensor_count']==1758 and r['contract']=='dev457-native-causal-joint-comparison-v1' and not any(r[k] for k in ('held_model_read','validation_model_read','admission')) and r['training_steps']==0,'fixed original practice pre-cold')
        check(r['targets']=={'red':[1291,200020],'blue':[18789,200020]} and [m['mode'] for m in r['modes']]==list(MODES),'fixed modes and targets')
        receipts[arm]=rr;eos=r['source']['eos'];base={k:first_logits(a,'baseline.'+k,g,eos) for k,g in r['baseline'].items()};ce[arm]={}
        for m in r['modes']:
            mode=m['mode'];delta=[];per=[]
            check([v['row'] for v in m['rows']]==r['readout_ids'],'exact original readout cohort')
            for v in m['rows']:
                k=v['row'];t=v['semantic_target'][0];o=18789 if t==1291 else 1291;check(t in (1291,18789),'fixed label token')
                g=v['greedy'];ac=metric(first_logits(a,f'mode.{mode}.{k}',g,eos),t,o);bl=metric(base[k],t,o)
                exact=g['terminated'] and g['tokens']==v['semantic_target'];check(exact==v['semantic_exact'],'actual exact sequence')
                x=dict(arm=arm,mode=mode,row=k,template=int(k.split('-')[1]),scope=v['scope'],target=t,opposite=o,actual=ac,baseline=bl,margin_gain=ac['margin']-bl['margin'],exact=exact)
                if v['teacher'] is not None:
                    target=v['assigned_fit_target'];base_l=a[f'teacher.{k}.base.logits'];actual_l=a[f'mode.{mode}.teacher.{k}.actual.logits']
                    check(base_l.shape==actual_l.shape==(2,200064) and v['teacher']['target']==target,'fixed teacher token ABI')
                    parts=[logp(base_l[j],t)-logp(actual_l[j],t) for j,t in enumerate(target)]
                    per.append(parts);delta.append(v['teacher']['loss_delta']);x['float64_token_nll_delta']=parts
                rows.append(x)
            check(len(per)==4 and sum(delta)==m['actual_teacher_loss_delta']==ind['per_arm'][arm][mode]['teacher_loss_delta'],'exact saved native scalar receipt')
            parts=np.sum(per,axis=0);combined=float(parts.sum()/2)
            ce[arm][mode]=dict(first_token_nll_delta=float(parts[0]),eos_nll_delta=float(parts[1]),mean_over_two_tokens_sum=combined,native_teacher_loss_delta=sum(delta),float64_minus_native=combined-sum(delta))
        del a,base
    check(len(rows)==192 and len({(x['arm'],x['mode'],x['row']) for x in rows})==192,'complete original fitted cohort')
    out={}
    for mode in MODES:
        out[mode]={}
        for fam in (0,1):
            sel=[x for x in rows if x['mode']==mode and x['template']==fam]
            out[mode][str(fam)]=dict(all=summary(sel),semantic=pairs(sel,('a','b')),control=pairs(sel,('a-control','b-control')))
    return dict(contract='dev462-causal-native-logit-decomposition-v1',scope='post-hoc-fixed-practice-pre-cold-logits-only',receipts=receipts,independent_audit_sha256=AUDIT_MEMBER,templates=out,teacher_float64_diagnostic=ce,rows=rows,strict_cold_qualified=False,model_reexecution=False,restricted_decoder_executed=False,new_weights_saved=False,held_model_read=False,validation_model_read=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
