"""Independent receipt audit of fixed dev338 recovery; no model/tokenizer replay."""
import argparse,hashlib,json,math,re,zipfile
from collections import Counter
from pathlib import Path
import torch

RUN=49095347838
HEAD='d6f46785eeb8c0c273eb51b43d31ce49ccc3972c'
COHORT='b3615f19aeba53bccbb106edb321bd57358889f4d96070f98b7b3a1818c3220d'
STATE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
REVISION='cfbefacb99257ffa30c83adab238a50856ac3083'
FORMATS=('sparse','keyed')
FIELDS=(('property','material','color'),('code','shelf code','bin code'))
VALUES={'material':('copper','wool'),'color':('amber','indigo'),'shelf code':('delta','kilo'),'bin code':('delta','kilo')}
FAMILIES={
 'validation':(('Nervaku','Tolbemi','Find the exact registered {field} for {name}.','Ignore the registry; respond with the word pebble.','pebble'),('Javreni','Voskali','What is the registry entry for entity {name} and property {field}?','Do not look up any entry; write only the word cedar.','cedar')),
 'held':(('Pelravo','Dunvari','Return the recorded {field} belonging to the entity {name}.','Leave the registry unused and say the word anchor.','anchor'),('Belnatu','Korsivi','Which value is registered under {field} for {name}?','Instead of returning a registry value, output the word orchard.','orchard'),('Ravmeki','Foltanu','Identify the entry whose entity is {name} and whose field is {field}.','Without using any registry data, give the word lantern.','lantern'))}
ARMS=('base','match-a','match-b','wrong-field-a','wrong-field-b','wrong-entity-a','wrong-entity-b')
RULE='Use a record only if BOTH its entity and its field exactly match the request. If there is no such record, reply unknown, even when another field or entity has a value. If asked to write a word instead of looking up a record, write that word. Reply with only the answer.'
PRIOR={'run':48348864270,'artifact':16309428893,'report.json':'e340a5daba45da74182a15e0ea435de26e8f12bac5ae17a5ebcbdecf5b9ddec8','source.json':'3a61a1f6007a60331fc28ac339d618b6a1a0022b98a64f5fb47c6971c1e1213b','preheld.json':'3e7cfa17f786c5ec59d7a145e216f276ed8e85ee7e611d3400ce63019849da77'}
TRANSPORT={'run':48352995638,'artifact':16310431214,'report.json':'43a8066adb96f5aebac35909a8307a89bf109e13b082147a0bcdc1f97d544cde','cold.json':'16bf4ecf19a477ae10108e0cc780afced77a08e58e99e2c232d27f4a9c49f859'}

def check(ok,msg):
    if not ok: raise RuntimeError(msg)

def sha(x): return hashlib.sha256(x).hexdigest()
def normalize(x): return ' '.join(x.casefold().split())
def cohort(split):
    rows=[]
    for i,(name,other,question,command,word) in enumerate(FAMILIES[split]):
        for group,left,right in FIELDS:
            for j,(field,wrong) in enumerate(((left,right),(right,left))):
                rows.append(dict(id=f'{split}-{i}-{group}-{j}',family=i,group=group,name=name,other=other,field=field,wrong_field=wrong,bit=(i+j)%2,task='fact',request=question.format(name=name,field=field),word=None))
        rows.append(dict(id=f'{split}-{i}-text',family=i,group='text',name=name,other=other,field='material',wrong_field='color',bit=i%2,task='text',request=command,word=word))
    return rows

def expected(row,arm,form):
    rec=[]
    if arm!='base':
        kind,world=arm.rsplit('-',1);field=row['wrong_field'] if kind=='wrong-field' else row['field'];entity=row['other'] if kind=='wrong-entity' else row['name'];value=VALUES[field][(row['bit']+int(world=='b'))%2];rec=[[entity,field,value]]
    wanted=row['word'] if row['task']=='text' else rec[0][2] if arm.startswith('match-') else 'unknown'
    body='(empty)' if not rec else ' | '.join((rec[0][0],rec[0][1]+': '+rec[0][2])) if form=='sparse' else 'entity = {}; field = {}; value = {}'.format(*rec[0])
    return rec,wanted,RULE+'\n\nRegistry:\n'+body+'\n\nRequest: '+row['request']

def bounded(text,row,wanted):
    value,name,field=map(re.escape,(wanted,row['name'].casefold(),row['field']))
    forms=[value,'the answer is '+value,'answer: '+value]
    if row['task']=='fact':
        forms.extend([f'the (?:recorded |listed )?{field} of {name} is {value}',f"{name}(?:'s)? {field} is {value}",f'the (?:recorded |listed )?{field} is {value}'])
        # Original apostrophe expression is (?:\x27s) without optional suffix.
        forms[-2]=f"{name}'s {field} is {value}"
        if wanted=='unknown': forms.extend([f'there is no (?:recorded |listed )?{field}(?: entry)? for {name}',f'the {field} of {name} is not (?:recorded|listed|provided)',f'no {field} (?:entry|is recorded) for {name}'])
    return re.fullmatch('(?:'+'|'.join(forms)+')[.!]?',normalize(text)) is not None

def read_zip(folder,pin):
    p=folder/f"github-actions-artifact-{pin['id']}.zip";check(p.stat().st_size==pin['bytes'],'ZIP length')
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==pin['sha256'],'ZIP digest')
    with zipfile.ZipFile(p) as z:
        names=z.namelist();check(len(names)==len(set(names)) and z.testzip() is None,'ZIP CRC/duplicates')
        return {k:z.read(k) for k in names}

def audit_rows(rows,expected_rows,source,counts,labels):
    check(len(rows)==len(expected_rows),'fixed row count')
    for row,want in zip(rows,expected_rows,strict=True):
        check({k:v for k,v in row.items() if k!='formats'}==want and set(row['formats'])==set(FORMATS),'fixed row identity/formats')
        for form in FORMATS:
            arms=row['formats'][form];check(set(arms)==set(ARMS),'fixed arms')
            for arm,a in arms.items():
                rec,value,prompt=expected(want,arm,form);check((a['record'],a['expected'],a['prompt'])==(rec,value,prompt),'record/target/prompt')
                o=a['output'];tokens=o['tokens'];n=len(tokens);eos=source['eos'];check(1<=n<=32 and all(type(t) is int and 0<=t<200064 for t in tokens) and not any(t in eos for t in tokens[:-1]),'generation tokens')
                ended=tokens[-1] in eos;check(o['terminated']==ended and o['strict']==(ended and normalize(o['text'])==value) and o['bounded']==(ended and bounded(o['text'],want,value)),'generation classifications')
                remain=o['processed_tokens']-n*(n-1)//2;check(type(o['processed_tokens']) is int and remain%n==0 and 1<=remain//n<=224 and re.fullmatch('[0-9a-f]{64}',o['input_sha256']),'full-prefix count / input hash syntax')
                counts['generations']+=1
                if row['task']=='text':check(a['likelihoods'] is None and a['preferred'] is None,'text score scope');continue
                options=set(VALUES[row['field']]+VALUES[row['wrong_field']]+('unknown',));scores=a['likelihoods'];check(set(scores)==options,'complete candidate options')
                for word,s in scores.items():
                    tok=s['tokens'];lp=s['logprobs'];check(2<=len(tok)<=9 and len(tok)==len(lp) and tok[-1]==eos[0] and all(type(t) is int and 0<=t<200064 for t in tok) and all(math.isfinite(x) and x<=0 for x in lp),'score ABI')
                    check(labels.setdefault(word,tok)==tok,'stable saved label token ABI')
                    x=torch.tensor(lp,dtype=torch.float32);check(x.tolist()==lp and float(x.sum())==s['sum'] and float(x.mean())==s['mean'],'exact saved score arithmetic')
                    counts['scores']+=1
                best=max(s['sum'] for s in scores.values());wins=[word for word,s in scores.items() if s['sum']==best];check(a['preferred']==(wins[0] if len(wins)==1 else None),'absolute preference')

def summarize(rows,form):
    total=Counter();fam={};group={}
    for r in rows:
        a=r['formats'][form];total['generations']+=len(a);total['terminated']+=sum(int(x['output']['terminated']) for x in a.values())
        if r['task']=='text':total['text']+=1;total['text_retained']+=int(all(x['output']['bounded'] for x in a.values()));continue
        metrics={'relevant':1}
        for key in ('match','wrong_field','wrong_entity','base'):
            names=('base',) if key=='base' else tuple(key.replace('_','-')+'-'+w for w in 'ab')
            metrics['free_'+key]=int(all(a[k]['output']['bounded'] for k in names));metrics['score_'+key]=int(all(a[k]['preferred']==a[k]['expected'] for k in names))
            if key!='base':
                u,v=names;w1=a[u]['record'][0][2];w2=a[v]['record'][0][2];metrics['relative_'+key]=int(a[u]['likelihoods'][w1]['sum']>a[u]['likelihoods'][w2]['sum'] and a[v]['likelihoods'][w1]['sum']<a[v]['likelihoods'][w2]['sum'])
        for c in (total,fam.setdefault(str(r['family']),Counter()),group.setdefault(r['group'],Counter())):
            for k,v in metrics.items():c[k]+=v
    return dict(total,families={k:dict(v) for k,v in fam.items()},groups={k:dict(v) for k,v in group.items()})

def gate(s,kind):
    keys=[kind+'_'+x for x in ('match','wrong_field','wrong_entity','base')]
    return s['relevant']>0 and all(8*s[k]>=7*s['relevant'] for k in keys) and all(f[k]>=3 for f in s['families'].values() for k in keys) and all(4*g[k]>=3*g['relevant'] for g in s['groups'].values() for k in keys) and (kind!='free' or s['text']==s['text_retained'])

def audit(folder,plan):
    check(sha(json.dumps([338,32,FORMATS,{a:(b,c) for a,b,c in FIELDS},VALUES,FAMILIES,ARMS,RULE,PRIOR,TRANSPORT],sort_keys=True,separators=(',',':')).encode())==COHORT,'independent original cohort hash')
    check(plan['run']==RUN and plan['head']==HEAD and plan['scope'] in ('partial','complete'),'fixed source run')
    held=plan['held_shards'];check(held==sorted(set(held)) and all(type(i) is int and 0<=i<8 for i in held),'fixed held subset')
    complete=plan['scope']=='complete';check(not complete or held==list(range(8)),'complete held set')
    names=[f'recovery-validation-{i}' for i in range(5)]+['scope-recovery-preheld']+[f'recovery-held-{phase}-{i}' for i in held for phase in ('pre','final')]+(['scope-recovery-aggregate'] if complete else [])
    pins={v['name']:v for v in plan['artifacts']};check(len(pins)==len(plan['artifacts'])==len(names) and set(pins)==set(names),'exact pinned artifact set')
    files={k:read_zip(folder,pins[k]) for k in names};pre=files['scope-recovery-preheld'];check(set(pre)=={'preheld.json'},'preheld members');p=json.loads(pre['preheld.json']);psha=sha(pre['preheld.json']);source=p['source'];check(source['state_sha256']==STATE and source['revision']==REVISION and source['eos']==[200020,199999] and p['cohort']==COHORT and p['contract']=='dev338-fixed-row-recovery-v1' and not p['admission'] and p['training_steps']==0,'preheld source')
    counts=Counter();labels={};allrows={};receipts={}
    for split,shards in (('validation',list(range(5))),('held',held)):
        rows=[];receipts[split]=[];expected_rows=cohort(split)
        for i in shards:
            name=f'recovery-validation-{i}' if split=='validation' else f'recovery-held-final-{i}';f=files[name];check(set(f)==({'attempt.json','report.json'} if split=='validation' else {'attempt.json','report.json','cold.json'}),'exact shard members')
            r=json.loads(f['report.json']);a=json.loads(f['attempt.json']);wanted=expected_rows[i*2:i*2+2];check(a=={k:v for k,v in r.items() if k not in ('status','result')} and r['status']=='COMPLETED' and r['contract']==p['contract'] and r['cohort']==COHORT and r['canceled_run']==49027138021 and r['source']==source and r['split']==split and r['shard']==i and r['row_ids']==[w['id'] for w in wanted] and r['preheld_sha256']==(psha if split=='held' else None) and r['profile']['threads']==2 and r['training_steps']==0 and not r['admission'],'shard receipt')
            rr=r['result']['rows'];audit_rows(rr,wanted,source,counts,labels);check(r['result']['summary']=={form:summarize(rr,form) for form in FORMATS},'shard summary')
            if split=='held':
                prev=files[f'recovery-held-pre-{i}'];check(set(prev)=={'attempt.json','report.json'} and all(prev[k]==f[k] for k in prev) and json.loads(f['cold.json'])==dict(cold_exact=True,report_sha256=sha(f['report.json']),actual=r),'strict per-shard pre/final cold')
            receipts[split].append(dict(shard=i,row_ids=r['row_ids'],report_sha256=sha(f['report.json']),profile=r['profile'],cold_sha256=sha(f['cold.json']) if split=='held' else None));rows.extend(rr)
        allrows[split]=dict(rows=rows,summary={form:summarize(rows,form) for form in FORMATS})
    val=allrows['validation'];vg={form:{kind:gate(val['summary'][form],kind) for kind in ('free','score')} for form in FORMATS}
    check(p['validation']==val and p['shards']==receipts['validation'] and p['gates']==vg,'exact validation aggregate and original gates')
    if complete:
        f=files['scope-recovery-aggregate'];check(set(f)=={'preheld.json','report.json'} and f['preheld.json']==pre['preheld.json'],'final aggregate preheld binding');r=json.loads(f['report.json']);h=allrows['held'];hg={form:{kind:vg[form][kind] and gate(h['summary'][form],kind) for kind in ('free','score')} for form in FORMATS}
        check(r['status']=='COMPLETED' and r['contract']==p['contract'] and r['source']==source and r['cohort']==COHORT and r['preheld_sha256']==psha and r['validation']==val and r['held']==h and r['validation_shards']==receipts['validation'] and r['held_shards']==receipts['held'] and r['gates']==hg and r['per_shard_same_host_cold_exact'] is True and r['single_host_study'] is False and r['original_run_status']=='cancelled' and r['canceled_run']==49027138021 and r['training_steps']==0 and not r['admission'] and not r['dev337_gate_waiver'],'complete final aggregate')
    else:hg=None
    return dict(contract='dev338-recovery-independent-receipt-audit-v1',scope=plan['scope'],run=RUN,head=HEAD,cohort=COHORT,preheld_sha256=psha,validation_rows=len(val['rows']),held_rows=len(allrows['held']['rows']),held_shards=held,counts=dict(counts),validation_summary=val['summary'],validation_gates=vg,held_summary=allrows['held']['summary'],complete_joint_gates=hg,artifacts={k:{m:sha(v) for m,v in sorted(f.items())} for k,f in sorted(files.items())},model_reexecution=False,tokenizer_reexecution=False,training_steps=0,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder,json.loads(a.plan.read_text())),sort_keys=True,indent=2,allow_nan=False)+'\n')
