"""dev372 prospective semantic class mapping baseline; no training or held inference."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate,model_hash,normalize,sha_file,dump,read,require
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args
import probe_phi_local_rule_acquisition as previous

CONTRACT='dev372-phi-semantic-rule-baseline-v1'
SOURCE=previous.SOURCE
PINS={'report.json':'76caefde9cdc41065f47566b72b6342cd8259531364e0601ed86a04dcc1cd363',
      'cold.json':'8b2032d913509498e5830e6297d251d5e4b0fd3c22369f15643cfe436c376b99'}
OP='Nivrel'
WORDS=('red','blue')
SEED=372
WIDTH=64
CAP=.125
LR=.01
CLIP=1.
EPOCHS=2
CONTRAST_WEIGHT=1.
MARGIN=.5
ITEMS={'practice':('cat','hammer','dog','wrench','horse','drill','rabbit','chisel'),
       'validation':('elephant','pliers','tiger','mallet','zebra','screwdriver'),
       'held':('giraffe','crowbar','penguin','hacksaw','leopard','anvil','dolphin','trowel')}
TEMPLATES={'practice':('Apply the Nivrel label to {noun}. Reply only with the label.',
                       'Give the single Nivrel result for the word {noun}.'),
           'validation':('What is the Nivrel label for {noun}? Answer with the label alone.',
                         'Classify the word {noun} using Nivrel. Give just the result.'),
           'held':('Under Nivrel, which label is assigned to {noun}? Reply with only that label.',
                   'Evaluate Nivrel({noun}). Output the result word only.')}
TEXT={'validation':(('Return the word meadow.','meadow'),('Write only the word pebble.','pebble'),
                    ('What is 6 plus 7? Return only the numeral.','13'),
                    ('What is 9 minus 4? Return only the numeral.','5')),
      'held':(('Output the word velvet.','velvet'),('Say only the word cedar.','cedar'),
              ('What is 5 plus 9? Return only the numeral.','14'),
              ('What is 15 minus 6? Return only the numeral.','9'))}
FLIP=(0,1,4,5)
METHODS=('ce','contrastive')
COHORT=hashlib.sha256(json.dumps([OP,WORDS,ITEMS,TEMPLATES,TEXT,FLIP,SEED,WIDTH,CAP,LR,CLIP,EPOCHS,
    CONTRAST_WEIGHT,MARGIN,METHODS],sort_keys=True,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for f,t in enumerate(TEMPLATES[split]):
        for i,noun in enumerate(ITEMS[split]):
            bit=i%2;flip=int(split=='practice' and i in FLIP)
            rows.append(dict(id=f'{split}-{f}-{i}',family=f,kind='rule',noun=noun,
                semantic_class=('animal','tool')[bit],prompt=t.format(noun=noun),
                labels={w:WORDS[bit^int(w=='b')] for w in ('a','b')},
                controls={w:WORDS[bit^int(w=='b')^flip] for w in ('a','b')}))
    for i,(p,v) in enumerate(TEXT.get(split,())):
        rows.append(dict(id=f'{split}-text-{i}',family=None,kind='text',noun=None,
            semantic_class=None,prompt=p,labels={'a':v,'b':v},controls={'a':v,'b':v}))
    return rows

def explicit(row,world):
    a,b=WORDS if world=='a' else WORDS[::-1]
    return (f'The Nivrel rule is: animals get the label {a}; tools get the label {b}. '+row['prompt'])

def preflight():
    parts={s:cohort(s) for s in ITEMS}
    require({s:len(r) for s,r in parts.items()}=={'practice':16,'validation':16,'held':20},'fixed prospective cohorts')
    nouns=[n for ns in ITEMS.values() for n in ns]
    require(len(nouns)==len(set(nouns)),'no identity overlap')
    prompts=[r['prompt'] for rs in parts.values() for r in rs]
    require(len(prompts)==len(set(prompts)),'no duplicate prompts')
    for split,rows in parts.items():
        for r in rows:
            if r['kind']=='rule':
                require(r['labels']['a']!=r['labels']['b'] and r['controls']['a']!=r['controls']['b']
                    and not re.search(r'\b(red|blue|animal|tool|animals|tools)\b',r['prompt'],re.I),
                    'no answer or class-label leakage in query')
        for f in range(2):
            subset=[r for r in rows if r['family']==f]
            require(len(subset)==len(ITEMS[split]) and all(sum(r[key][w]==v for r in subset)==len(subset)//2
                for key in ('labels','controls') for w in ('a','b') for v in WORDS),'balanced worlds')
    require(sum(r['labels']['a']!=r['controls']['a'] for r in parts['practice'])==8,'balanced corrupted identity labels')
    return parts

def diagnostic(prior):
    require(set(p.name for p in prior.iterdir())==set(PINS)
        and all(sha_file(prior/n)==h for n,h in PINS.items()),'exact dev368 negative evidence')
    r=read(prior/'report.json');c=read(prior/'cold.json')
    require(r['contract']=='dev368-phi-contrastive-rule-baseline-v1' and r['status']=='COMPLETED'
        and not r['positive_control_gate'] and r['source']['state_sha256']==SOURCE
        and r['validation']['summary']['explicit_paired']==0 and r['validation']['summary']['rule']==12
        and not r['held_model_read'] and r['training_steps']==0 and not r['admission']
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==PINS['report.json'],
        'failed baseline preserved')
    return r['source']

def target_tokens(tok,info):
    a={w:tuple(tok.encode(w,add_special_tokens=False)) for w in WORDS}
    require(all(v and len(v)<previous.BUDGET and normalize(tok.decode(v))==w for w,v in a.items())
        and len(a[WORDS[0]])==len(a[WORDS[1]]) and a[WORDS[0]][0]!=a[WORDS[1]][0],
        'equal-length distinct target continuation ABI')
    return {w:list(v)+( [info['eos'][0]]) for w,v in a.items()}

def adapter(dim):
    import torch
    from vibeweights.causal_instruction import CausalInstructionAdapter
    torch.manual_seed(SEED)
    return CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)

def generators(model,info,dtype):
    from vibeweights.native_cached_language import CachedNativeGenerator
    args=model_args(model,info,dtype)
    zero=adapter(info['hidden_size']).eval().requires_grad_(False)
    return {k:CachedNativeGenerator(model,adapter=a,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,a in (('base',None),('zero',zero))}

def execute(prior,transport,offline=False):
    import torch
    from probe_phi_bf16_native_transport import logit_dtype
    parts=preflight();source=diagnostic(prior)
    require(source==verify_transport(transport),'exact previously qualified full-prefix source')
    torch.set_num_threads(2);torch.manual_seed(SEED)
    model,tok,info=load_candidate('phi',offline=offline,expected=source)
    dtype=logit_dtype(model,tok)
    targets=target_tokens(tok,info)
    init=adapter(info['hidden_size']);initial_hash=model_hash(init)
    practice_tokens={r['id']:list(encode(tok,r['prompt'])) for r in parts['practice']}
    gs=generators(model,info,dtype)
    rows=[]
    for row in parts['validation']:
        arms={k:previous.generate(g,tok,info,row['prompt']) for k,g in gs.items()}
        if row['kind']=='rule':
            arms.update({'explicit-'+w:previous.generate(gs['base'],tok,info,explicit(row,w)) for w in ('a','b')})
        rows.append(dict(**row,arms=arms))
        print('validation',row['id'],flush=True)
    summary=previous.baseline_summary(rows)
    require(model_hash(model)==SOURCE and model_hash(init)==initial_hash,'frozen native source and local initialization')
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=COHORT,prior_negative_pins=PINS,
        diagnostic_final_cold_required_for_training=True,initial_adapter_sha256=initial_hash,
        target_tokens=targets,practice_tokens=practice_tokens,validation=dict(rows=rows,summary=summary),
        positive_control_gate=previous.baseline_gate(summary),held_model_read=False,source_unchanged=True,
        training_steps=0,admission=False,dev368_gate_waiver=False,semantic_gain_pass=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('check','run','cold'))
    for k in ('prior','transport','output'):p.add_argument('--'+k,type=Path)
    a=p.parse_args()
    if a.phase=='check':
        print({k:len(v) for k,v in preflight().items()});return
    require(all(getattr(a,k) is not None for k in ('prior','transport','output')),'explicit paths')
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        dump(a.output/'report.json',execute(a.prior,a.transport))
    else:
        saved=read(a.output/'report.json')
        actual=execute(a.prior,a.transport,offline=True)
        exact=actual==saved
        dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,report_sha256=sha_file(a.output/'report.json'),actual=actual))
        require(exact,'exact native baseline cold')

if __name__=='__main__':main()
