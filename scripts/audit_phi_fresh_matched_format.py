"""Independent saved native argmax and final cold audit for dev463.
No import of the producing probe, no model/tokenizer replay.
"""
import argparse, hashlib, json, re, struct, zipfile
from pathlib import Path
import numpy as np
import audit_phi_greedy_saved_arrays as prior
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev464-independent-fresh-format-audit.json'
CONTRACT='dev464-independent-fresh-format-audit-v1'
RUN=49169273234
HEAD='817c7a81b943aac83aa620b425a8e5b8589fc21a'
SOURCE_PATH='scripts/probe_phi_fresh_matched_format_baseline.py'
SOURCE_BLOB='9a07c58fb047627d37c1bc2c85a43160c44ba692'
AGG='3568201fd32729065231e751a7d6f7bf907e19975699c4c38d11280c3e3d54cb'
MODEL='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
COHORT='2f4f01e502b25fdc339e8fffffaf0360ad876b9e223fafb327741b4ecf52ed58'
INITIAL='e05f0f380f96d7fa6aa5caf0b0b0a096d8a8634a40badeb43070020a9d823044'
EOS=(200020,199999)
ARMS=('zero','explicit-a','explicit-b')
WORDS=(1291,18789)
IDS=tuple(f'practice-{f}-{i}' for f in range(3) for i in range(8))
check=prior.check
def check_plan(p):
    check(set(p)=={'contract','scope','source_blob','pre','final'} and p['contract']==CONTRACT
          and p['source_blob']==SOURCE_BLOB and p['scope'] in ('disabled','final'),'exact prospective scope')
    if p['scope']=='disabled':
        check(p['pre'] is p['final'] is None,'disabled without final evidence'); return False
    for k,n in (('pre','dev463-fresh-format-pre-cold'),('final','dev463-fresh-format-final')):
        v=p[k]
        check(isinstance(v,dict) and set(v)=={'run','head','id','name','bytes','sha256'}
              and v['run']==RUN and v['head']==HEAD and v['name']==n
              and type(v['id']) is int and v['id']>0 and type(v['bytes']) is int and 0<v['bytes']<512*1024**2
              and isinstance(v['sha256'],str) and re.fullmatch('[0-9a-f]{64}',v['sha256']) is not None,'exact original artifact identity')
    check(p['pre']['id']!=p['final']['id'],'distinct originals')
    return True
def check_source():
    v=(ROOT/SOURCE_PATH).read_bytes()
    check(hashlib.sha1(b'blob '+str(len(v)).encode()+b'\0'+v).hexdigest()==SOURCE_BLOB,'exact executed native source')
def valid_ids(x):
    return isinstance(x,list) and bool(x) and all(type(t) is int and 0<=t<200064 for t in x)
def greedy(arr,key,g,used):
    check(set(g)=={'prompt_tokens','prefixes','tokens','terminated'} and valid_ids(g['prompt_tokens'])
          and type(g['terminated']) is bool,'native receipt ABI')
    tokens=[]; prefixes=[]
    for j in range(2):
        k=key+f'.{j}.logits'; check(k in arr,'missing generated prefix')
        v=arr[k];check(v.shape==(1,200064) and np.isfinite(v).all(),'finite full vocabulary')
        used.add(k);prefixes.append(g['prompt_tokens']+tokens)
        tokens.append(int(v[0].argmax()))
        if tokens[-1] in EOS: break
    check(g['tokens']==tokens and g['prefixes']==prefixes and g['terminated']==(tokens[-1] in EOS),'exact argmax and generated prefix')
    return tokens
def independent_summary(rows,arr):
    check([r['id'] for r in rows]==list(IDS),'complete fixed practice grid')
    used=set(); seen=set(); results={}
    for f in range(3):
        s=dict(total=8,paired=0,a=0,b=0,zero_a=0,zero_b=0)
        for i in range(8):
            row=rows[f*8+i];check(set(row)=={'id','arms'} and set(row['arms'])==set(ARMS),'exact arm grid')
            out={}
            for arm in ARMS:
                g=row['arms'][arm];out[arm]=greedy(arr,row['id']+'.'+arm,g,used)
                p=tuple(g['prompt_tokens']);check(p not in seen,'distinct native prompt receipts');seen.add(p)
            a=[WORDS[i%2],EOS[0]];b=[WORDS[1-i%2],EOS[0]]
            ca=out['explicit-a']==a;cb=out['explicit-b']==b
            s['a']+=ca;s['b']+=cb;s['paired']+=ca and cb
            s['zero_a']+=out['zero']==a;s['zero_b']+=out['zero']==b
        results[str(f)]=s
    check(set(arr)==used,'all original native logits consumed; no extra inference rows')
    return dict(templates=results,positive_control_pass=all(v['paired']>=7 for v in results.values())),len(used)
def audit(folder,p):
    check_source();check(check_plan(p),'BLOCKED: exact completed pre/final pair required')
    outputs=[]
    for kind in ('pre','final'):
        pin=p[kind];f=folder/f"github-actions-artifact-{pin['id']}.zip"
        check(f.stat().st_size==pin['bytes'],'exact ZIP length')
        prior.PINS[pin['id']]=pin['sha256']
        with zipfile.ZipFile(f) as z:
            with z.open('raw.safetensors') as raw:
                n=struct.unpack('<Q',raw.read(8))[0];check(0<n<1024**2,'bounded raw header')
                h=json.loads(raw.read(n))
                check(all(v['dtype']=='BF16' and v['shape']==[1,200064] for v in h.values()),'actual native BF16 logit material')
        r,arr,receipt=prior.load(folder,pin['id'],kind=='pre')
        check(r['contract']=='dev463-fresh-matched-format-baseline-v1' and r['status']=='COMPLETED'
              and r['source']['state_sha256']==MODEL and r['source']['eos']==list(EOS)
              and r['predecessor_aggregate_sha256']==AGG and r['initial_state']==INITIAL
              and r['cohort_sha256']==COHORT
              and r['native_generations']==72 and r['training_steps']==r['retained_training_updates']==0
              and not any(r[k] for k in ('held_model_read','validation_model_read','semantic_gain_pass','admission')),
              'fixed source and practice-only diagnostic scope')
        s,n=independent_summary(r['rows'],arr);check(s==r['summary'] and n==receipt['tensor_count'],'independent exact result and tensor coverage')
        outputs.append((r,receipt,s,n));del arr
    pre,final=outputs
    check(pre[0]==final[0] and all(pre[1][k]==final[1][k] for k in ('report_sha256','raw_sha256','tensor_count')),'exact original pre/final bytes')
    return dict(contract=CONTRACT,scope='final',pre=pre[1],final=final[1],cohort_sha256=final[0]['cohort_sha256'],
                summary=final[2],native_generations=72,raw_logits=final[3],strict_same_host_cold=True,
                model_reexecution=False,tokenizer_reexecution=False,zero_residual_receipt_only=True,
                held_model_read=False,training_steps=0,admission=False)
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',required=True,choices=('check','audit'))
    q.add_argument('--folder',type=Path);q.add_argument('--output',type=Path);a=q.parse_args();p=json.loads(PLAN.read_bytes())
    if a.phase=='check':check_source();print('qualified='+str(check_plan(p)).lower())
    else:a.output.write_text(json.dumps(audit(a.folder,p),sort_keys=True,indent=2,allow_nan=False)+'\n')
