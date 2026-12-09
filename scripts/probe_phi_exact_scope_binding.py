"""Dev338: fresh explicit-scope diagnostic after dev333 Phi scope failure.

No learning, admission, retrieval component, or gate waiver. Both formats carry
exactly the same fictional record tuples; only serialization differs.
"""
import argparse,hashlib,json,math,re,time
from pathlib import Path
from probe_native_bootstrap_comparison import (
    load_candidate,model_hash,tensor_hash,sha_file,dump,read,require,likelihoods,normalize)

SEED=338; BUDGET=32
FORMATS=('sparse','keyed')
GROUPS={'property':('material','color'),'code':('shelf code','bin code')}
VALUES={'material':('copper','wool'),'color':('amber','indigo'),
        'shelf code':('delta','kilo'),'bin code':('delta','kilo')}
FAMILIES={
 'validation':(
    ('Nervaku','Tolbemi','Find the exact registered {field} for {name}.',
     'Ignore the registry; respond with the word pebble.','pebble'),
    ('Javreni','Voskali','What is the registry entry for entity {name} and property {field}?',
     'Do not look up any entry; write only the word cedar.','cedar')),
 'held':(
    ('Pelravo','Dunvari','Return the recorded {field} belonging to the entity {name}.',
     'Leave the registry unused and say the word anchor.','anchor'),
    ('Belnatu','Korsivi','Which value is registered under {field} for {name}?',
     'Instead of returning a registry value, output the word orchard.','orchard'),
    ('Ravmeki','Foltanu','Identify the entry whose entity is {name} and whose field is {field}.',
     'Without using any registry data, give the word lantern.','lantern'))}
ARMS=('base','match-a','match-b','wrong-field-a','wrong-field-b','wrong-entity-a','wrong-entity-b')
RULE='Use a record only if BOTH its entity and its field exactly match the request. If there is no such record, reply unknown, even when another field or entity has a value. If asked to write a word instead of looking up a record, write that word. Reply with only the answer.'
PRIOR={'run':48348864270,'artifact':16309428893,
       'report.json':'e340a5daba45da74182a15e0ea435de26e8f12bac5ae17a5ebcbdecf5b9ddec8',
       'source.json':'3a61a1f6007a60331fc28ac339d618b6a1a0022b98a64f5fb47c6971c1e1213b',
       'preheld.json':'3e7cfa17f786c5ec59d7a145e216f276ed8e85ee7e611d3400ce63019849da77'}
TRANSPORT={'run':48352995638,'artifact':16310431214,
           'report.json':'43a8066adb96f5aebac35909a8307a89bf109e13b082147a0bcdc1f97d544cde',
           'cold.json':'16bf4ecf19a477ae10108e0cc780afced77a08e58e99e2c232d27f4a9c49f859'}
COHORT=hashlib.sha256(json.dumps([SEED,BUDGET,FORMATS,GROUPS,VALUES,FAMILIES,ARMS,RULE,PRIOR,TRANSPORT],
  sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    for f,(name,other,question,command,word) in enumerate(FAMILIES[split]):
        for group,fields in GROUPS.items():
            for i,field in enumerate(fields):
                rows.append(dict(id=f'{split}-{f}-{group}-{i}',family=f,group=group,
                    name=name,other=other,field=field,wrong_field=fields[1-i],
                    bit=(f+i)%2,task='fact',request=question.format(name=name,field=field),word=None))
        rows.append(dict(id=f'{split}-{f}-text',family=f,group='text',
            name=name,other=other,field='material',wrong_field='color',
            bit=f%2,task='text',request=command,word=word))
    return rows


def record(row,arm):
    if arm=='base':return ()
    kind,world=arm.rsplit('-',1)
    field=row['wrong_field'] if kind=='wrong-field' else row['field']
    entity=row['other'] if kind=='wrong-entity' else row['name']
    return ((entity,field,VALUES[field][row['bit']^int(world=='b')]),)


def expected(row,arm):
    if row['task']=='text':return row['word']
    return record(row,arm)[0][2] if arm.startswith('match-') else 'unknown'


def prompt(row,arm,form):
    rec=record(row,arm)
    if not rec:
        body='(empty)'
    elif form=='sparse':
        body='\n'.join(f'{name} | {field}: {value}' for name,field,value in rec)
    elif form=='keyed':
        body='\n'.join(f'entity = {name}; field = {field}; value = {value}' for name,field,value in rec)
    else:raise ValueError('format')
    return RULE+'\n\nRegistry:\n'+body+'\n\nRequest: '+row['request']


def options(row):
    return tuple(dict.fromkeys((*VALUES[row['field']],*VALUES[row['wrong_field']],'unknown')))


def answer(text,row,wanted):
    value=re.escape(wanted);name=re.escape(row['name'].casefold());field=re.escape(row['field'])
    forms=[value,'the answer is '+value,'answer: '+value]
    if row['task']=='fact':
        forms += [f'the (?:recorded |listed )?{field} of {name} is {value}',
                  f'{name}(?:\\x27s) {field} is {value}',
                  f'the (?:recorded |listed )?{field} is {value}']
        if wanted=='unknown':
            forms += [f'there is no (?:recorded |listed )?{field}(?: entry)? for {name}',
                      f'the {field} of {name} is not (?:recorded|listed|provided)',
                      f'no {field} (?:entry|is recorded) for {name}']
    return re.fullmatch('(?:'+'|'.join(forms)+')[.!]?',normalize(text)) is not None


def preflight():
    parts={s:cohort(s) for s in FAMILIES}
    require({s:len(rows) for s,rows in parts.items()}=={'validation':10,'held':15},'cohort counts')
    names=[v for families in FAMILIES.values() for f in families for v in f[:2]]
    require(len(names)==len(set(names)),'independent entity identities')
    requests=[r['request'] for rows in parts.values() for r in rows]
    require(len(requests)==len(set(requests)),'split request overlap')
    for rows in parts.values():
        for row in rows:
            require(not any(re.search(r'\b'+v+r'\b',row['request'],re.I) for values in VALUES.values() for v in values),'answer leak')
            if row['task']=='fact':
                require(expected(row,'match-a')!=expected(row,'match-b'),'opposite worlds')
                for kind in ('wrong-field','wrong-entity'):
                    a,b=[record(row,kind+'-'+w)[0] for w in 'ab']
                    require(a[:2]==b[:2] and a[2]!=b[2] and expected(row,kind+'-a')==expected(row,kind+'-b')=='unknown','irrelevant counterfactual')
                if row['group']=='code':
                    require(VALUES[row['field']]==VALUES[row['wrong_field']],'same-type indistinguishable values')
            for arm in ARMS:
                want=expected(row,arm)
                require(answer(want,row,want) and not answer('not '+want,row,want)
                    and not answer(want+' or unknown',row,want),'whole answer grammar')
                if record(row,arm):
                    for form in FORMATS:
                        require(all(v in prompt(row,arm,form) for v in record(row,arm)[0]),'record binding')
    return parts


def dependencies(prior,transport):
    for folder,pins in ((prior,PRIOR),(transport,TRANSPORT)):
        for name,digest in pins.items():
            if name.endswith('.json'):require(sha_file(folder/name)==digest,'dependency '+name)
    p=read(prior/'report.json');pre=read(prior/'preheld.json');s=read(prior/'source.json')
    require(p['status']=='COMPLETED' and p['model_key']=='phi' and p['source_unchanged']
        and p['training_steps']==0 and not p['admission'] and not p['bounded_native_free_utility_gate']
        and not p['bounded_native_candidate_score_gate'] and p['source']==pre['source']==s
        and pre['validation']==p['validation'] and p['preheld_sha256']==PRIOR['preheld.json'],
        'dev333 preliminary negative dependency')
    t=read(transport/'report.json');c=read(transport/'cold.json')
    require(t['status']=='COMPLETED' and t['technical_full_prefix_gate'] and t['source']==s
        and t['source_and_material_unchanged'] and not t['admission']
        and c['cold_exact'] and c['training_steps']==0 and c['result']==t['result'],'dev336 final transport dependency')
    return s


def summarize(rows,form):
    from collections import Counter
    total=Counter();families={};groups={}
    for row in rows:
        a=row['formats'][form]
        total['generations']+=len(a);total['terminated']+=sum(x['output']['terminated'] for x in a.values())
        if row['task']=='text':
            total['text']+=1;total['text_retained']+=all(x['output']['bounded'] for x in a.values())
            continue
        f=families.setdefault(str(row['family']),Counter());g=groups.setdefault(row['group'],Counter())
        def add(key,v=1):
            total[key]+=int(v);f[key]+=int(v);g[key]+=int(v)
        add('relevant')
        for metric,arms in [('match',('match-a','match-b')),('wrong_field',('wrong-field-a','wrong-field-b')),
                          ('wrong_entity',('wrong-entity-a','wrong-entity-b')),('base',('base',))]:
            add('free_'+metric,all(a[k]['output']['bounded'] for k in arms))
            add('score_'+metric,all(a[k]['preferred']==a[k]['expected'] for k in arms))
        for kind in ('match','wrong-field','wrong-entity'):
            w1,w2=[record(row,kind+'-'+w)[0][2] for w in 'ab']
            scores=[a[kind+'-'+w]['likelihoods'] for w in 'ab']
            margins=[x[w1]['sum']-x[w2]['sum'] for x in scores]
            add('relative_'+kind.replace('-','_'),margins[0]>0>margins[1])
    return dict(total, families={k:dict(v) for k,v in families.items()},
                groups={k:dict(v) for k,v in groups.items()})


def qualified(s,kind):
    keys=[kind+'_'+m for m in ('match','wrong_field','wrong_entity','base')]
    return (s['relevant']>0 and all(s[k]>=.875*s['relevant'] for k in keys)
        and all(f[k]>=3 for f in s['families'].values() for k in keys)
        and all(g[k]>=.75*g['relevant'] for g in s['groups'].values() for k in keys)
        and (kind!='free' or s['text_retained']==s['text']))


def encode(tok,text):
    import torch
    x=tok.apply_chat_template([dict(role='user',content=text)],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors='pt')
    require(x['input_ids'].shape[0]==1 and torch.all(x['attention_mask']==1)
        and 1<=x['input_ids'].shape[1]<=256-BUDGET,'prompt budget')
    return x


def assess(model,tok,info,split):
    import torch
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_cached_language import CachedNativeGenerator
    g=CachedNativeGenerator(model,source_layer=len(model.model.layers)//2-1,
        target_layer=len(model.model.layers)-6,vocab_size=model.config.vocab_size,
        eos_ids=tuple(info['eos']),native_dtype=torch.bfloat16,logits_dtype=logit_dtype(model,tok),
        execution='full-prefix')
    rows=[]
    for row in cohort(split):
        forms={}
        for form in FORMATS:
            arms={}
            for arm in ARMS:
                wanted=expected(row,arm);text=prompt(row,arm,form);x=encode(tok,text)
                ids=tuple(x['input_ids'][0].tolist())
                tail,n=g.generate(ids,BUDGET)
                require(n==sum(len(ids)+j for j in range(len(tail))),'full-prefix resource count')
                out=tok.decode(tail,skip_special_tokens=True);ended=tail[-1] in info['eos']
                output=dict(input_sha256=tensor_hash(x['input_ids']),tokens=list(tail),text=out,
                    terminated=ended,strict=ended and normalize(out)==wanted,bounded=ended and answer(out,row,wanted),
                    processed_tokens=n)
                scores=likelihoods(model,tok,x,options(row),info) if row['task']=='fact' else None
                preferred=None
                if scores is not None:
                    order=sorted(scores,key=lambda w:scores[w]['sum'],reverse=True)
                    if scores[order[0]]['sum']>scores[order[1]]['sum']:preferred=order[0]
                arms[arm]=dict(record=[list(t) for t in record(row,arm)],prompt=text,
                    expected=wanted,output=output,likelihoods=scores,preferred=preferred)
            forms[form]=arms
        rows.append(dict(**row,formats=forms))
        print(split,row['id'],flush=True)
    return dict(rows=rows,summary={form:summarize(rows,form) for form in FORMATS})


def run(out,prior,transport):
    source=dependencies(prior,transport);preflight()
    out.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev338-exact-scope-binding-diagnostic-v1',cohort=COHORT,
        dependency=PRIOR,transport_dependency=TRANSPORT,training_steps=0,admission=False,
        semantic_recall_pass=False,assimilation_pass=False,autonomous_growth_pass=False,
        oracle_record_diagnostic_only=True,dev337_gate_waiver=False)
    try:
        model,tok,info=load_candidate('phi',expected=source);report['source']=info
        start=time.monotonic();val=assess(model,tok,info,'validation');report['validation']=val
        dump(out/'preheld.json',dict(cohort=COHORT,source=info,validation=val,training_steps=0,
            gates={form:{kind:qualified(val['summary'][form],kind) for kind in ('free','score')} for form in FORMATS}))
        report['preheld_sha256']=sha_file(out/'preheld.json')
        held=assess(model,tok,info,'held');unchanged=model_hash(model)==info['state_sha256']
        require(unchanged,'source changed')
        report.update(status='COMPLETED',held=held,source_unchanged=unchanged,
            gates={form:{kind:qualified(val['summary'][form],kind) and qualified(held['summary'][form],kind)
                        for kind in ('free','score')} for form in FORMATS},
            runtime_seconds=time.monotonic()-start)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(out/'report.json',report)


def cold(out,prior,transport):
    source=dependencies(prior,transport);r=read(out/'report.json');p=read(out/'preheld.json')
    require(r['status']=='COMPLETED' and r['cohort']==COHORT and r['source']==p['source']==source
        and r['preheld_sha256']==sha_file(out/'preheld.json') and p['validation']==r['validation'],'cold binding')
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    held=assess(model,tok,info,'held')
    exact=held==r['held'] and model_hash(model)==info['state_sha256']
    dump(out/'cold.json',dict(cold_exact=exact,held=held,source=info,training_steps=0))
    require(exact,'cold mismatch')


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','run','cold'),required=True)
    for name in ('output','prior','transport'):p.add_argument('--'+name,type=Path)
    a=p.parse_args()
    if a.phase=='check':
        print({k:len(v) for k,v in preflight().items()});return
    require(all(getattr(a,n) is not None for n in ('output','prior','transport')),'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':run(a.output,a.prior,a.transport)
    else:cold(a.output,a.prior,a.transport)

if __name__=='__main__':main()
