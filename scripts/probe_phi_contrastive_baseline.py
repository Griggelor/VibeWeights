"""dev368 prospective native baseline for a new contrastive rule cohort; no training."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate,model_hash,normalize,sha_file,dump,read,require
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args
import probe_phi_local_rule_acquisition as previous

CONTRACT='dev368-phi-contrastive-rule-baseline-v1'
SOURCE=previous.SOURCE
DIAGNOSIS='cb61846a9881adfb63966a2556c640c499ea1dc41bfaa7e0e3c75900b1357183'
OP='Dovren'
WORDS=('red','blue')
SEED=368
WIDTH=64
CAP=.125
LR=.01
CLIP=1.
EPOCHS=2
CONTRAST_WEIGHT=1.
MARGIN=.5
# Each split has balanced strict comparisons; no repeated integer across splits.
PAIRS={'practice':((103,118),(127,114),(142,151),(169,156),(173,196),(211,204),(219,236),(247,242)),
       'validation':((263,271),(289,277),(301,317),(329,322),(347,359),(373,367)),
       'held':((401,419),(439,421),(443,457),(479,461),(487,503),(521,509),(541,557),(577,563))}
TEMPLATES={'practice':('Apply the invented operation Dovren to the ordered pair ({a}, {b}). Return only the result word.',
                       'Dovren has first input {a} and second input {b}. Give just its result word.'),
           'validation':('What word does Dovren assign to the ordered inputs {a} and {b}, in that order? Reply with the word only.',
                         'Evaluate Dovren({a}, {b}); output only the result word.'),
           'held':('For the operation named Dovren, state the single output word for first input {a} and second input {b}.',
                   'Run Dovren with ordered arguments ({a}, {b}). Respond using only the result word.')}
TEXT={'validation':(('Return the word lantern.','lantern'),('Write only the word river.','river'),
                    ('What is 4 plus 5? Return only the numeral.','9'),('What is 8 minus 3? Return only the numeral.','5')),
      'held':(('Output the word forest.','forest'),('Say only the word silver.','silver'),
              ('What is 3 plus 8? Return only the numeral.','11'),('What is 12 minus 4? Return only the numeral.','8'))}
FLIP=(0,1,4,5)
METHODS=('ce','contrastive')
COHORT=hashlib.sha256(json.dumps([OP,WORDS,PAIRS,TEMPLATES,TEXT,FLIP,SEED,WIDTH,CAP,LR,CLIP,EPOCHS,
    CONTRAST_WEIGHT,MARGIN,METHODS],sort_keys=True,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for f,t in enumerate(TEMPLATES[split]):
        for i,(a,b) in enumerate(PAIRS[split]):
            bit=int(a>b);flip=int(split=='practice' and i in FLIP)
            rows.append(dict(id=f'{split}-{f}-{i}',family=f,kind='rule',pair=[a,b],
                prompt=t.format(a=a,b=b),labels={w:WORDS[bit^int(w=='b')] for w in ('a','b')},
                controls={w:WORDS[bit^int(w=='b')^flip] for w in ('a','b')}))
    for i,(p,v) in enumerate(TEXT.get(split,())):
        rows.append(dict(id=f'{split}-text-{i}',family=None,kind='text',pair=None,prompt=p,
            labels={'a':v,'b':v},controls={'a':v,'b':v}))
    return rows

def explicit(row,world):
    a,b=WORDS if world=='a' else WORDS[::-1]
    return (f'The invented operation {OP} returns {a} if the first integer is smaller than the second integer, '
            f'and {b} if the first integer is larger than the second integer. '+row['prompt'])

def preflight():
    parts={s:cohort(s) for s in PAIRS}
    require({s:len(r) for s,r in parts.items()}=={'practice':16,'validation':16,'held':20},'fixed cohort counts')
    nums=[n for pairs in PAIRS.values() for pair in pairs for n in pair]
    require(len(nums)==len(set(nums)),'integer leakage across identities')
    prompts=[r['prompt'] for rs in parts.values() for r in rs]
    require(len(prompts)==len(set(prompts)),'prompt split overlap')
    for split,rows in parts.items():
        for r in rows:
            if r['kind']=='rule':
                require(r['pair'][0]!=r['pair'][1] and r['labels']['a']!=r['labels']['b']
                    and r['controls']['a']!=r['controls']['b'] and all(not re.search(r'\b'+w+r'\b',r['prompt'],re.I) for w in WORDS),'no answer leak')
        for f in range(2):
            subset=[r for r in rows if r['family']==f]
            require(len(subset)==len(PAIRS[split]) and all(sum(r[key][w]==v for r in subset)==len(subset)//2
                for key in ('labels','controls') for w in ('a','b') for v in WORDS),'balanced worlds and controls')
    require(len(FLIP)==len(PAIRS['practice'])//2 and sum(PAIRS['practice'][i][0]>PAIRS['practice'][i][1] for i in FLIP)==2,'balanced corruption')
    return parts

def diagnostic(prior):
    require(set(p.name for p in prior.iterdir())=={'report.json'} and sha_file(prior/'report.json')==DIAGNOSIS,'exact retrospective rationale')
    r=read(prior/'report.json')
    require(r['contract']=='dev344-frozen-rule-causal-diagnosis-v1' and r['status']=='COMPLETED'
        and r['source']['state_sha256']==SOURCE and r['retrospective_only'] and r['training_steps']==0
        and not r['admission'] and r['summary']['practice']['paired_likelihood']==r['summary']['held']['paired_likelihood']==0,
        'preserved negative diagnostic, not final cold qualification')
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
    return dict(contract=CONTRACT,status='COMPLETED',source=info,cohort=COHORT,diagnostic_report_sha256=DIAGNOSIS,
        diagnostic_final_cold_required_for_training=True,initial_adapter_sha256=initial_hash,
        target_tokens=targets,practice_tokens=practice_tokens,validation=dict(rows=rows,summary=summary),
        positive_control_gate=previous.baseline_gate(summary),held_model_read=False,source_unchanged=True,
        training_steps=0,admission=False,dev337_gate_waiver=False,semantic_gain_pass=False)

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
