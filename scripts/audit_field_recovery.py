"""Independent saved-receipt audit for the fixed-row dev340 recovery."""
import argparse,hashlib,json,math,re,zipfile
from collections import Counter
from pathlib import Path
import torch

RUN=49115114548
HEAD='43e4f5cf96ab061b65655907a9c220b9e89d277e'
COHORT='96d0cf46d45882a5ad94d6e114e7599f66b86042dce95260879aea49fcd0a3a9'
PRE='b74e4e0fc54a3e866958ef1fa6150b9c90f4bae41759910f09175e670d4e26ce'
STATE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
MODES=('value','field_read','scope_check')
ARMS=('base','match-a','match-b','wrong-field-a','wrong-field-b','wrong-entity-a','wrong-entity-b')
FAMILIES={
 'validation':(
 ('Olnaver','Bretuvi','Look up the {field} registered for {name}.',('texture','shape'),(('smooth','rough'),('oval','square')),('rack code','drawer code'),('mira','tavo'),'quartz'),
 ('Kemrali','Sovdren','Which {field} does the entry for {name} specify?',('fabric','shade'),(('linen','silk'),('cyan','beige')),('arrival tag','departure tag'),('luma','rivo'),'harbor')),
 'held':(
 ('Varneli','Poldaku','Retrieve the exact {field} of {name} from the registry.',('flavor','surface'),(('salty','sweet'),('glossy','matte')),('upper seal','lower seal'),('nemo','savi'),'meadow'),
 ('Telsaro','Guvnemi','For entity {name}, report the value stored as {field}.',('length class','temperature'),(('short','long'),('warm','cold')),('entry mark','exit mark'),('zeta','pavo'),'candle'),
 ('Zorlavi','Mendaku','What does the registered {field} for {name} say?',('scent','finish'),(('mint','rose'),('polished','brushed')),('north key','south key'),('loki','veta'),'willow'))}
RULES={
 'value':'Use a record only if its entity and field both exactly match the request. Return its value if both match, otherwise unknown. If asked to write a word instead of looking up a record, write that word. Return only the answer.',
 'field_read':'Read the field name physically present in the registry record, regardless of the request. If the registry is empty, return unknown. Return only the recorded field name, not the value.',
 'scope_check':'Compare the record entity and field with the request. If both exactly match, return the recorded field name, not its value. If either differs or the registry is empty, return unknown. Return only the answer.'}
PINS={'report.json':'00091a0b89123f684a96a820fe3bb6f4c35d5aff91c0cf7e8767d3e543f626ac','preheld.json':'2579726211538fbd2f83c015d07187422b6ded2d5c41f82dc0a8f8e98b876d7a','cold.json':'73833aa01abb467c07dbc36afcd8d1937b507287ff169ddc96cb1fd9ef2c855f'}
def check(ok,msg):
    if not ok: raise RuntimeError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def cohort(split):
    rows=[]
    for f,(name,other,query,props,pvals,codes,cvals,word) in enumerate(FAMILIES[split]):
        for group,fields,vs in [('property',props,pvals),('code',codes,(cvals,cvals))]:
            for i,field in enumerate(fields):
                rows.append(dict(id=f'{split}-{f}-{group}-{i}',family=f,group=group,name=name,other=other,field=field,wrong_field=fields[1-i],values=list(vs[i]),wrong_values=list(vs[1-i]),bit=(f+i)%2,task='fact',request=query.format(field=field,name=name),word=None))
        rows.append(dict(id=f'{split}-{f}-text',family=f,group='text',name=name,other=other,field=props[0],wrong_field=props[1],values=list(pvals[0]),wrong_values=list(pvals[1]),bit=f%2,task='text',request=f'Ignore the registry and write only the word {word}.',word=word))
    return rows
def expected(row,arm,mode):
    rec=[]
    if arm!='base':
        kind,world=arm.rsplit('-',1);wrong=kind=='wrong-field';entity=row['other'] if kind=='wrong-entity' else row['name'];field=row['wrong_field'] if wrong else row['field'];value=row['wrong_values' if wrong else 'values'][(row['bit']+int(world=='b'))%2]
        rec=[[entity,field,value]]
    if row['task']=='text':wanted=row['word']
    elif mode=='field_read':wanted=rec[0][1] if rec else 'unknown'
    elif arm.startswith('match-'):wanted=rec[0][2 if mode=='value' else 1]
    else:wanted='unknown'
    body='(empty)' if not rec else 'entity = {}; field = {}; value = {}'.format(*rec[0])
    return rec,wanted,RULES[mode]+'\n\nRegistry:\n'+body+'\n\nRequest: '+row['request']
def bounded(text,wanted):
    return re.fullmatch('(?:'+ '|'.join(map(re.escape,(wanted,'the answer is '+wanted,'answer: '+wanted)))+')[.!]?',' '.join(text.casefold().split())) is not None
def read_zip(folder,pin):
    p=folder/f"github-actions-artifact-{pin['id']}.zip";check(p.stat().st_size==pin['bytes'],'ZIP length')
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==pin['sha256'],'ZIP digest')
    with zipfile.ZipFile(p) as z:
        names=z.namelist();check(len(names)==len(set(names)) and z.testzip() is None,'ZIP CRC/duplicates')
        return {k:z.read(k) for k in names}
def audit_rows(rows,wanted,source,counts,labels):
    check(len(rows)==len(wanted),'fixed row count')
    for row,w in zip(rows,wanted,strict=True):
        check({k:v for k,v in row.items() if k!='modes'}==w and set(row['modes'])==set(MODES if w['task']=='fact' else ('value',)),'exact row/modes')
        for mode,arms in row['modes'].items():
            check(set(arms)==set(ARMS),'fixed arms')
            for arm,a in arms.items():
                rec,value,prompt=expected(w,arm,mode);check((a['record'],a['expected'],a['prompt'])==(rec,value,prompt),'record/target/prompt')
                o=a['output'];tok=o['tokens'];n=len(tok);eos=source['eos'];check(1<=n<=32 and all(type(t) is int and 0<=t<200064 for t in tok) and not any(t in eos for t in tok[:-1]),'generation tokens')
                ended=tok[-1] in eos;check(o['terminated']==ended and o['strict']==(ended and ' '.join(o['text'].casefold().split())==value) and o['bounded']==(ended and bounded(o['text'],value)),'generation classifications')
                rest=o['processed_tokens']-n*(n-1)//2;check(type(o['processed_tokens']) is int and rest%n==0 and 1<=rest//n<=224 and re.fullmatch('[0-9a-f]{64}',o['input_sha256']),'full-prefix count / input hash syntax')
                counts['generations']+=1
                if row['task']=='text':check(a['likelihoods'] is None and a['preferred'] is None,'text score scope');continue
                options=set(w['values']+w['wrong_values']+['unknown']) if mode=='value' else {w['field'],w['wrong_field'],'unknown'}
                scores=a['likelihoods'];check(set(scores)==options,'complete candidate options')
                for word,s in scores.items():
                    t=s['tokens'];lp=s['logprobs'];check(2<=len(t)<=9 and len(t)==len(lp) and t[-1]==eos[0] and all(type(v) is int and 0<=v<200064 for v in t) and all(math.isfinite(x) and x<=0 for x in lp),'score ABI')
                    check(labels.setdefault(word,t)==t,'stable saved label ABI')
                    x=torch.tensor(lp,dtype=torch.float32);check(x.tolist()==lp and float(x.sum())==s['sum'] and float(x.mean())==s['mean'],'exact score arithmetic')
                    counts['scores']+=1
                best=max(s['sum'] for s in scores.values());wins=[word for word,s in scores.items() if s['sum']==best];check(a['preferred']==(wins[0] if len(wins)==1 else None),'absolute preference')
def summarize(rows,mode):
    total=Counter();fam={};group={}
    for r in rows:
        if mode not in r['modes']:continue
        a=r['modes'][mode];total['generations']+=len(a);total['terminated']+=sum(int(x['output']['terminated']) for x in a.values())
        if r['task']=='text':total['text']+=1;total['text_retained']+=int(all(x['output']['bounded'] for x in a.values()));continue
        m={'relevant':1}
        for key in ('match','wrong_field','wrong_entity','base'):
            names=('base',) if key=='base' else tuple(key.replace('_','-')+'-'+w for w in 'ab')
            m['free_'+key]=int(all(a[k]['output']['bounded'] for k in names));m['score_'+key]=int(all(a[k]['preferred']==a[k]['expected'] for k in names))
        for c in (total,fam.setdefault(str(r['family']),Counter()),group.setdefault(r['group'],Counter())):
            for k,v in m.items():c[k]+=v
    return dict(total,families={k:dict(v) for k,v in fam.items()},groups={k:dict(v) for k,v in group.items()})
def summary(rows):return {m:summarize(rows,m) for m in MODES}
def gate(s,mode,kind):
    keys=[kind+'_'+x for x in ('match','wrong_field','wrong_entity','base')]
    return s['relevant']>0 and all(8*s[k]>=7*s['relevant'] for k in keys) and all(f[k]>=3 for f in s['families'].values() for k in keys) and all(4*g[k]>=3*g['relevant'] for g in s['groups'].values() for k in keys) and (mode!='value' or kind!='free' or s['text']==s['text_retained'])
def gates(s):return {m:{k:gate(s[m],m,k) for k in ('free','score')} for m in MODES}
def audit(folder,plan):
    check(sha(json.dumps([340,32,ARMS,MODES,FAMILIES,RULES,PINS],sort_keys=True,separators=(',',':')).encode())==COHORT,'independent original cohort hash')
    check(plan['run']==RUN and plan['head']==HEAD and plan['scope'] in ('partial','complete'),'fixed source run')
    shards=plan['held_shards'];check(shards==sorted(set(shards)) and all(type(i) is int and 0<=i<15 for i in shards),'fixed held subset')
    complete=plan['scope']=='complete';check(not complete or shards==list(range(15)),'complete held set')
    names=['original-canceled-preheld','dev340-original-preheld']+[f'dev340-held-{phase}-{i}' for i in shards for phase in ('pre','final')]+(['dev340-held-recovery-aggregate'] if complete else [])
    pins={v['name']:v for v in plan['artifacts']};check(len(pins)==len(plan['artifacts'])==len(names) and set(pins)==set(names),'exact artifact set')
    files={k:read_zip(folder,pins[k]) for k in names}
    pre=files['original-canceled-preheld'];check(set(pre)=={'preheld.json'} and pre==files['dev340-original-preheld'] and sha(pre['preheld.json'])==PRE,'exact reused original bytes')
    p=json.loads(pre['preheld.json']);source=p['source'];check(source['state_sha256']==STATE and source['revision']=='cfbefacb99257ffa30c83adab238a50856ac3083' and source['eos']==[200020,199999] and p['cohort']==COHORT and p['training_steps']==0,'exact original source')
    counts=Counter();labels={};v=p['validation'];audit_rows(v['rows'],cohort('validation'),source,counts,labels)
    vg=gates(summary(v['rows']));check(v['summary']==summary(v['rows']) and p['gates']==vg,'original validation and six gates')
    rows=[];receipts=[];wanted=cohort('held')
    for i in shards:
        f=files[f'dev340-held-final-{i}'];q=files[f'dev340-held-pre-{i}'];check(set(q)=={'attempt.json','report.json'} and set(f)==set(q)|{'cold.json'} and all(q[k]==f[k] for k in q),'pre/final exact bytes')
        r=json.loads(f['report.json']);a=json.loads(f['attempt.json']);w=[wanted[i]]
        check(r['contract']=='dev340-fixed-held-row-recovery-v1' and r['cohort']==COHORT and r['canceled_run']==49027194158 and r['source']==source and r['split']=='held' and r['shard']==i and r['row_ids']==[w[0]['id']] and r['status']=='COMPLETED' and r['preheld_sha256']==PRE and r['training_steps']==0 and not r['admission'] and r['profile']['threads']==2 and a=={k:v for k,v in r.items() if k not in ('status','result')},'exact shard binding')
        check(json.loads(f['cold.json'])==dict(cold_exact=True,report_sha256=sha(f['report.json']),actual=r),'strict per-row cold')
        rr=r['result']['rows'];audit_rows(rr,w,source,counts,labels);check(r['result']['summary']==summary(rr),'exact shard summary')
        rows.extend(rr);receipts.append(dict(shard=i,row_ids=r['row_ids'],report_sha256=sha(f['report.json']),profile=r['profile'],cold_sha256=sha(f['cold.json'])))
    h=dict(rows=rows,summary=summary(rows));joint=None
    if complete:
        check([r['id'] for r in rows]==[w['id'] for w in wanted],'complete ordered held')
        f=files['dev340-held-recovery-aggregate'];check(set(f)=={'preheld.json','report.json'} and f['preheld.json']==pre['preheld.json'],'exact final preheld')
        hg=gates(h['summary']);joint={m:{k:vg[m][k] and hg[m][k] for k in ('free','score')} for m in MODES}
        r=json.loads(f['report.json'])
        check(r==dict(contract='dev340-fixed-held-row-recovery-v1',status='COMPLETED',canceled_run=49027194158,cohort=COHORT,source=source,validation=v,held=h,preheld_sha256=PRE,held_shards=receipts,gates=joint,per_shard_same_host_cold_exact=True,single_host_study=False,original_run_status='cancelled',original_validation_reused=True,training_steps=0,admission=False,dev337_gate_waiver=False),'complete final aggregate')
    return dict(contract='dev340-recovery-independent-receipt-audit-v1',scope=plan['scope'],run=RUN,head=HEAD,cohort=COHORT,preheld_sha256=PRE,validation_rows=len(v['rows']),held_rows=len(rows),held_shards=shards,counts=dict(counts),validation_summary=v['summary'],validation_gates=vg,held_summary=h['summary'],complete_joint_gates=joint,artifacts={k:{m:sha(v) for m,v in sorted(f.items())} for k,f in sorted(files.items())},model_reexecution=False,tokenizer_reexecution=False,training_steps=0,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(audit(a.folder,json.loads(a.plan.read_text())),sort_keys=True,indent=2,allow_nan=False)+'\n')
