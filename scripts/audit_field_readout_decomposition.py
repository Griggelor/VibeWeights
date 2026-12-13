"""Post hoc dev340 readout decomposition from complete audited saved receipts only."""
import argparse,hashlib,json,zipfile
from collections import Counter
from pathlib import Path

CONTRACT='dev451-saved-field-readout-decomposition-v1'
PINS={16683051991:('88b156692c566ae4d304783971a53e203cb458c3a1c68a12f9d5e50d8a07a564','report.json','24ab6ae3fcc1ec0933cd7a014a0cef20bd82292fd1346589339e5b669a23b667'),16684467097:('8e3ee90b7d2b4ba82a2e3bf3d25e23baef8468c9e6a900c2617b02217e450344','audit.json','2c38c889ba2796c28ae477ce64682f140b0300c8cb8a85e0e3bd16a4794b3536')}
MODES=('field_read','scope_check','value')
ARMS=('base','match-a','match-b','wrong-field-a','wrong-field-b','wrong-entity-a','wrong-entity-b')
METRICS=('total','free_and_score','free_only','score_only','neither','free_error_first_differs_canonical','free_error_first_equals_canonical','free_error_record_value_text','free_error_requested_field_text','free_error_physical_field_text','free_error_unknown_text','candidate_first_unique_expected','score_only_outside_first_candidates','score_only_expected_first_unique_best','score_only_other_candidate_first','score_only_expected_first_tie')
def check(ok,msg):
    if not ok:raise RuntimeError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(folder,id):
    p=folder/f'github-actions-artifact-{id}.zip';outer,name,inner=PINS[id]
    with p.open('rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==outer,'exact original ZIP')
    with zipfile.ZipFile(p) as z:
        wanted={'preheld.json','report.json'} if id==16683051991 else {'audit.json'}
        check(len(z.namelist())==len(wanted) and set(z.namelist())==wanted and z.testzip() is None,'exact member set and CRC')
        b=z.read(name);check(sha(b)==inner,'exact original member')
    return json.loads(b)
def counts(a,row):
    o=a['output'];ls=a['likelihoods'];expected=a['expected'];t=ls[expected]['tokens'];actual=o['tokens'];record=a['record']
    check(o['terminated'] and bool(actual) and bool(t) and type(o['bounded']) is bool,'original generation receipt')
    scores={w:v['sum'] for w,v in ls.items()};top=max(scores.values());best=[w for w,s in scores.items() if s==top]
    check(a['preferred']==(best[0] if len(best)==1 else None),'complete sequence candidate preference')
    first={}
    for v in ls.values():
        x,y=v['tokens'][0],v['logprobs'][0];check(first.setdefault(x,y)==y,'same candidate first token has same saved probability')
    f=o['bounded'];s=a['preferred']==expected;err=not f;only=s and err;diff=actual[0]!=t[0];unique=first[t[0]]==max(first.values()) and sum(x==first[t[0]] for x in first.values())==1
    text=o['text'].strip().casefold().rstrip('.!')
    return Counter(dict(zip(METRICS,map(int,(1,f and s,f and not s,only,not f and not s,err and diff,err and not diff,err and bool(record and text==record[0][2]),err and text==row['field'],err and bool(record and text==record[0][1]),err and text=='unknown',unique,only and actual[0] not in first,only and unique,only and actual[0] in first and diff,only and sum(x==first[t[0]] for x in first.values())>1)),strict=True)))
def decompose(r,a):
    check(r['contract']=='dev340-fixed-held-row-recovery-v1' and r['status']=='COMPLETED' and r['per_shard_same_host_cold_exact'] and not r['single_host_study'] and r['training_steps']==0 and not r['admission'],'original complete recovery')
    check(a['contract']=='dev340-recovery-independent-receipt-audit-v1' and a['scope']=='complete' and a['validation_rows']==10 and a['held_rows']==15 and a['counts']==dict(generations=455,scores=1400) and a['complete_joint_gates']==r['gates'] and all(not v for g in r['gates'].values() for v in g.values()),'complete independent original audit and negative gates')
    result={};all_counts=Counter();text_count=0;score_count=0
    for split,size in (('validation',10),('held',15)):
        rows=r[split]['rows'];check(len(rows)==size and len({v['id'] for v in rows})==size and a[split+'_summary']==r[split]['summary'],'exact split')
        modes={m:Counter() for m in MODES};groups={m:{g:Counter() for g in ('property','code')} for m in MODES};arms={m:{k:Counter() for k in ('base','match','wrong-field','wrong-entity')} for m in MODES}
        for row in rows:
            if row['task']=='text':
                check(set(row['modes'])=={'value'} and set(row['modes']['value'])==set(ARMS),'complete original text controls');text_count+=7;continue
            check(row['task']=='fact' and row['group'] in ('property','code') and set(row['modes'])==set(MODES),'fixed fact rows and modes')
            for k in ARMS:
                rec=row['modes']['value'][k]['record'];check((not rec)==(k=='base') and len(rec)<=1,'fixed record shape')
                for m in MODES:
                    b=row['modes'][m][k];check(set(row['modes'][m])==set(ARMS) and b['record']==rec,'paired identical record, different instruction')
                    expected=(rec[0][1] if rec else 'unknown') if m=='field_read' else ((rec[0][1] if m=='scope_check' else rec[0][2]) if k.startswith('match-') else 'unknown')
                    check(b['expected']==expected,'original mode-specific semantics');v=counts(b,row);modes[m].update(v);groups[m][row['group']].update(v);arms[m][k.rsplit('-',1)[0] if k!='base' else k].update(v);all_counts.update(v);score_count+=len(b['likelihoods'])
        check(all(modes[m]['total']==(8 if split=='validation' else 12)*7 for m in MODES),'complete fact generation count')
        result[split]=dict(modes=modes,groups=groups,arms=arms)
    check(all_counts['total']==420 and text_count==35 and score_count==1400 and all_counts['free_and_score']+all_counts['free_only']+all_counts['score_only']+all_counts['neither']==420,'complete original receipt coverage')
    return dict(contract=CONTRACT,scope='post-hoc-saved-receipts-only',original_zip_sha256=PINS[16683051991][0],independent_audit_zip_sha256=PINS[16684467097][0],splits=result,total=all_counts,text_control_generations=text_count,score_receipts=score_count,original_gates=r['gates'],native_model_reexecution=False,tokenizer_reexecution=False,full_vocab_logits_available=False,causal_attribution=False,training_steps=0,threshold_selection=False,admission=False)
def main():
    p=argparse.ArgumentParser();p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.write_text(json.dumps(decompose(load(a.folder,16683051991),load(a.folder,16684467097)),sort_keys=True,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
