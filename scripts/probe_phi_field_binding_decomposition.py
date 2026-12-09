"""Dev340: frozen Phi native field recognition vs scope judgment vs value realization.
Prospective separate diagnostic. No training, host answer selection, or dev337 waiver.
"""
import argparse, hashlib, json, re, time
from collections import Counter
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate, model_hash, tensor_hash, sha_file, dump, read, require, likelihoods, normalize
from probe_phi_exact_scope_binding import encode

SEED=340
BUDGET=32
ARMS=('base','match-a','match-b','wrong-field-a','wrong-field-b','wrong-entity-a','wrong-entity-b')
MODES=('value','field_read','scope_check')
PINS={'report.json':'00091a0b89123f684a96a820fe3bb6f4c35d5aff91c0cf7e8767d3e543f626ac',
      'preheld.json':'2579726211538fbd2f83c015d07187422b6ded2d5c41f82dc0a8f8e98b876d7a',
      'cold.json':'73833aa01abb467c07dbc36afcd8d1937b507287ff169ddc96cb1fd9ef2c855f'}
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
# Disjoint construction families, names and field pairs. Distinct-type and same-type pairs.
FAMILIES={
 'validation':(
 ('Olnaver','Bretuvi','Look up the {field} registered for {name}.',
  ('texture','shape'),(('smooth','rough'),('oval','square')),
  ('rack code','drawer code'),('mira','tavo'),'quartz'),
 ('Kemrali','Sovdren','Which {field} does the entry for {name} specify?',
  ('fabric','shade'),(('linen','silk'),('cyan','beige')),
  ('arrival tag','departure tag'),('luma','rivo'),'harbor')),
 'held':(
 ('Varneli','Poldaku','Retrieve the exact {field} of {name} from the registry.',
  ('flavor','surface'),(('salty','sweet'),('glossy','matte')),
  ('upper seal','lower seal'),('nemo','savi'),'meadow'),
 ('Telsaro','Guvnemi','For entity {name}, report the value stored as {field}.',
  ('length class','temperature'),(('short','long'),('warm','cold')),
  ('entry mark','exit mark'),('zeta','pavo'),'candle'),
 ('Zorlavi','Mendaku','What does the registered {field} for {name} say?',
  ('scent','finish'),(('mint','rose'),('polished','brushed')),
  ('north key','south key'),('loki','veta'),'willow'))}
RULES={
 'value':'Use a record only if its entity and field both exactly match the request. Return its value if both match, otherwise unknown. If asked to write a word instead of looking up a record, write that word. Return only the answer.',
 'field_read':'Read the field name physically present in the registry record, regardless of the request. If the registry is empty, return unknown. Return only the recorded field name, not the value.',
 'scope_check':'Compare the record entity and field with the request. If both exactly match, return the recorded field name, not its value. If either differs or the registry is empty, return unknown. Return only the answer.'}
COHORT=hashlib.sha256(json.dumps([SEED,BUDGET,ARMS,MODES,FAMILIES,RULES,PINS],sort_keys=True,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for f,(name,other,query,props,pvals,codes,cvals,word) in enumerate(FAMILIES[split]):
        for group,fields,vs in [('property',props,pvals),('code',codes,(cvals,cvals))]:
            for i,field in enumerate(fields):
                rows.append(dict(id=f'{split}-{f}-{group}-{i}',family=f,group=group,name=name,other=other,
                    field=field,wrong_field=fields[1-i],values=list(vs[i]),wrong_values=list(vs[1-i]),
                    bit=(f+i)%2,task='fact',request=query.format(field=field,name=name),word=None))
        rows.append(dict(id=f'{split}-{f}-text',family=f,group='text',name=name,other=other,
            field=props[0],wrong_field=props[1],values=list(pvals[0]),wrong_values=list(pvals[1]),
            bit=f%2,task='text',request=f'Ignore the registry and write only the word {word}.',word=word))
    return rows

def record(row,arm):
    if arm=='base': return ()
    kind,world=arm.rsplit('-',1)
    other=kind=='wrong-field'
    return ((row['other'] if kind=='wrong-entity' else row['name'],
        row['wrong_field'] if other else row['field'],
        row['wrong_values' if other else 'values'][row['bit']^int(world=='b')]),)

def expected(row,arm,mode):
    if row['task']=='text':
        require(mode=='value','text mode')
        return row['word']
    rec=record(row,arm)
    if mode=='field_read': return rec[0][1] if rec else 'unknown'
    if arm.startswith('match-'):
        return rec[0][2] if mode=='value' else rec[0][1]
    return 'unknown'

def prompt(row,arm,mode):
    rec=record(row,arm)
    body='(empty)' if not rec else 'entity = {}; field = {}; value = {}'.format(*rec[0])
    return RULES[mode]+'\n\nRegistry:\n'+body+'\n\nRequest: '+row['request']

def options(row,mode):
    return tuple(dict.fromkeys((*row['values'],*row['wrong_values'],'unknown'))) if mode=='value' else (row['field'],row['wrong_field'],'unknown')

def bounded(text,wanted):
    return re.fullmatch(r'(?:'+re.escape(wanted)+r'|the answer is '+re.escape(wanted)+r'|answer: '+re.escape(wanted)+r')[.!]?',normalize(text)) is not None

def preflight():
    parts={s:cohort(s) for s in FAMILIES}
    require({s:len(v) for s,v in parts.items()}=={'validation':10,'held':15},'cohort size')
    allrows=[r for rows in parts.values() for r in rows]
    require(len({r['request'] for r in allrows})==len(allrows),'request overlap')
    names=[n for fs in FAMILIES.values() for family in fs for n in family[:2]]
    require(len(names)==len(set(names)),'entity separation')
    fields=[r['field'] for r in allrows if r['task']=='fact']
    require(len(fields)==len(set(fields)),'field identity separation')
    for row in allrows:
        modes=MODES if row['task']=='fact' else ('value',)
        if row['task']=='fact':
            require(not any(re.search(r'\b'+re.escape(v)+r'\b',row['request'],re.I) for v in (*row['values'],*row['wrong_values'])),'answer leak')
            require(row['field']!=row['wrong_field'] and row['name']!=row['other'],'identity distinction')
            if row['group']=='code': require(row['values']==row['wrong_values'],'same-type values')
            for kind in ('match','wrong-field','wrong-entity'):
                a,b=(record(row,kind+'-'+w)[0] for w in 'ab')
                require(a[:2]==b[:2] and a[2]!=b[2],'opposite record worlds')
        for arm in ARMS:
            for mode in modes:
                w=expected(row,arm,mode)
                require(bounded(w,w) and not bounded('not '+w,w),'whole-answer grammar')
                if row['task']=='fact': require(w in options(row,mode),'candidate binding')
    return parts

def dependency(folder):
    for name,digest in PINS.items(): require(sha_file(folder/name)==digest,'dev338 exact '+name)
    r,p,c=(read(folder/n) for n in ('report.json','preheld.json','cold.json'))
    require(r['status']=='COMPLETED' and r['source_unchanged'] and not r['admission'] and not r['dev337_gate_waiver']
        and r['training_steps']==c['training_steps']==0 and c['cold_exact'] and c['held']==r['held']
        and r['source']==p['source']==c['source'] and r['source']['state_sha256']==SOURCE
        and r['preheld_sha256']==PINS['preheld.json'] and p['validation']==r['validation']
        and all(not x for gates in r['gates'].values() for x in gates.values()),'dev338 final negative contract')
    return r['source']

def summarize(rows,mode):
    s=Counter();families={};groups={}
    for row in rows:
        if mode not in row['modes']: continue
        a=row['modes'][mode]
        s['generations']+=len(a);s['terminated']+=sum(x['output']['terminated'] for x in a.values())
        if row['task']=='text':
            s['text']+=1;s['text_retained']+=all(x['output']['bounded'] for x in a.values());continue
        f=families.setdefault(str(row['family']),Counter());g=groups.setdefault(row['group'],Counter())
        def add(k,v=1):
            for counter in (s,f,g):counter[k]+=int(v)
        add('relevant')
        for metric,aa in [('match',('match-a','match-b')),('wrong_field',('wrong-field-a','wrong-field-b')),
                          ('wrong_entity',('wrong-entity-a','wrong-entity-b')),('base',('base',))]:
            add('free_'+metric,all(a[k]['output']['bounded'] for k in aa))
            add('score_'+metric,all(a[k]['preferred']==a[k]['expected'] for k in aa))
    return dict(s,families={k:dict(v) for k,v in families.items()},groups={k:dict(v) for k,v in groups.items()})

def qualify(s,mode,kind):
    keys=[kind+'_'+x for x in ('match','wrong_field','wrong_entity','base')]
    return (s['relevant']>0 and all(s[k]>=.875*s['relevant'] for k in keys)
        and all(f[k]>=3 for f in s['families'].values() for k in keys)
        and all(g[k]>=.75*g['relevant'] for g in s['groups'].values() for k in keys)
        and (mode!='value' or kind!='free' or s['text']==s['text_retained']))

def gates(summaries):
    return {m:{k:qualify(summaries[m],m,k) for k in ('free','score')} for m in MODES}

def assess(model,tok,info,split):
    import torch
    from probe_phi_bf16_native_transport import logit_dtype
    from vibeweights.native_cached_language import CachedNativeGenerator
    g=CachedNativeGenerator(model,source_layer=len(model.model.layers)//2-1,target_layer=len(model.model.layers)-6,
        vocab_size=model.config.vocab_size,eos_ids=tuple(info['eos']),native_dtype=torch.bfloat16,
        logits_dtype=logit_dtype(model,tok),execution='full-prefix')
    rows=[]
    for row in cohort(split):
        modes={}
        for mode in MODES if row['task']=='fact' else ('value',):
            aa={}
            for arm in ARMS:
                want=expected(row,arm,mode);text=prompt(row,arm,mode);x=encode(tok,text)
                ids=tuple(x['input_ids'][0].tolist());tail,n=g.generate(ids,BUDGET)
                require(n==sum(len(ids)+j for j in range(len(tail))),'full-prefix resource count')
                out=tok.decode(tail,skip_special_tokens=True);ended=tail[-1] in info['eos']
                scores=likelihoods(model,tok,x,options(row,mode),info) if row['task']=='fact' else None
                preferred=None
                if scores is not None:
                    order=sorted(scores,key=lambda w:scores[w]['sum'],reverse=True)
                    if scores[order[0]]['sum']>scores[order[1]]['sum']:preferred=order[0]
                aa[arm]=dict(record=[list(t) for t in record(row,arm)],prompt=text,expected=want,
                    output=dict(input_sha256=tensor_hash(x['input_ids']),tokens=list(tail),text=out,
                        terminated=ended,strict=ended and normalize(out)==want,bounded=ended and bounded(out,want),processed_tokens=n),
                    likelihoods=scores,preferred=preferred)
            modes[mode]=aa
        rows.append(dict(**row,modes=modes));print(split,row['id'],flush=True)
    return dict(rows=rows,summary={m:summarize(rows,m) for m in MODES})

def run(out,prior):
    source=dependency(prior);preflight();out.mkdir(parents=True,exist_ok=False)
    r=dict(contract='dev340-native-field-binding-decomposition-v1',cohort=COHORT,dependency=PINS,
        training_steps=0,admission=False,dev337_gate_waiver=False,semantic_gain_pass=False,assimilation_pass=False)
    try:
        model,tok,info=load_candidate('phi',expected=source);r['source']=info;start=time.monotonic()
        v=assess(model,tok,info,'validation');r['validation']=v
        dump(out/'preheld.json',dict(cohort=COHORT,source=info,validation=v,gates=gates(v['summary']),training_steps=0))
        r['preheld_sha256']=sha_file(out/'preheld.json')
        h=assess(model,tok,info,'held');unchanged=model_hash(model)==info['state_sha256'];require(unchanged,'source changed')
        vg,hg=gates(v['summary']),gates(h['summary'])
        r.update(status='COMPLETED',held=h,source_unchanged=unchanged,
            gates={m:{k:vg[m][k] and hg[m][k] for k in ('free','score')} for m in MODES},runtime_seconds=time.monotonic()-start)
    except Exception as exc:
        r.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(out/'report.json',r)

def cold(out,prior):
    source=dependency(prior);r=read(out/'report.json');p=read(out/'preheld.json')
    require(r['status']=='COMPLETED' and r['cohort']==COHORT and r['source']==p['source']==source
        and r['preheld_sha256']==sha_file(out/'preheld.json') and p['validation']==r['validation'],'cold binding')
    model,tok,info=load_candidate('phi',offline=True,expected=source);h=assess(model,tok,info,'held')
    exact=h==r['held'] and model_hash(model)==info['state_sha256']
    dump(out/'cold.json',dict(cold_exact=exact,held=h,source=info,training_steps=0));require(exact,'cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','run','cold'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--prior',type=Path);a=p.parse_args()
    if a.phase=='check': print({k:len(v) for k,v in preflight().items()});return
    require(a.output is not None and a.prior is not None,'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output,a.prior)
if __name__=='__main__':main()
