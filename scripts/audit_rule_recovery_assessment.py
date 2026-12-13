"""Independent dev343 staged recovery assessment/aggregate auditor.
Reuse the independent training receipt parser, not the recovery execution.
No model/tokenizer replay, no automatic qualification.
"""
import argparse,json,re
from pathlib import Path
import audit_rule_recovery as training

ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev343-assessment-independent-pins.json'
CONTRACT='dev343-independent-staged-assessment-audit-v1'
RUN=training.RUN;HEAD=training.HEAD
ORIGINAL=dict(name='original-canceled-partial',run=49030866560,id=16652921839,bytes=5878554,sha256='19a1f298a9e3b15d92a7ea38d3125abb0db75ae5381ebc31ec00ede6f6408290')
check=training.check;sha=training.sha
ALL_ARMS=('base','zero',*training.ARMS)
def names(scope):
    if scope=='disabled':return []
    out=[ORIGINAL['name']]+[f'dev343-arm-{prefix}{a}' for a in training.ARMS for prefix in ('pre-','')]+['dev343-material-manifest']
    out += [f'dev343-validation-{phase}-{i}' for i in range(10) for phase in ('pre','final')]+['dev343-preheld']
    if scope=='final':
        out += [f'dev343-held-{phase}-{i}' for i in range(14) for phase in ('pre','final')]+['dev343-staged-recovery-aggregate']
    return out
def check_plan(p):
    check(set(p)=={'contract','scope','run','head','artifacts'} and p['contract']==CONTRACT and p['scope'] in ('disabled','validation','final') and p['run']==RUN and p['head']==HEAD,'fixed staged audit plan')
    check(isinstance(p['artifacts'],list),'artifact list')
    wanted=names(p['scope']);pins={v['name']:v for v in p['artifacts']}
    check(len(wanted)==len(pins)==len(p['artifacts']) and set(pins)==set(wanted) and len({v['id'] for v in pins.values()})==len(pins),'exact required original set')
    if not wanted:return False
    check(pins[ORIGINAL['name']]==ORIGINAL,'immutable canceled partial')
    for k in wanted[1:]:
        v=pins[k];check(set(v)==set(ORIGINAL) and v['run']==RUN and type(v['id']) is int and v['id']>0 and type(v['bytes']) is int and v['bytes']>0 and training.digest(v['sha256']),'exact recovery artifact pin')
    return True
def summarize(rows,base):
    s=dict(rule=0,text=0,text_retained=0,zero_exact=True,families={})
    if base:s['explicit_paired']=0
    else:s.update(paired=0,control_paired=0,base_paired=0)
    for r in rows:
        a=r['arms'];s['zero_exact'] &= a['base']==a['zero']
        if r['kind']=='text':
            s['text']+=1
            s['text_retained']+=int(all(training.correct(a[k],r['labels']['a']) for k in (('base',) if base else ('base','a','b'))))
            continue
        if base:
            ok=int(all(training.correct(a['explicit-'+w],r['labels'][w]) for w in ('a','b')));s['explicit_paired']+=ok
        else:
            ok=int(all(training.correct(a[w],r['labels'][w]) for w in ('a','b')));s['paired']+=ok
            s['control_paired']+=int(all(training.correct(a[w+'-control'],r['labels'][w]) for w in ('a','b')))
            s['base_paired']+=int(all(training.correct(a['base'],r['labels'][w]) for w in ('a','b')))
        s['rule']+=1;f=s['families'].setdefault(str(r['family']),[0,0]);f[0]+=ok;f[1]+=1
    return s
def gate(s,base):
    common=s['zero_exact'] and s['rule']>0 and s['text']>0 and s['text']==s['text_retained'] and all(4*a>=3*b for a,b in s['families'].values())
    if base:return common and 8*s['explicit_paired']>=7*s['rule']
    return common and 8*s['paired']>=7*s['rule'] and 4*(s['paired']-s['control_paired'])>=s['rule']
def assess(saved,wanted,source,base,prompts):
    rows=saved['rows'];check(len(rows)==len(wanted),'fixed row count')
    count=0
    for r,w in zip(rows,wanted,strict=True):
        check({k:v for k,v in r.items() if k!='arms'}==w,'exact independent cohort row')
        a=r['arms'];arms=({'base','zero'}|({'explicit-a','explicit-b'} if w['kind']=='rule' else set())) if base else set(ALL_ARMS)
        check(set(a)==arms,'complete original arms')
        for k,o in a.items():
            training.generation(o,source);count+=1
            prompt=(w['id'],k if k.startswith('explicit-') else 'implicit')
            check(prompts.setdefault(prompt,o['input_tokens'])==o['input_tokens'],'same saved input token binding')
    check(saved['summary']==summarize(rows,base),'independent summary exact')
    return count
def load_manifest(files,source):
    f=files['dev343-material-manifest'];check(set(f)=={'manifest.json'},'exact manifest member')
    manifest=json.loads(f['manifest.json']);receipts={}
    for arm in training.ARMS:
        path='dev343-arm-'+arm;z=files[path];r=json.loads(z['report.json'])
        receipts[arm]=dict(report_sha256=sha(z['report.json']),cold_sha256=sha(z['cold.json']),material_sha256=sha(z['material.safetensors']),initial_state=r['initial_state'],final_state=r['final_state'],profile=r['profile'],training_steps=48)
    matched=len({json.dumps({k:v for k,v in x['profile'].items() if k!='runner'},sort_keys=True) for x in receipts.values()})==1
    expected=dict(contract=training.CONTRACT,cohort=training.COHORT,source=source,arms=receipts,training_steps=192,matched_training_profile=matched,single_host_training=False,admission=False)
    check(manifest==expected,'independently reconstructed all-arm manifest')
    return manifest,sha(f['manifest.json'])
def collect(files,split,source,msha,pre,prompts):
    expected=training.cohort(split);n=len(expected)//2;rows=[];brows=[];receipts=[];counts=dict(generations=0,baseline_generations=0,baseline_arm_repeat_equal=0,baseline_arm_repeat_total=0)
    for i in range(n):
        prefix=f'dev343-{split}';q=files[f'{prefix}-pre-{i}'];f=files[f'{prefix}-final-{i}']
        check(set(q)=={'attempt.json','report.json'} and set(f)==set(q)|{'cold.json'} and all(q[k]==f[k] for k in q),'strict original pre/final members')
        r=json.loads(f['report.json']);a=json.loads(f['attempt.json']);wanted=expected[i*2:i*2+2]
        check(a=={k:v for k,v in r.items() if k not in ('status','result','baseline')} and r['status']=='COMPLETED' and r['contract']==training.CONTRACT and r['cohort']==training.COHORT and r['source']==source and r['split']==split and r['shard']==i and r['row_ids']==[w['id'] for w in wanted] and r['manifest_sha256']==msha and r['preheld_sha256']==pre and r['training_steps']==0 and not r['admission'] and r['profile']['threads']==2,'fixed shard receipt')
        check(json.loads(f['cold.json'])==dict(cold_exact=True,report_sha256=sha(f['report.json']),actual=r),'strict per-shard cold')
        v=r['result'];counts['generations']+=assess(v,wanted,source,False,prompts);rows.extend(v['rows'])
        if split=='held':
            b=r['baseline'];counts['baseline_generations']+=assess(b,wanted,source,True,prompts);brows.extend(b['rows'])
            for vr,br in zip(v['rows'],b['rows'],strict=True):
                counts['baseline_arm_repeat_equal']+=sum(vr['arms'][k]==br['arms'][k] for k in ('base','zero'));counts['baseline_arm_repeat_total']+=2
        else:check(r['baseline'] is None,'no additional validation baseline')
        receipts.append(dict(shard=i,row_ids=r['row_ids'],report_sha256=sha(f['report.json']),cold_sha256=sha(f['cold.json']),profile=r['profile']))
    check([r['id'] for r in rows]==[w['id'] for w in expected],'complete original row order')
    result=dict(rows=rows,summary=summarize(rows,False));b=dict(rows=brows,summary=summarize(brows,True)) if split=='held' else None
    return result,b,receipts,counts
def audit(folder,p):
    check(check_plan(p),'BLOCKED: exact original evidence required')
    pins={v['name']:v for v in p['artifacts']};files={k:training.read_zip(folder,pins[k]) for k in names(p['scope'])}
    # Reuse the independent all-arm audit against original bytes, not its prior report.
    train_names=[ORIGINAL['name']]+[f'dev343-arm-{prefix}{a}' for a in training.ARMS for prefix in ('pre-','')]
    tp=dict(run=RUN,head=HEAD,scope='all-arms',arms=list(training.ARMS),artifacts=[pins[k] for k in train_names])
    ta=training.audit(folder,tp);check(ta['all_four_arms_audited'] and ta['training_steps']==192 and ta['saved_checkpoint_tensors']==112,'all four complete original training arms independently audited')
    source=ta['arms'][0]['source'];manifest,msha=load_manifest(files,source)
    prompts={};v,_,vr,vc=collect(files,'validation',source,msha,None,prompts)
    f=files['dev343-preheld'];check(set(f)=={'preheld.json'},'exact preheld member')
    pre=sha(f['preheld.json']);pr=json.loads(f['preheld.json']);vg=gate(v['summary'],False)
    check(pr==dict(contract=training.CONTRACT,cohort=training.COHORT,source=source,manifest_sha256=msha,validation=v,gate=vg,shards=vr,training_steps=192,admission=False),'exact validation aggregate and original gate arithmetic')
    result=dict(contract=CONTRACT,scope=p['scope'],run=RUN,head=HEAD,cohort=training.COHORT,manifest_sha256=msha,preheld_sha256=pre,training_audit=ta,validation_summary=v['summary'],validation_gate=vg,validation_counts=vc,validation_rows=len(v['rows']),held_summary=None,held_baseline_summary=None,held_counts=None,held_rows=0,original_gate_arithmetic=None,per_shard_same_host_cold_exact=True,single_host_study=False,model_reexecution=False,tokenizer_reexecution=False,gradient_reexecution=False,admission=False,dev337_gate_waiver=False)
    if p['scope']=='final':
        h,b,hr,hc=collect(files,'held',source,msha,pre,prompts);joint=gate(b['summary'],True) and vg and gate(h['summary'],False)
        z=files['dev343-staged-recovery-aggregate'];check(set(z)=={'preheld.json','report.json'} and z['preheld.json']==f['preheld.json'],'exact final preheld copy')
        rr=json.loads(z['report.json'])
        check(rr==dict(contract=training.CONTRACT,status='COMPLETED',canceled_run=49030866560,original_run_status='cancelled',cohort=training.COHORT,source=source,manifest_sha256=msha,preheld_sha256=pre,material=manifest,validation=v,validation_shards=vr,held=h,held_baseline=b,held_shards=hr,original_gate_arithmetic=joint,per_shard_same_host_cold_exact=True,single_host_study=False,training_steps=192,admission=False,dev337_gate_waiver=False),'exact complete original recovery aggregate')
        result.update(held_summary=h['summary'],held_baseline_summary=b['summary'],held_counts=hc,held_rows=len(h['rows']),original_gate_arithmetic=joint)
    result['artifacts']={k:{m:sha(v) for m,v in sorted(f.items())} for k,f in sorted(files.items())};return result
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','audit'));q.add_argument('--folder',type=Path);q.add_argument('--output',type=Path);a=q.parse_args();p=json.loads(PLAN.read_bytes())
    if a.phase=='check':print('qualified='+str(check_plan(p)).lower())
    else:a.output.write_text(json.dumps(audit(a.folder,p),sort_keys=True,indent=2,allow_nan=False)+'\n')
