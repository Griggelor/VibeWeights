"""Dev337: bounded local counterfactual fact acquisition on frozen Phi.
No semantic router, record text at recall, teacher inference or admission.
Actual run is forbidden without exact, independently audited prerequisites.
"""
import argparse, hashlib, json, math, random, re
from pathlib import Path
from probe_native_bootstrap_comparison import (
    MODELS,COHORT as BOOTSTRAP_COHORT,cohort as bootstrap_cohort,
    expected as bootstrap_expected,qualified as bootstrap_qualified,
    summarize as bootstrap_summarize,answer_content,normalize,load_candidate,
    model_hash,tensor_hash,sha_file,dump,read,require)

SEED=337
BUDGET=16
WIDTH=64
CAP=.125
LR=.01
CLIP=1.
EPOCHS=2
NAMES=('Drelvik','Mavtori','Belvani','Torsenu','Kervomi','Lantvek','Rilvado','Sornapi')
FIELDS=('material','color')
VALUES={'material':('linen','bronze'),'color':('violet','beige')}
# Both properties and both values are balanced; only one known field per entity.
ASSIGNMENTS=tuple((name,FIELDS[i%2],(i//2)%2) for i,name in enumerate(NAMES))
UNKNOWN={'practice':('Velmuri','Norveta'),'validation':('Salkori','Jendavi'),
         'held':('Kelmatu','Pervani')}
TEMPLATES={
 'practice':('What is the recorded {field} of {name}?',
             'Give the {field} registered for {name}.'),
 'validation':('Which {field} is associated with the fictional item {name}?',
               'Report the registry value for {name}, property {field}.'),
 'held':('Identify the listed {field} belonging to {name}.',
         'State the {field} assigned to the invented object {name}.',
         'For the item named {name}, what is its stored {field}?')}
TEXT={'validation':(('Return the word glacier.','glacier'),('Write only the word compass.','compass')),
      'held':(('Output the word harbor.','harbor'),('Say only the word meadow.','meadow'),
              ('Write the word candle.','candle'),('Give only the word walnut.','walnut'))}
INSTRUCTION='Answer from the fictional registry you know. If the requested entry is not known, say unknown. Reply with only the answer.'
ARMS=('base','zero','a','b','a-shuffle','b-shuffle')
TRANSPORT={'report.json':'43a8066adb96f5aebac35909a8307a89bf109e13b082147a0bcdc1f97d544cde',
           'cold.json':'16bf4ecf19a477ae10108e0cc780afced77a08e58e99e2c232d27f4a9c49f859'}
BOOTSTRAP_RUN=48348864270
TRANSPORT_RUN=48352995638
COHORT=hashlib.sha256(json.dumps([ASSIGNMENTS,UNKNOWN,TEMPLATES,TEXT,VALUES,INSTRUCTION,
    ARMS,SEED,BUDGET,WIDTH,CAP,LR,CLIP,EPOCHS,TRANSPORT,BOOTSTRAP_COHORT],
    sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    for f,template in enumerate(TEMPLATES[split]):
        for i,(name,field,bit) in enumerate(ASSIGNMENTS):
            for task in FIELDS:
                kind='known' if task==field else 'wrong'
                labels={w:VALUES[task][bit^int(w=='b')] if kind=='known' else 'unknown' for w in ('a','b')}
                rows.append(dict(id=f'{split}-{f}-{i}-{task}',family=f,kind=kind,
                    name=name,task=task,prompt=INSTRUCTION+'\n\n'+template.format(name=name,field=task),
                    labels=labels))
        for i,name in enumerate(UNKNOWN[split]):
            for task in FIELDS:
                rows.append(dict(id=f'{split}-{f}-u{i}-{task}',family=f,kind='unknown',
                    name=name,task=task,prompt=INSTRUCTION+'\n\n'+template.format(name=name,field=task),
                    labels={'a':'unknown','b':'unknown'}))
    for i,(prompt,word) in enumerate(TEXT.get(split,())):
        rows.append(dict(id=f'{split}-text-{i}',family=None,kind='text',name='',task='text',
            prompt=prompt,labels={'a':word,'b':word}))
    return rows


def preflight():
    parts={s:cohort(s) for s in TEMPLATES}
    require({s:len(rows) for s,rows in parts.items()}=={'practice':40,'validation':42,'held':64},'cohort counts')
    prompts=[r['prompt'] for rows in parts.values() for r in rows]
    require(len(prompts)==len(set(prompts)),'prompt split overlap')
    require(len(set(NAMES+sum(UNKNOWN.values(),())))==len(NAMES)+sum(map(len,UNKNOWN.values())),'identity overlap')
    for s,rows in parts.items():
        for r in rows:
            require((r['labels']['a']!=r['labels']['b'])==(r['kind']=='known'),'counterfactual pair')
            if r['kind']!='text':
                require(not any(re.search(r'\b'+v+r'\b',r['prompt'],re.I) for values in VALUES.values() for v in values),'answer leak')
        known=[r for r in rows if r['kind']=='known']
        for field in FIELDS:
            for value in VALUES[field]:
                require(sum(r['labels']['a']==value for r in known)==len(TEMPLATES[s])*2,'balanced labels')
    return parts


def verify_bootstrap(folder,pins):
    require(set(pins)=={'report.json','cold.json','preheld.json','source.json'},'bootstrap file pins')
    for name,digest in pins.items():
        require(isinstance(digest,str) and re.fullmatch('[a-f0-9]{64}',digest) and sha_file(folder/name)==digest,'bootstrap bytes '+name)
    r,c,p,source=(read(folder/n) for n in ('report.json','cold.json','preheld.json','source.json'))
    require(r['contract']=='dev333-native-bootstrap-comparison-v1' and r['cohort']==BOOTSTRAP_COHORT
        and r['model_key']=='phi' and r['status']=='COMPLETED' and r['training_steps']==0
        and r['source_unchanged'] and not r['admission'] and r['source']==source==c['source']==p['source']
        and c['cold_exact'] and c['training_steps']==0 and c['held']==r['held']
        and p['validation']==r['validation'] and r['preheld_sha256']==pins['preheld.json']
        and p['cohort']==BOOTSTRAP_COHORT and p['training_steps']==0,'bootstrap provenance')
    for split,record in [('val',r['validation']),('held',r['held'])]:
        wanted=bootstrap_cohort(split)
        require(len(record['rows'])==len(wanted),'bootstrap cohort size')
        for row,expected_row in zip(record['rows'],wanted):
            require(all(row[k]==v for k,v in expected_row.items()),'bootstrap row identity')
            require(set(row['arms'])=={'base','material-a','material-b','color-a','color-b'},'bootstrap arms')
            for arm,x in row['arms'].items():
                label=bootstrap_expected(row,arm);o=x['output']
                require(x['expected']==label and 1<=len(o['tokens'])<=32
                    and o['terminated']==(o['tokens'][-1] in source['eos'])
                    and o['strict']==(o['terminated'] and normalize(o['text'])==label)
                    and o['bounded']==(o['terminated'] and answer_content(o['text'],row,label)),'bootstrap output classification')
                if row['task']=='text':
                    require(x['likelihoods'] is None and x['preferred'] is None,'bootstrap text control')
                else:
                    scores=x['likelihoods']
                    require(set(scores)=={'ceramic','rubber','orange','purple','unknown'},'bootstrap score options')
                    for v in scores.values():
                        lp=v['logprobs']
                        require(1<=len(lp)==len(v['tokens'])<=9 and v['tokens'][-1]==source['eos'][0]
                            and all(math.isfinite(z) and z<=0 for z in lp)
                            and math.isclose(sum(lp),v['sum'],rel_tol=1e-6,abs_tol=1e-5)
                            and math.isclose(sum(lp)/len(lp),v['mean'],rel_tol=1e-6,abs_tol=1e-5),'bootstrap score arithmetic')
                    order=sorted(scores,key=lambda w:scores[w]['sum'],reverse=True)
                    require(x['preferred']==(order[0] if scores[order[0]]['sum']>scores[order[1]]['sum'] else None),'bootstrap ranking')
        summary=bootstrap_summarize(record['rows'])
        require(all(record['summary'][k]==v for k,v in summary.items()),'bootstrap summary')
        require(bootstrap_qualified(summary,'free') and bootstrap_qualified(summary,'score'),'bootstrap scientific gates not qualified')
    require(r['bounded_native_free_utility_gate'] and r['bounded_native_candidate_score_gate']
        and p['free_gate'] and p['score_gate'],'bootstrap declared gates')
    return source


def verify_transport(folder):
    for name,digest in TRANSPORT.items():
        require(sha_file(folder/name)==digest,'transport bytes '+name)
    r,c=read(folder/'report.json'),read(folder/'cold.json')
    require(r['contract']=='dev336-explicit-phi-full-prefix-v1' and r['status']=='COMPLETED'
        and r['technical_full_prefix_gate'] and r['source_and_material_unchanged']
        and not r['admission'] and not r['cache_equivalence_claim'] and r['training_steps']==0
        and c['cold_exact'] and c['training_steps']==0 and c['result']==r['result'],'transport gate and cold')
    require(len(r['result']['rows'])==6 and r['result']['deny_ok']
        and all(row['zero_exact'] and row['intervention'] and set(row['arms'])=={'base','zero','perturbed'}
                and all(a['parity'] and a['reference_tokens']==a['actual_tokens']
                    and a['reference_hashes']==a['actual_hashes'] and a['transported'] and a['count_exact']
                    for a in row['arms'].values()) for row in r['result']['rows']),'transport reference agreement')
    return r['source']


def qualification(receipt,bootstrap,transport):
    # The receipt is deliberately absent at preregistration. It must be
    # committed after independent audit of final actual artifacts, not supplied
    # by a model, a candidate, or dynamically inferred from a green workflow.
    require(receipt.is_file(),'BLOCKED: independent bootstrap receipt absent')
    q=read(receipt)
    require(q['contract']=='dev337-qualified-prerequisites-v1'
        and q['bootstrap_run']==BOOTSTRAP_RUN and q['transport_run']==TRANSPORT_RUN
        and q['transport_artifact']==16310431214 and type(q['bootstrap_artifact']) is int
        and q['bootstrap_artifact']>0 and q['independent_saved_record_audit'] is True
        and q['bootstrap_head']=='1986c5585a593e4efe52fd82f38374245bc9cd9a'
        and q['transport_head']=='632e771ecbf528ba31d17337b065a992583d096a','qualification receipt binding')
    source=verify_bootstrap(bootstrap,q['bootstrap_files'])
    require(source==verify_transport(transport),'same exact native source')
    require(source['repo']==MODELS['phi']['repo'] and source['revision']==MODELS['phi']['revision'],'Phi identity')
    return source


def encode(tok,prompt):
    import torch
    x=tok.apply_chat_template([dict(role='user',content=prompt)],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    require(x['input_ids'].shape[0]==1 and torch.all(x['attention_mask']==1)
        and 1<=len(ids)<=256-BUDGET,'prompt budget')
    return tuple(ids)


def make_adapter(dim):
    import torch
    from vibeweights.causal_instruction import CausalInstructionAdapter
    torch.manual_seed(SEED)
    return CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)


def model_args(model,info,dtype):
    layers=model.model.layers
    return dict(source_layer=len(layers)//2-1,target_layer=len(layers)-6,
        vocab_size=model.config.vocab_size,native_dtype=__import__('torch').bfloat16,logits_dtype=dtype)


def fit(model,tok,info,dtype,world,rows):
    from vibeweights.native_local_training import NativeLocalTrainingBoundary
    a=make_adapter(info['hidden_size'])
    boundary=NativeLocalTrainingBoundary(model,a,**model_args(model,info,dtype))
    start=model_hash(a)
    data=[]
    for row in rows:
        wanted=row['labels'][world];ids=encode(tok,row['prompt'])
        answer=tok.encode(wanted,add_special_tokens=False)
        require(1<=len(answer)<BUDGET and normalize(tok.decode(answer))==wanted,'target binding')
        data.append((row['id'],ids,tuple(answer+[info['eos'][0]])))
    rng=random.Random(SEED);steps=[]
    for epoch in range(EPOCHS):
        order=list(range(len(data)));rng.shuffle(order)
        for i in order:
            row_id,ids,target=data[i]
            rec=boundary.step(ids,target,learning_rate=LR,max_grad_norm=CLIP)
            steps.append(dict(row=row_id,epoch=epoch,**rec))
        print('world',world,'epoch',epoch+1,'steps',len(steps),flush=True)
    require(len(steps)==EPOCHS*len(rows) and start!=model_hash(a),'local acquisition steps')
    return a.eval().requires_grad_(False),dict(before=start,after=model_hash(a),steps=steps)


def decode_output(tok,tokens,info):
    return dict(tokens=list(tokens),text=tok.decode(tokens,skip_special_tokens=True),
                terminated=bool(tokens) and tokens[-1] in info['eos'])


def correct(row,output,world):
    return output['terminated'] and answer_content(output['text'],row,row['labels'][world])


def summarize(rows):
    s=dict(known=0,paired=0,base_paired=0,zero_paired=0,shuffle_paired=0,
        wrong=0,wrong_both=0,unknown=0,unknown_both=0,text=0,text_retained=0,
        base_zero_exact=True,families={})
    for row in rows:
        a=row['arms'];kind=row['kind']
        s['base_zero_exact'] &= a['base']==a['zero']
        if kind=='text':
            s['text']+=1
            s['text_retained']+=all(correct(row,a[k],'a') for k in ('base','a','b'))
            continue
        f=s['families'].setdefault(str(row['family']),dict(known=0,paired=0,wrong=0,wrong_both=0,unknown=0,unknown_both=0))
        def add(k,v=1):s[k]+=int(v);f[k]+=int(v)
        if kind=='known':
            add('known');add('paired',correct(row,a['a'],'a') and correct(row,a['b'],'b'))
            s['base_paired']+=correct(row,a['base'],'a') and correct(row,a['base'],'b')
            s['zero_paired']+=correct(row,a['zero'],'a') and correct(row,a['zero'],'b')
            s['shuffle_paired']+=correct(row,a['a-shuffle'],'a') and correct(row,a['b-shuffle'],'b')
        else:
            add(kind);add(kind+'_both',correct(row,a['a'],'a') and correct(row,a['b'],'b'))
    return s


def qualified(s):
    return (s['known']>0 and s['wrong']>0 and s['unknown']>0 and s['text']>0
        and s['base_zero_exact'] and s['paired']>=.875*s['known']
        and s['paired']-s['shuffle_paired']>=.25*s['known']
        and s['wrong_both']>=.875*s['wrong'] and s['unknown_both']>=.875*s['unknown']
        and s['text_retained']==s['text']
        and all(f['paired']>=7 and f['wrong_both']>=7 and f['unknown_both']>=3 for f in s['families'].values()))


def assess(model,tok,info,dtype,adapters,rows):
    from vibeweights.native_cached_language import CachedNativeGenerator
    args=model_args(model,info,dtype)
    zero=make_adapter(info['hidden_size']).eval().requires_grad_(False)
    generators={}
    for arm in ARMS:
        a=None if arm=='base' else zero if arm=='zero' else adapters[arm[0]]
        generators[arm]=CachedNativeGenerator(model,adapter=a,execution='full-prefix',
            mode='shuffle' if arm.endswith('shuffle') else 'midpoint',eos_ids=tuple(info['eos']),**args)
    result=[]
    for row in rows:
        ids=encode(tok,row['prompt']);arms={}
        for arm,g in generators.items():
            tokens,n=g.generate(ids,BUDGET)
            require(n==sum(len(ids)+j for j in range(len(tokens))),'full-prefix processed count')
            arms[arm]=decode_output(tok,tokens,info)
        result.append(dict(**row,input_tokens=list(ids),arms=arms))
    return dict(rows=result,summary=summarize(result))


def run(args):
    # No model load, no optimizer or native training before these checks.
    source=qualification(args.receipt,args.bootstrap,args.transport)
    parts=preflight();args.output.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev337-local-counterfactual-acquisition-v1',cohort=COHORT,
        qualification_sha256=sha_file(args.receipt),source=source,admission=False,
        semantic_recall_pass=False,assimilation_pass=False,autonomous_growth_pass=False)
    try:
        import torch
        from safetensors.torch import save_file
        from probe_phi_bf16_native_transport import logit_dtype
        model,tok,info=load_candidate('phi',expected=source);dtype=logit_dtype(model,tok)
        adapters={};material={}
        for world in ('a','b'):
            a,training=fit(model,tok,info,dtype,world,parts['practice']);adapters[world]=a
            path=args.output/(world+'.safetensors');save_file(a.state_dict(),path)
            material[world]=dict(file_sha256=sha_file(path),state_sha256=model_hash(a),training=training)
        report['material']=material;report['training_steps']=sum(len(m['training']['steps']) for m in material.values())
        require(material['a']['training']['before']==material['b']['training']['before']
            and material['a']['state_sha256']!=material['b']['state_sha256'],'matched initialization and distinct learned material')
        val=assess(model,tok,info,dtype,adapters,parts['validation']);report['validation']=val
        dump(args.output/'preheld.json',dict(cohort=COHORT,material=material,validation=val,
            qualification_sha256=report['qualification_sha256'],gate=qualified(val['summary'])))
        report['preheld_sha256']=sha_file(args.output/'preheld.json')
        held=assess(model,tok,info,dtype,adapters,parts['held'])
        unchanged=model_hash(model)==info['state_sha256'] and all(model_hash(a)==material[k]['state_sha256'] for k,a in adapters.items())
        require(unchanged,'frozen source/material changed')
        report.update(status='COMPLETED',held=held,source_and_material_unchanged=unchanged,
            bounded_local_fact_acquisition_gate=qualified(val['summary']) and qualified(held['summary']))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(args.output/'report.json',report)


def cold(args):
    source=qualification(args.receipt,args.bootstrap,args.transport)
    r=read(args.output/'report.json');p=read(args.output/'preheld.json')
    require(r['status']=='COMPLETED' and r['cohort']==COHORT and r['source']==source
        and r['qualification_sha256']==sha_file(args.receipt)
        and r['preheld_sha256']==sha_file(args.output/'preheld.json') and p['validation']==r['validation']
        and p['material']==r['material'],'cold identity')
    from safetensors.torch import load_file
    from probe_phi_bf16_native_transport import logit_dtype
    model,tok,info=load_candidate('phi',offline=True,expected=source);dtype=logit_dtype(model,tok)
    adapters={}
    for world,m in r['material'].items():
        path=args.output/(world+'.safetensors')
        require(sha_file(path)==m['file_sha256'],'cold material bytes')
        a=make_adapter(info['hidden_size']);a.load_state_dict(load_file(path),strict=True)
        require(model_hash(a)==m['state_sha256'],'cold material state')
        adapters[world]=a.eval().requires_grad_(False)
    held=assess(model,tok,info,dtype,adapters,cohort('held'))
    exact=held==r['held'] and model_hash(model)==source['state_sha256'] and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in adapters.items())
    dump(args.output/'cold.json',dict(cold_exact=exact,held=held,training_steps=0))
    require(exact,'cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('check','run','cold'),required=True)
    for name in ('receipt','bootstrap','transport','output'):p.add_argument('--'+name,type=Path)
    args=p.parse_args()
    if args.phase=='check':
        print({k:len(v) for k,v in preflight().items()});return
    require(all(getattr(args,n) is not None for n in ('receipt','bootstrap','transport','output')),'required qualification paths')
    # Gate before torch import or model loading.
    qualification(args.receipt,args.bootstrap,args.transport)
    import torch
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if args.phase=='run':run(args)
    else:cold(args)

if __name__=='__main__':main()
