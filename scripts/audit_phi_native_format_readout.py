"""Independent post-hoc full-vocabulary decomposition of final dev453 logits.
Fixed practice cohort, no inference, restricted decoder, new weights or admission.
"""
import argparse,json,hashlib,zipfile
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
ID=16693381671
ZIP_SHA='ca182dc0fdd8c7027a78163b3eccc794f48d4b0b9e739a232c96daafe37dac25'
AUDIT=16693466598
AUDIT_SHA='ca8fdb727ea43f4693861d353397c24ffe6c8a9a46c7f4f31dbb58a595997274'
AUDIT_MEMBER='e4d452088aec7d74a85c5c3dff2e86eac7b3df992900c75531576b2f716b0449'
ARMS=('a','b','a-control','b-control')
ROWS=tuple(f'practice-{f}-{i}' for f in (0,1) for i in range(8))
check=prior.check
def metric(l,target,opposite):
    check(l.shape==(200064,) and np.isfinite(l).all() and target!=opposite and 0<=target<len(l) and 0<=opposite<len(l),'full finite vocabulary')
    l=l.astype(np.float64);top=float(l.max());t=float(l[target]);o=float(l[opposite])
    return dict(target=target,opposite=opposite,argmax=int(l.argmax()),target_rank=1+int(np.count_nonzero(l>t)),target_ties=int(np.count_nonzero(l==t)),top_ties=int(np.count_nonzero(l==top)),target_gap=t-top,label_margin=t-o,label_first=int(l.argmax()) in (target,opposite),target_first=int(l.argmax())==target)
def readout(a,key,g,eos):
    tokens=[];prefixes=[]
    for i,stage in enumerate(('first','second')):
        k=key+'.'+stage+'.logits'
        check(k in a and a[k].shape==(1,200064) and np.isfinite(a[k]).all(),'actual generated prefix logits')
        tokens.append(int(a[k][0].argmax()))
        if tokens[-1] in eos:break
    check(g['blocked_reason'] is None and tokens==g['tokens'] and bool(tokens[-1] in eos)==g['terminated'],'exact greedy receipt')
    return a[key+'.first.logits'][0]
def summary(rows):
    check(bool(rows),'nonempty fixed scope')
    out=dict(total=len(rows),label_first=sum(x['actual']['label_first'] for x in rows),target_first=sum(x['actual']['target_first'] for x in rows),strict_relative_correct=sum(x['actual']['label_margin']>0 for x in rows),relative_ties=sum(x['actual']['label_margin']==0 for x in rows),competition_rank_one=sum(x['actual']['target_rank']==1 for x in rows),target_rank_one_not_argmax=sum(x['actual']['target_rank']==1 and not x['actual']['target_first'] for x in rows),exact_sequence=sum(x['exact_sequence'] for x in rows))
    for k in ('target_rank','target_gap','label_margin'):
        for label in ('actual','baseline'):
            values=[x[label][k] for x in rows];out[label+'_'+k]=dict(min=float(np.min(values)),median=float(np.median(values)),max=float(np.max(values)))
    for k in ('target_gap_gain','label_margin_gain'):
        values=[x[k] for x in rows];out[k]=dict(min=float(np.min(values)),median=float(np.median(values)),max=float(np.max(values)))
    return out
def paired(rows):
    q={(x['arm'],x['row']):x for x in rows}
    keys=[k for k in ROWS if ('a',k) in q];check(len(q)==4*len(keys) and bool(keys),'complete matched worlds')
    out={}
    for name,pair in (('semantic',('a','b')),('control',('a-control','b-control'))):
        x=[(q[pair[0],k],q[pair[1],k]) for k in keys]
        check(all(a['actual']['target']==b['actual']['opposite'] and b['actual']['target']==a['actual']['opposite'] for a,b in x),'opposite fixed labels')
        out[name]=dict(total=len(x),strict_relative_pair=sum(a['actual']['label_margin']>0 and b['actual']['label_margin']>0 for a,b in x),strict_relative_gain_pair=sum(a['label_margin_gain']>0 and b['label_margin_gain']>0 for a,b in x),absolute_first_pair=sum(a['actual']['target_first'] and b['actual']['target_first'] for a,b in x),exact_sequence_pair=sum(a['exact_sequence'] and b['exact_sequence'] for a,b in x),mean_pair_margin=float(np.mean([a['actual']['label_margin']+b['actual']['label_margin'] for a,b in x])))
    return out
def audit(folder):
    prior.PINS[ID]=ZIP_SHA;r,a,receipt=prior.load(folder,ID,False)
    p=folder/f'github-actions-artifact-{AUDIT}.zip'
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==AUDIT_SHA,'exact final independent audit ZIP')
    with zipfile.ZipFile(p) as z:
        check(z.namelist()==['audit.json'] and z.testzip() is None,'exact audit member');b=z.read('audit.json')
    check(prior.sha(b)==AUDIT_MEMBER,'exact audit member hash');ind=json.loads(b)
    check(ind['scope']=='final' and ind['final']==receipt and ind['counts']['readouts']==144 and ind['raw_tensors']==2594 and not ind['admission'],'exact independent final audit')
    check(r['contract']=='dev453-native-cap-aware-readout-v1' and r['status']=='COMPLETED' and r['transient_fit_count']==r['training_steps']==r['retained_training_updates']==0 and not any(r[k] for k in ('held_model_read','validation_model_read','admission')) and set(r['readout_ids'])==set(ROWS) and len(r['readout_ids'])==16 and [x['arm'] for x in r['arms']]==list(ARMS),'fixed original practice scope')
    eos=r['source']['eos'];red,blue=r['targets']['red'],r['targets']['blue']
    check(red==[1291,200020] and blue==[18789,200020] and 200020 in eos,'exact two label tokens')
    baseline={k:readout(a,'baseline.'+k,r['baseline'][k],eos) for k in ROWS}
    rows=[]
    for arm in r['arms']:
        name=arm['arm'];check([x['row'] for x in arm['rows']]==r['readout_ids'],'exact full readout cohort')
        for v in arm['rows']:
            k=v['row'];g=v['controls']['repaired'];t=v['semantic_target'];check(t in (red,blue),'exact original semantic label')
            target,opp=t[0],(blue if t==red else red)[0]
            m=metric(readout(a,'fit.'+name+'.repaired.'+k,g,eos),target,opp);b=metric(baseline[k],target,opp)
            exact=g['tokens']==t and g['terminated'];check(exact==v['semantic_exact']['repaired'],'exact native semantic receipt')
            rows.append(dict(arm=name,row=k,template=int(k.split('-')[1]),scope=v['scope'],actual=m,baseline=b,target_gap_gain=m['target_gap']-b['target_gap'],label_margin_gain=m['label_margin']-b['label_margin'],exact_sequence=exact))
    check(len(rows)==64 and len({(x['arm'],x['row']) for x in rows})==64,'complete corrected readouts')
    scopes={}
    for fam in (0,1):
        sel=[x for x in rows if x['template']==fam]
        scopes[str(fam)]=dict(all=summary(sel),paired=paired(sel),arms={arm:summary([x for x in sel if x['arm']==arm]) for arm in ARMS})
    return dict(contract='dev461-native-format-readout-decomposition-v1',scope='post-hoc-fixed-practice-final-native-logits-only',native=receipt,independent_audit_sha256=AUDIT_MEMBER,templates=scopes,rows=rows,model_reexecution=False,tokenizer_reexecution=False,restricted_decoder_executed=False,new_greedy_outcomes=False,held_model_read=False,validation_model_read=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder),sort_keys=True,indent=2,allow_nan=False)+'\n')
