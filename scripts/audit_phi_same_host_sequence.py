"""Independent dev446 saved-array audit, explicit pre-cold/final modes."""
import argparse,json,math
from pathlib import Path
import numpy as np
import torch
import audit_phi_greedy_saved_arrays as prior
check=prior.check;eq=prior.eq;norm=prior.norm;cap=prior.cap;close=prior.close
PRE=16677924820
PRE_SHA='c269c613a7953f525392d202c93b80bac66b4792a52454641bc2033429fd6349'
OBJECTIVES=('complete-ce','eos-ce','balanced-token-direction')
ARMS=('descent','ascent','rolled')
FRACTIONS=(.25,.5,.75)
CAPTURE=('native','delta','original','actual','source','logits')

def prefix_equal(a,tag,n,short):
    return all(eq(a[tag+'.base.'+k][:,:n],a[short+'.'+k][:,:n]) for k in ('native','actual','source'))
def cast(h,d):return np.where(d==0,h,prior.bf(h+d))
def first_second(a,key):
    return [int(a[key+'.greedy.'+i+'.logits'][0].argmax()) for i in ('first','second') if key+'.greedy.'+i+'.logits' in a]
def direct_check(a,tag,key,q,t,eos,n,g):
    first=key+'.greedy.first';second=key+'.greedy.second';tokens=first_second(a,key);reason=None
    if not prefix_equal(a,tag,n,tag+'.prefix_base'):
        reason='prefix-boundary-mismatch';check(not tokens,'direct prefix blocked')
    elif not cap(a[tag+'.prefix_base.native'],q[:,:n]):
        reason='prefix-cap';check(not tokens,'direct prefix cap blocked')
    else:
        check(first+'.realized' in a and eq(a[first+'.realized'],q[:,:n]) and len(tokens)>=1,'direct first realization')
        if tokens[0] not in eos:
            fresh=second+'.baseline';check(all(fresh+'.'+k in a for k in ('native','delta','actual','source','logits')),'actual generated-prefix baseline')
            if not prefix_equal(a,tag,n,fresh):reason='generated-prefix-boundary-mismatch';check(len(tokens)==1,'generated prefix blocked')
            else:
                z=a[fresh+'.actual'].copy();z[:,:n]=q[:,:n]
                if not cap(a[fresh+'.native'],z):reason='generated-prefix-cap';check(len(tokens)==1,'generated prefix cap blocked')
                else:check(len(tokens)==2 and eq(a[second+'.realized'],z),'direct generated prefix realization')
        else:check(len(tokens)==1,'direct EOS stops')
    check(g['blocked_reason']==reason,'direct reason')
    prior.greedy(a,key,g,t,eos)
    return tokens

def fitted_check(a,tag,key,t,eos,g,fullcap,prefixcap):
    tokens=first_second(a,key);reason=None
    if not prefixcap:reason='first-cap';check(not tokens,'fit prefix cap blocked')
    else:
        check(len(tokens)>=1,'fit first readout')
        if tokens[0]!=t[0]:reason='wrong-first-token';check(len(tokens)==1,'wrong first stops')
        elif not fullcap:reason='second-cap';check(len(tokens)==1,'second cap blocked')
        else:check(len(tokens)==2 and eq(a[key+'.greedy.second.logits'][0],a[key+'.fitted.logits'][1]),'exact second-prefix parity')
    check(g['blocked_reason']==reason,'fit reason');prior.greedy(a,key,g,t,eos)
    return tokens

def audit(folder,final=None,final_sha=None):
    torch.set_num_threads(2);torch.set_num_interop_threads(1)
    check(torch.__version__=='2.10.0+cpu' and torch.backends.cpu.get_cpu_capability()=='AVX2','CE profile')
    prior.PINS[PRE]=PRE_SHA;r,a,p=prior.load(folder,PRE,True);cold=None
    if final is not None:
        check(isinstance(final_sha,str) and len(final_sha)==64,'final digest required');prior.PINS[final]=final_sha
        rr,aa,cold=prior.load(folder,final);check(rr==r and cold['report_sha256']==p['report_sha256'] and cold['raw_sha256']==p['raw_sha256'],'exact pre/final report/raw/cold');del aa,rr
    hist,orig,hp=prior.load(folder,16672077962);feat,fa,fp=prior.load(folder,16640259285)
    check(r['contract']=='dev446-same-host-sequence-fit-v1' and r['source']==hist['source']==feat['source'] and r['ridge_relative']==.001 and r['training_steps']==r['retained_training_updates']==0 and r['all_transient_states_discarded'] and r['paired_same_host_direct'] and r['current_feature_repeat_required'] and not any(r[k] for k in ('historical_feature_exact_required','held_model_read','validation_model_read','semantic_gain_pass','admission','historical_cause_proven')),'scope')
    counts=dict(ce=0,ridge=0,cast=0,greedy=0,repeat=0,cap=0);results=[]
    for c,oc,fc in zip(r['cases'],hist['cases'],feat['cases'],strict=True):
        tag=f"step{c['step']}";t=c['target_tokens'];n=len(c['prompt_tokens']);rival=c['fixed_rival'];eos=r['source']['eos']
        check(all(c[k]==oc[k] for k in ('step','row','incoming_state','prompt_tokens','target_tokens','fixed_rival')) and c['incoming_state']==fc['incoming_state'],'fixed original case')
        checks={k:eq(a[tag+'.base.'+k],orig[tag+'.base.'+k]) for k in ('native','delta','actual','source','logits')}
        H=a[tag+'.features'][0].astype(np.float64);w=a[tag+'.original_output_weight'];checks.update(feature_exact=eq(a[tag+'.features'],fa[tag+'.positive.features']),weight_exact=eq(w,fa[tag+'.original_output_weight']))
        check(checks==c['historical_comparison'],'historical comparisons')
        full=all(eq(a[tag+'.base.'+k],a[tag+'.base_repeat.'+k]) for k in CAPTURE) and eq(a[tag+'.features'],a[tag+'.features_repeat'])
        prefix=all(eq(a[tag+'.prefix_base.'+k],a[tag+'.prefix_repeat.'+k]) for k in CAPTURE) and eq(a[tag+'.prefix_features'],a[tag+'.prefix_features_repeat'])
        check(full==c['full_repeat_exact'] and prefix==c['prefix_repeat_exact'],'exact repeated arrays');counts['repeat']+=14
        base=a[tag+'.base.logits'];prior.metrics(base,t,rival,c['baseline']);check(prior.ce(base,t)==c['baseline_loss'],'exact base CE');counts['ce']+=1
        eligible=all(checks[k] for k in ('native','actual','source','logits','weight_exact')) and full and prefix and c['baseline_loss']==oc['baseline_loss'];check(eligible==c['eligible'],'local gate')
        expected=[(o,arm,f) for o in OBJECTIVES for arm in ARMS for f in FRACTIONS] if eligible else []
        check([(x['objective'],x['arm'],x['fraction']) for x in c['rows']]==expected,'complete fixed grid or blocked')
        h,y,d=a[tag+'.base.native'],a[tag+'.base.actual'],a[tag+'.base.delta'];p_h=a[tag+'.prefix_base.native'];rows=[];gram=H@H.T;ridge=.001*float(np.diag(gram).mean())
        for rec,x in zip(oc['rows'] if eligible else [],c['rows'],strict=True):
            obj,arm,f=x['objective'],x['arm'],x['fraction'];k=f'{tag}.{obj}.{arm}.{int(100*f)}';q=orig[k+'.candidate'];check(x['original_direct_measurement']==rec['measurement'] and eq(a[k+'.direct.realized'],q) and cap(h,q),'original feasible direct target');counts['cap']+=1
            dm=x['same_host_direct_measurement'];l=a[k+'.direct.logits'];prior.metrics(l,t,rival,dm);loss=prior.ce(l,t);check(loss==dm['complete_continuation_loss'] and loss-c['baseline_loss']==dm['loss_delta'],'direct CE');counts['ce']+=1
            dt=direct_check(a,tag,k+'.direct',q,t,eos,n,dm['greedy']);counts['greedy']+=1
            update=a[k+'.weight_displacement'];fitted=a[k+'.fitted_output_weight'];goal=np.where(q[0]!=y[0],q[0].astype(np.float64)-h[0],d[0].astype(np.float64));check(eq(goal.astype(np.float32),a[k+'.requested_goal']) and eq(w+update,fitted),'exact ridge goal and FP32 fitted weight');expect=(H.T@np.linalg.solve(gram+ridge*np.eye(len(H)),goal-H@w.astype(np.float64).T)).T.astype(np.float32);rel=norm(expect-update)/norm(update);check(rel<1e-6 and close(ridge,x['reachability']['ridge']),'independent ridge numerical consistency');counts['ridge']+=1
            z=a[k+'.fitted.realized'];pz=a[k+'.prefix.realized'];check(eq(cast(h,a[k+'.fitted.delta']),z) and eq(cast(p_h,a[k+'.prefix.delta']),pz),'exact BF16 realization both shapes');counts['cast']+=2
            fullcap=cap(h,z);prefixcap=cap(p_h,pz);check(fullcap==x['reachability']['cap_pass'],'fit full cap receipt');counts['cap']+=2
            disp=z.astype(np.float64)-y;want=q.astype(np.float64)-y;mask=want!=0;rec=x['reachability'];rn=norm(disp);vals=dict(relative_full_error=norm(disp-want)/norm(want),cosine=float((disp*want).sum())/(rn*norm(want)) if rn else None,selected_direction_fraction=float(np.mean(np.sign(disp[mask])==np.sign(want[mask]))),selected_exact_fraction=float(np.mean(disp[mask]==want[mask])),nonprompt_changed=int(np.count_nonzero(disp[:,n:])),weight_change_l2=norm(fitted.astype(np.float64)-w))
            for kk,vv in vals.items():check(rec[kk] is None if vv is None else close(vv,rec[kk]),'reachability '+kk)
            if fullcap:
                m=x['measurement'];l=a[k+'.fitted.logits'];prior.metrics(l,t,rival,m);loss=prior.ce(l,t);check(loss==m['complete_continuation_loss'] and loss-c['baseline_loss']==m['loss_delta'],'fit CE');counts['ce']+=1
            else:check(x['measurement'] is None and k+'.fitted.logits' not in a,'full cap blocked')
            ft=fitted_check(a,tag,k,t,eos,x['greedy'],fullcap,prefixcap);counts['greedy']+=1
            rows.append(dict(objective=obj,arm=arm,fraction=f,direct=dt,fit=ft,direct_exact=dm['greedy']['exact_target'],fit_exact=x['greedy']['exact_target'],direct_reason=dm['greedy']['blocked_reason'],fit_reason=x['greedy']['blocked_reason'],ridge_exact=eq(expect,update),ridge_relative_error=rel,relative_full_error=rec['relative_full_error']))
        results.append(dict(step=c['step'],eligible=eligible,full_repeat=full,prefix_repeat=prefix,historical=checks,rows=rows))
    check(r['transient_fit_count']==sum(len(c['rows']) for c in results) and r['complete_fixed_grid']==all(len(c['rows'])==27 for c in results),'scope receipts')
    return dict(contract='dev446-independent-same-host-saved-array-audit-v1',scope='final' if cold else 'pre-cold',pre=p,final=cold,sequence=hp,feature=fp,counts=counts,cases=results,model_reexecution=False,tokenizer_reexecution=False,full_adapter_state_reconstruction=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--final',type=int);p.add_argument('--final-sha');a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder,a.final,a.final_sha),sort_keys=True,indent=2,allow_nan=False)+'\n')
