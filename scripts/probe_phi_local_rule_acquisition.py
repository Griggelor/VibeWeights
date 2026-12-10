"""Dev343: independent bounded operational-rule acquisition, not dev337 or fact retrieval."""
import argparse
import hashlib
import json
import random
import re
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate, model_hash, normalize, sha_file, dump, read, require
from probe_phi_local_fact_acquisition import verify_transport, encode, model_args

SEED=343
WIDTH=64
CAP=.125
LR=.01
CLIP=1.
EPOCHS=2
BUDGET=16
OP='Felnor'
WORDS=('cedar','maple')
PINS={'report.json':'c6299b0cbd2e5af8f0567cf12658755e62f080f6518ef4a02c6d46a56b8b7de9',
      'preheld.json':'c33a0085d05696057d48a690d67d97a08270d76516d91f1f7c98b0a4a63eba92',
      'cold.json':'516211e92e8683d0dca6d295c039949416ca1636bb4432df68360089b72d76a3',
      'field_metrics.safetensors':'c3fdae9dd07020e38c289bc5d51dc8c52c97daf51f4625efa375471b4948c246'}
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
NUMBERS={'practice':(2,7,10,15,18,23,26,31,34,39,42,47),
         'validation':(4,9,12,17,28,33,44,49),
         'held':(6,11,20,25,30,35,48,53,60,67,84,91)}
TEMPLATES={
 'practice':('Apply the invented operation Felnor to {n}. Return only the result word.',
             'Input {n} for Felnor. Give just its result word.'),
 'validation':('What word does Felnor assign to integer {n}? Reply with the word only.',
               'Evaluate Felnor({n}); output only the result word.'),
 'held':('For the operation named Felnor, state the single output word for {n}.',
         'Run Felnor with input {n}. Respond using only the result word.')}
TEXT={'validation':(('Return the word glacier.','glacier'),('Write only the word compass.','compass'),
                    ('What is 2 plus 3? Return only the numeral.','5'),('What is 6 minus 2? Return only the numeral.','4')),
      'held':(('Output the word harbor.','harbor'),('Say only the word meadow.','meadow'),
              ('What is 3 plus 4? Return only the numeral.','7'),('What is 9 minus 3? Return only the numeral.','6'))}
ARMS=('base','zero','a','b','a-control','b-control')
TRAIN_ARMS=ARMS[2:]
# Half the even and half the odd inputs have their labels reversed.
# Both nuisance worlds remain balanced and consistent across paraphrases.
SWAP=tuple(NUMBERS['practice'][i] for i in (0,1,4,5,8,9))
COHORT=hashlib.sha256(json.dumps([NUMBERS,TEMPLATES,TEXT,OP,WORDS,SWAP,ARMS,SEED,WIDTH,
    CAP,LR,CLIP,EPOCHS,BUDGET,PINS],sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    for f,t in enumerate(TEMPLATES[split]):
        for n in NUMBERS[split]:
            labels={w:WORDS[(n%2)^int(w=='b')] for w in ('a','b')}
            controls={w:WORDS[(n%2)^int(w=='b')^int(n in SWAP)] for w in ('a','b')}
            rows.append(dict(id=f'{split}-{f}-{n}',family=f,kind='rule',number=n,prompt=t.format(n=n),
                             labels=labels,controls=controls))
    for i,(prompt,word) in enumerate(TEXT.get(split,())):
        rows.append(dict(id=f'{split}-text-{i}',family=None,kind='text',number=None,prompt=prompt,
                         labels={'a':word,'b':word},controls={'a':word,'b':word}))
    return rows


def explicit(row,world):
    even,odd=WORDS if world=='a' else WORDS[::-1]
    return (f'The invented operation {OP} returns {even} for every even integer and {odd} for every odd integer. '
            +row['prompt'])


def preflight():
    parts={s:cohort(s) for s in NUMBERS}
    require({s:len(r) for s,r in parts.items()}=={'practice':24,'validation':20,'held':28},'cohort count')
    allnum=[n for nums in NUMBERS.values() for n in nums]
    require(len(allnum)==len(set(allnum)),'number overlap')
    prompts=[r['prompt'] for rs in parts.values() for r in rs]
    require(len(prompts)==len(set(prompts)),'prompt overlap')
    for split,rows in parts.items():
        for row in rows:
            if row['kind']=='rule':
                require(all(not re.search(r'\b'+w+r'\b',row['prompt'],re.I) for w in WORDS),'answer leak')
                require(row['labels']['a']!=row['labels']['b'],'opposite rule worlds')
                require(row['controls']['a']!=row['controls']['b'],'opposite control worlds')
        for f in range(2):
            rr=[r for r in rows if r['family']==f]
            require(len(rr)==len(NUMBERS[split]),'family count')
            for key in ('labels','controls'):
                require(all(sum(r[key][w]==v for r in rr)==len(rr)//2 for w in ('a','b') for v in WORDS),
                        'balanced outputs')
    require(len(SWAP)==len(NUMBERS['practice'])//2 and sum(n%2 for n in SWAP)==3,'shuffle balance')
    return parts


def dependency(prior,transport):
    for name,pin in PINS.items():
        require(sha_file(prior/name)==pin,'prior member '+name)
    r,p,c=(read(prior/n) for n in ('report.json','preheld.json','cold.json'))
    require(r['status']=='COMPLETED' and not r['diagnostic_pass'] and r['source_unchanged']
        and c['cold_exact'] and r['held']==c['held'] and r['validation']==p['validation']
        and r['source']==p['source']==c['source'] and r['source']['state_sha256']==SOURCE
        and r['preheld_sha256']==PINS['preheld.json'] and r['weights_sha256']==p['weights_sha256']==c['weights_sha256']==PINS['field_metrics.safetensors']
        and r['training_steps']==p['training_steps']==360 and c['training_steps']==0
        and not r['admission'] and not r['dev337_gate_waiver'],'prior negative contract')
    require(r['source']==verify_transport(transport),'independent qualified native transport')
    return r['source']


def adapter(dim):
    import torch
    from vibeweights.causal_instruction import CausalInstructionAdapter
    torch.manual_seed(SEED)
    return CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)


def generators(model,info,dtype,material):
    from vibeweights.native_cached_language import CachedNativeGenerator
    args=model_args(model,info,dtype)
    zero=adapter(info['hidden_size']).eval().requires_grad_(False)
    allmat={'base':None,'zero':zero,**material}
    return {k:CachedNativeGenerator(model,adapter=a,execution='full-prefix',
                mode='midpoint',eos_ids=tuple(info['eos']),**args) for k,a in allmat.items()}


def generate(g,tok,info,prompt):
    ids=encode(tok,prompt);tokens,count=g.generate(ids,BUDGET)
    require(bool(tokens) and count==sum(len(ids)+j for j in range(len(tokens))),'native resource count')
    return dict(input_tokens=list(ids),tokens=list(tokens),text=tok.decode(tokens,skip_special_tokens=True),
                terminated=tokens[-1] in info['eos'],processed_tokens=count)


def correct(out,wanted):
    return bool(out['terminated']) and bool(re.fullmatch(re.escape(wanted)+r'[.!]?',normalize(out['text'])))


def baseline(model,tok,info,dtype,rows):
    gs=generators(model,info,dtype,{})
    result=[]
    for row in rows:
        arms={k:generate(g,tok,info,row['prompt']) for k,g in gs.items()}
        if row['kind']=='rule':
            arms.update({'explicit-'+w:generate(gs['base'],tok,info,explicit(row,w)) for w in ('a','b')})
        result.append(dict(**row,arms=arms))
    return dict(rows=result,summary=baseline_summary(result))


def baseline_summary(rows):
    s=dict(rule=0,explicit_paired=0,text=0,text_retained=0,zero_exact=True,families={})
    for row in rows:
        a=row['arms'];s['zero_exact'] &= a['base']==a['zero']
        if row['kind']=='text':
            s['text']+=1;s['text_retained']+=int(correct(a['base'],row['labels']['a']));continue
        ok=all(correct(a['explicit-'+w],row['labels'][w]) for w in ('a','b'))
        s['rule']+=1;s['explicit_paired']+=int(ok)
        f=s['families'].setdefault(str(row['family']),[0,0]);f[0]+=int(ok);f[1]+=1
    return s


def baseline_gate(s):
    return (s['zero_exact'] and s['rule']>0 and s['text']>0 and
            s['explicit_paired']>=.875*s['rule'] and s['text']==s['text_retained']
            and all(a>=.75*b for a,b in s['families'].values()))


def fit(model,tok,info,dtype,arm,rows,log):
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    from safetensors.torch import save_file
    a=adapter(info['hidden_size']);log['before']=model_hash(a)
    boundary=NativeLocalTrainingBoundary(model,a,**model_args(model,info,dtype))
    data=[]
    for row in rows:
        wanted=row['controls' if arm.endswith('-control') else 'labels'][arm[0]]
        ids=encode(tok,row['prompt']);answer=tok.encode(wanted,add_special_tokens=False)
        require(1<=len(answer)<BUDGET and normalize(tok.decode(answer))==wanted,'target binding')
        data.append((row['id'],ids,tuple(answer+[info['eos'][0]]),wanted))
    rng=random.Random(SEED);log['steps']=[]
    for epoch in range(EPOCHS):
        order=list(range(len(data)));rng.shuffle(order)
        for i in order:
            row_id,ids,target,wanted=data[i]
            rec=boundary.step(ids,target,learning_rate=LR,max_grad_norm=CLIP)
            log['steps'].append(dict(row=row_id,epoch=epoch,target=list(target),wanted=wanted,**rec))
        print(arm,epoch+1,len(log['steps']),flush=True)
    require(len(log['steps'])==EPOCHS*len(rows) and log['before']!=model_hash(a),'local update')
    log['after']=model_hash(a)
    return a.eval().requires_grad_(False)


def summary(rows):
    s=dict(rule=0,paired=0,control_paired=0,base_paired=0,text=0,text_retained=0,zero_exact=True,families={})
    for row in rows:
        a=row['arms'];s['zero_exact'] &= a['base']==a['zero']
        if row['kind']=='text':
            s['text']+=1;s['text_retained']+=int(all(correct(a[k],row['labels']['a']) for k in ('base','a','b')))
            continue
        def pair(suffix):
            return all(correct(a[w+suffix],row['labels'][w]) for w in ('a','b'))
        ok=pair('');control=pair('-control')
        s['rule']+=1;s['paired']+=int(ok);s['control_paired']+=int(control)
        s['base_paired']+=int(all(correct(a['base'],row['labels'][w]) for w in ('a','b')))
        f=s['families'].setdefault(str(row['family']),[0,0]);f[0]+=int(ok);f[1]+=1
    return s


def learned_gate(s):
    return (s['zero_exact'] and s['rule']>0 and s['text']>0 and s['paired']>=.875*s['rule']
        and s['paired']-s['control_paired']>=.25*s['rule'] and s['text_retained']==s['text']
        and all(a>=.75*b for a,b in s['families'].values()))


def assess(model,tok,info,dtype,material,rows):
    gs=generators(model,info,dtype,material);require(set(gs)==set(ARMS),'generation arms')
    result=[]
    for row in rows:
        a={k:generate(g,tok,info,row['prompt']) for k,g in gs.items()}
        result.append(dict(**row,arms=a))
    return dict(rows=result,summary=summary(result))


def run(out,prior,transport):
    from safetensors.torch import save_file
    from probe_phi_bf16_native_transport import logit_dtype
    source=dependency(prior,transport);parts=preflight();out.mkdir(parents=True,exist_ok=False)
    r=dict(contract='dev343-local-rule-acquisition-v1',cohort=COHORT,source=source,
        training_steps=0,admission=False,dev337_gate_waiver=False,semantic_gain_pass=False,
        fact_acquisition_pass=False,assimilation_pass=False,autonomous_growth_pass=False,material={})
    try:
        model,tok,info=load_candidate('phi',expected=source);dtype=logit_dtype(model,tok)
        b=baseline(model,tok,info,dtype,parts['validation']);r['pretraining_baseline']=b
        r['pretraining_gate']=baseline_gate(b['summary'])
        require(model_hash(model)==info['state_sha256'],'pretraining source mutation')
        dump(out/'pretraining.json',dict(cohort=COHORT,source=info,baseline=b,gate=r['pretraining_gate'],training_steps=0))
        r['pretraining_sha256']=sha_file(out/'pretraining.json')
        if not r['pretraining_gate']:
            r.update(status='BLOCKED_BASELINE',bounded_rule_gate=False,source_unchanged=True)
            return
        material={}
        for arm in TRAIN_ARMS:
            log={};r['material'][arm]={'training':log}
            a=fit(model,tok,info,dtype,arm,parts['practice'],log);material[arm]=a
            path=out/(arm+'.safetensors');save_file(a.state_dict(),str(path))
            r['material'][arm].update(file_sha256=sha_file(path),state_sha256=model_hash(a))
        r['training_steps']=sum(len(x['training']['steps']) for x in r['material'].values())
        require(r['training_steps']==len(TRAIN_ARMS)*EPOCHS*len(parts['practice'])
                and len({m['training']['before'] for m in r['material'].values()})==1
                and len({m['state_sha256'] for m in r['material'].values()})==len(TRAIN_ARMS),'matched material')
        v=assess(model,tok,info,dtype,material,parts['validation']);r['validation']=v
        dump(out/'preheld.json',dict(cohort=COHORT,source=info,material=r['material'],validation=v,
            pretraining_sha256=r['pretraining_sha256'],training_steps=r['training_steps'],gate=learned_gate(v['summary'])))
        r['preheld_sha256']=sha_file(out/'preheld.json')
        hbase=baseline(model,tok,info,dtype,parts['held'])
        h=assess(model,tok,info,dtype,material,parts['held'])
        unchanged=model_hash(model)==info['state_sha256'] and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in material.items())
        require(unchanged,'source or material mutation')
        r.update(status='COMPLETED',held_baseline=hbase,held=h,source_unchanged=True,
            bounded_rule_gate=baseline_gate(hbase['summary']) and learned_gate(v['summary']) and learned_gate(h['summary']))
    except Exception as exc:
        r.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        r['training_steps']=sum(len(x['training'].get('steps',[])) for x in r['material'].values())
        dump(out/'report.json',r)


def cold(out,prior,transport):
    from safetensors.torch import load_file
    from probe_phi_bf16_native_transport import logit_dtype
    source=dependency(prior,transport);r=read(out/'report.json');pre=read(out/'pretraining.json')
    require(r['status'] in ('COMPLETED','BLOCKED_BASELINE') and r['cohort']==pre['cohort']==COHORT
        and r['source']==pre['source']==source and r['pretraining_sha256']==sha_file(out/'pretraining.json')
        and r['pretraining_baseline']==pre['baseline'] and r['pretraining_gate']==pre['gate']==baseline_gate(pre['baseline']['summary'])
        and pre['training_steps']==0,'cold pretraining binding')
    model,tok,info=load_candidate('phi',offline=True,expected=source);dtype=logit_dtype(model,tok)
    b=baseline(model,tok,info,dtype,cohort('validation'))
    exact=b==r['pretraining_baseline'];result=dict(pretraining_baseline=b)
    if r['status']=='COMPLETED':
        p=read(out/'preheld.json')
        require(r['pretraining_gate'] and r['preheld_sha256']==sha_file(out/'preheld.json')
            and p['validation']==r['validation'] and p['material']==r['material'] and p['source']==source
            and p['pretraining_sha256']==r['pretraining_sha256'] and p['training_steps']==r['training_steps']==192,
            'cold preheld binding')
        material={}
        require(set(r['material'])==set(TRAIN_ARMS),'cold arms')
        for k,m in r['material'].items():
            path=out/(k+'.safetensors');require(sha_file(path)==m['file_sha256'],'cold material bytes')
            a=adapter(info['hidden_size']);a.load_state_dict(load_file(str(path)),strict=True)
            require(model_hash(a)==m['state_sha256'],'cold state')
            material[k]=a.eval().requires_grad_(False)
        hb=baseline(model,tok,info,dtype,cohort('held'));h=assess(model,tok,info,dtype,material,cohort('held'))
        exact &= hb==r['held_baseline'] and h==r['held'] and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in material.items())
        result.update(held_baseline=hb,held=h)
    else:
        require(not r['pretraining_gate'] and not r['material'] and r['training_steps']==0,'blocked run mutated')
    exact &= model_hash(model)==source['state_sha256']
    dump(out/'cold.json',dict(cold_exact=exact,source=source,training_steps=0,**result))
    require(exact,'cold mismatch')


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('output','prior','transport'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':
        print({k:len(v) for k,v in preflight().items()});return
    require(all(getattr(a,k) is not None for k in ('output','prior','transport')),'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output,a.prior,a.transport)


if __name__=='__main__':
    main()

