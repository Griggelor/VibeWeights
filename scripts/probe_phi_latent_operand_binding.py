"""Dev341: independent contextual operand representation diagnostic, no training or admission."""
import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

PINS = {
    'report.json': '62972bafb4124206201d01aeea630a6c0d98e3972b26cf37f0de66df30ef0ac6',
    'preheld.json': '3956615207f317834227062ef7574f42bcb1f220f20183a9cf94411bbf5e21f7',
    'cold.json': 'b2574b1e881fa7b0f411d675001c4f6ccc6fbebd489817f9a6c6613b324239d0',
}
SOURCE = 'd4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
# Field synonym relation is a declared diagnostic task, not a production alias policy.
FAMILIES = {
    'validation': (
        ('Almirel','Boskune',('arrival code','departure code'),('check-in code','check-out code'),('riva','nelo')),
        ('Caldavi','Dorunel',('shipping cost','purchase cost'),('delivery charge','buying price'),('toma','vasi')),
        ('Elvuron','Feskali',('outer color','inner color'),('exterior hue','interior hue'),('pavo','lira')),
        ('Grometi','Huvanek',('maximum speed','minimum speed'),('top velocity','lowest velocity'),('seno','daru')),
    ),
    'held': (
        ('Ildovar','Jemkori',('opening time','closing time'),('start hour','end hour'),('movi','kela')),
        ('Kervano','Lomseri',('sender address','recipient address'),('origin location','destination location'),('zavi','tero')),
        ('Mavulen','Norsaki',('birth date','death date'),('day of birth','day of passing'),('faro','benu')),
        ('Ostrelan','Pivonel',('front width','rear width'),('forward breadth','back breadth'),('dovi','sela')),
        ('Qemravi','Rostulen',('storage temperature','operating temperature'),('warehousing heat level','working heat level'),('gano','muri')),
        ('Selvori','Ternaku',('total weight','empty weight'),('gross mass','tare mass'),('navi','pelo')),
    ),
}
NATIVE = ('embedding','middle','late','final_state')
BASELINES = ('literal','lexical','embedding','final_state')
THRESHOLDS = tuple([-1.01, -0.5, 0.0] + [i/100 for i in range(5,100,5)] +
                   [.96,.97,.98,.99,.995,.999,1.00001])
RECORD_TEMPLATES = {
    'validation': ('Registry value: {value}. Owner: {name}. Field: {field}.',
                   'Stored value {value} belongs to {name}, property {field}.'),
    'held': ('The entry stores {value}; subject {name}; attribute {field}.',
             'Recorded item {value} is registered for {name} under {field}.'),
}
QUERY_TEMPLATES = {
    'validation': ('For {name}, report the {field}.','Find the {field} associated with {name}.'),
    'held': ('Which {field} is on file for {name}?','Look up {name}; I need the {field}.'),
}
COHORT = hashlib.sha256(json.dumps([FAMILIES, RECORD_TEMPLATES, QUERY_TEMPLATES,
    NATIVE, THRESHOLDS, PINS], sort_keys=True, separators=(',',':')).encode()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def span(text, value):
    start = text.find(value)
    require(start >= 0 and text.find(value,start+1) < 0, 'nonunique operand')
    return start, start+len(value)


def indices(text, offsets, bounds):
    start,end = bounds
    ids = [i for i,(a,b) in enumerate(offsets) if a < end and b > start]
    require(bool(ids), 'missing token span')
    require(all(any(a <= j < b for i,(a,b) in enumerate(offsets) if i in ids)
                for j in range(start,end) if not text[j].isspace()), 'incomplete token span')
    for i in ids:
        a,b = offsets[i]
        require(not text[a:min(b,start)].strip() if a<start else True, 'left token overlap')
        require(not text[max(a,end):b].strip() if b>end else True, 'right token overlap')
    return ids


def corpus(split):
    rows = []
    for family,(name,other,fields,aliases,values) in enumerate(FAMILIES[split]):
        records,queries = [],[]
        for e,entity in enumerate((name,other)):
            for f,field in enumerate(fields):
                for world in (0,1):
                    value=values[e^f^world]
                    template=RECORD_TEMPLATES[split][world]
                    text=template.format(value=value,name=entity,field=field)
                    records.append(dict(id=f'r{e}{f}{world}',entity=e,field=f,world=world,
                                        name=entity,phrase=field,text=text))
                for alias in (False,True):
                    phrase=aliases[f] if alias else field
                    template=QUERY_TEMPLATES[split][e^f]
                    text=template.format(name=entity,field=phrase)
                    queries.append(dict(id=f'q{e}{f}{int(alias)}',entity=e,field=f,alias=alias,
                                        name=entity,phrase=phrase,text=text))
        rows.append(dict(family=family,records=records,queries=queries))
    return rows


def preflight():
    seen_names,seen_phrases,seen_texts=set(),set(),set()
    for split,families in FAMILIES.items():
        for name,other,fields,aliases,values in families:
            require(len({name,other})==2 and not ({name,other}&seen_names),'entity overlap')
            seen_names.update((name,other))
            phrases=set(fields+aliases)
            require(len(phrases)==4 and not phrases&seen_phrases,'field overlap')
            seen_phrases.update(phrases)
            require(len(set(values))==2,'world values')
        for fam in corpus(split):
            require(len(fam['records'])==len(fam['queries'])==8,'cohort shape')
            for row in fam['records']+fam['queries']:
                require(row['text'] not in seen_texts,'duplicate input')
                seen_texts.add(row['text'])
                require(span(row['text'],row['name']) != span(row['text'],row['phrase']),'operand identity')
            for q in fam['queries']:
                require(sum(r['entity']==q['entity'] and r['field']==q['field'] for r in fam['records'])==2,
                        'matched worlds')
    return len(seen_texts)


def dependency(prior):
    for name,pin in PINS.items():
        require(sha(prior/name)==pin,'prior member '+name)
    r,p,c=(read(prior/n) for n in ('report.json','preheld.json','cold.json'))
    require(r['status']=='COMPLETED' and r['source_unchanged'] and c['cold_exact']
        and r['held']==c['held'] and r['validation']==p['validation'] and r['source']==p['source']==c['source']
        and r['source']['state_sha256']==SOURCE and r['preheld_sha256']==PINS['preheld.json']
        and r['training_steps']==p['training_steps']==c['training_steps']==0
        and not r['admission'] and not r['dev337_gate_waiver']
        and all(not x for gates in r['gates'].values() for x in gates.values()),'prior negative contract')
    return r['source']


def lexical(a,b):
    x,y=set(a.casefold().split()),set(b.casefold().split())
    return len(x&y)/len(x|y)


def calibrate(rows,mode,key):
    # Individual operand balanced accuracy; ties conservatively reject more.
    labels=[r[key+'_match'] for r in rows]
    pos=sum(labels);neg=len(labels)-pos
    require(pos and neg,'both classes')
    def score(t):
        preds=[r['scores'][mode][key]>=t for r in rows]
        return (sum(p and l for p,l in zip(preds,labels))/pos +
                sum(not p and not l for p,l in zip(preds,labels))/neg)/2
    return max(THRESHOLDS,key=lambda t:(score(t),t))


def summarize(rows,mode,thresholds):
    groups=defaultdict(list)
    for r in rows:
        scores=r['scores'][mode]
        entity=scores['entity']>=thresholds['entity']
        field=scores['field']>=thresholds['field']
        groups[(r['family'],r['query'],r['alias'])].append(
            (entity==r['entity_match'],field==r['field_match']))
    by_family=defaultdict(lambda:{'exact':[0,0],'alias':[0,0]})
    total={'exact':[0,0],'alias':[0,0]}
    for (family,_,alias),decisions in groups.items():
        require(len(decisions)==8,'all record/world counterfactuals required')
        passed=all(e and f for e,f in decisions)
        key='alias' if alias else 'exact'
        for counts in (total,by_family[str(family)]):
            counts[key][0]+=int(passed)
            counts[key][1]+=1
    return dict(total=total,families=dict(by_family))


def fraction(summary,key):
    a,b=summary['total'][key]
    return a/b


def absolute(summary):
    return all(fraction(summary,k)>=.875 for k in ('exact','alias')) and all(
        a/b>=.75 for f in summary['families'].values() for a,b in f.values())


def decide(validation):
    modes=('literal','lexical')+NATIVE
    thresholds={mode:{k:calibrate(validation,mode,k) for k in ('entity','field')} for mode in modes}
    summaries={m:summarize(validation,m,thresholds[m]) for m in modes}
    selected=max(('middle','late'), key=lambda m:(
        min(fraction(summaries[m],k) for k in ('exact','alias')),
        sum(fraction(summaries[m],k) for k in ('exact','alias'))))
    return dict(selected=selected,thresholds=thresholds,validation=summaries)


def scientific_gate(validation,held,decision):
    m=decision['selected']
    def passes(s):
        return absolute(s[m]) and all(fraction(s[m],'alias')-fraction(s[b],'alias')>=.125
                                     for b in BASELINES)
    return passes(decision['validation']) and passes(held)


def encode_operands(model,tok,row):
    import torch
    from probe_native_bootstrap_comparison import tensor_hash
    text=row['text']
    x=tok(text,add_special_tokens=False,return_offsets_mapping=True,return_tensors='pt')
    ids=x['input_ids']
    require(ids.shape[0]==1 and 1<=ids.shape[1]<=128 and bool(torch.all(x['attention_mask']==1)),
            'operand token budget')
    offsets=x['offset_mapping'][0].tolist()
    positions={k:indices(text,offsets,span(text,row[p])) for k,p in (('entity','name'),('field','phrase'))}
    require(not set(positions['entity'])&set(positions['field']),'overlapping operands')
    with torch.inference_mode():
        hidden=model.model(input_ids=ids,attention_mask=x['attention_mask'],
                           use_cache=False,output_hidden_states=True,return_dict=True).hidden_states
        require(len(hidden)==model.config.num_hidden_layers+1,'native hidden layer count')
        chosen={'embedding':hidden[0],'middle':hidden[len(hidden)//2],
                'late':hidden[-1],'final_state':hidden[-1]}
        vectors={}
        for mode,h in chosen.items():
            vectors[mode]={}
            for k,ix in positions.items():
                v=h[0,-1].float() if mode=='final_state' else h[0,ix].float().mean(0)
                require(bool(torch.isfinite(v).all()) and float(v.norm())>0,'finite operand state')
                vectors[mode][k]=torch.nn.functional.normalize(v,dim=0).clone()
    hashes={mode:{k:tensor_hash(v) for k,v in vs.items()} for mode,vs in vectors.items()}
    return vectors,dict(input_sha256=tensor_hash(ids),tokens=ids[0].tolist(),positions=positions,hashes=hashes)


def assess(model,tok,split):
    import torch
    records=[];features=[];calls=0
    for fam in corpus(split):
        vr,vq={},{}
        for rows,vectors in ((fam['records'],vr),(fam['queries'],vq)):
            for row in rows:
                vectors[row['id']],receipt=encode_operands(model,tok,row);calls+=1
                features.append(dict(family=fam['family'],**row,**receipt))
        for q in fam['queries']:
            for r in fam['records']:
                scores={}
                for mode in NATIVE:
                    scores[mode]={k:float(torch.dot(vq[q['id']][mode][k],vr[r['id']][mode][k]))
                                  for k in ('entity','field')}
                scores['literal']={'entity':float(q['name']==r['name']),'field':float(q['phrase']==r['phrase'])}
                scores['lexical']={'entity':lexical(q['name'],r['name']),'field':lexical(q['phrase'],r['phrase'])}
                require(all(math.isfinite(x) for v in scores.values() for x in v.values()),'finite scores')
                records.append(dict(family=fam['family'],query=q['id'],record=r['id'],alias=q['alias'],
                    world=r['world'],entity_match=q['entity']==r['entity'],field_match=q['field']==r['field'],scores=scores))
        print(split,fam['family'],calls,flush=True)
    require(calls==len(FAMILIES[split])*16,'native forward count')
    return dict(calls=calls,features=features,rows=records)


def run(out,prior):
    from probe_native_bootstrap_comparison import load_candidate,model_hash
    source=dependency(prior);preflight();out.mkdir(parents=True,exist_ok=False)
    r=dict(contract='dev341-independent-latent-operand-binding-v1',cohort=COHORT,training_steps=0,
           admission=False,dev337_gate_waiver=False,semantic_gain_pass=False,assimilation_pass=False)
    try:
        model,tok,info=load_candidate('phi',expected=source);r['source']=info
        v=assess(model,tok,'validation');d=decide(v['rows'])
        r.update(validation=v,decision=d)
        dump(out/'preheld.json',dict(cohort=COHORT,source=info,validation=v,decision=d,training_steps=0))
        r['preheld_sha256']=sha(out/'preheld.json')
        h=assess(model,tok,'held')
        summaries={m:summarize(h['rows'],m,t) for m,t in d['thresholds'].items()}
        unchanged=model_hash(model)==info['state_sha256'];require(unchanged,'source changed')
        r.update(status='COMPLETED',held=h,held_summaries=summaries,source_unchanged=unchanged,
                 diagnostic_pass=scientific_gate(v['rows'],summaries,d))
    except Exception as exc:
        r.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        dump(out/'report.json',r)


def cold(out,prior):
    from probe_native_bootstrap_comparison import load_candidate,model_hash
    source=dependency(prior);r=read(out/'report.json');p=read(out/'preheld.json')
    require(r['status']=='COMPLETED' and r['cohort']==p['cohort']==COHORT and
            r['source']==p['source']==source and r['preheld_sha256']==sha(out/'preheld.json')
            and r['validation']==p['validation'] and r['decision']==p['decision']==decide(p['validation']['rows']),
            'cold report binding')
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    h=assess(model,tok,'held');d=p['decision']
    summaries={m:summarize(h['rows'],m,t) for m,t in d['thresholds'].items()}
    exact=h==r['held'] and summaries==r['held_summaries'] and model_hash(model)==info['state_sha256']
    dump(out/'cold.json',dict(cold_exact=exact,held=h,held_summaries=summaries,source=info,training_steps=0))
    require(exact,'cold mismatch')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--phase',required=True,choices=('check','run','cold'))
    parser.add_argument('--prior',type=Path);parser.add_argument('--output',type=Path)
    a=parser.parse_args()
    if a.phase=='check':
        print(preflight());return
    require(a.prior is not None and a.output is not None,'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(341)
    (run if a.phase=='run' else cold)(a.output,a.prior)


if __name__=='__main__':
    main()

