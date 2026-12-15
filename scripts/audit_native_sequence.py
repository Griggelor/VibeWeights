"""Read-only exact dev581 sequence reception audit."""
import argparse,collections,hashlib,json,zipfile
from pathlib import Path
ARCHIVE='e1d6eb5781947a79ff1243092312d9b4035d7120fb3cfed9e9fa8a2e92098d24'
REPORT='4d17c2b06a3d670ffafc363762ab1c72c6c8881083aa52d6c291b08fdd103b10'
COLD='3bb2963f2d5ffbfaae8d36e263b159065dddfd9bfd911829f7c46c4ccccec33c'
def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def require(ok,msg):
    if not ok:raise ValueError(msg)
def audit(path):
    require(sha(path.read_bytes())==ARCHIVE,'original archive')
    with zipfile.ZipFile(path) as z:
        rb=z.read('report.json');cb=z.read('cold.json');require(sha(rb)==REPORT and sha(cb)==COLD,'original reports')
        r=json.loads(rb);c=json.loads(cb)
        for k,v in r['files'].items():require(sha(z.read(k+'.safetensors'))==v['file'],'original material bytes')
    require(r['status']=='COMPLETED' and c['cold_exact'] and c['report_sha256']==REPORT and not r['admission'] and pin(r['cohort'])==r['cohort_sha256'],'original completion and cohort')
    require(len(r['cohort']['train'])==56 and len(r['held'])==len(r['cohort']['held'])==28 and r['side_training_steps']==576 and r['native_full_prompt_forwards']==108 and c['native_full_prompt_forwards']==52,'original work')
    require(all(v['steps']==96 and v['before']!=v['after'] for v in r['training'].values()),'actual core updates')
    require(all(r['training']['attention-'+k]['reader_before']!=r['training']['attention-'+k]['reader_after']==r['frozen_pins']['attention']['readers'][k] for k in ('TAVIK','NELUM')),'actual reader updates')
    rows=list(zip(r['cohort']['held'],r['held'],strict=True));by={(q['pair'],q['swap'],q['rule']):x for q,x in rows if q['rule']}
    summary={};tokens={};changes=collections.Counter();explicit=collections.Counter()
    for arm in r['totals']:
        def subset(k):return [(q,x['arms'][arm]) for q,x in rows if (q['rule'] or 'neutral')==k]
        for q,x in rows:
            v=x['arms'][arm];require(q['id']==x['id'] and v['readout']['verified']==(v['readout']['token']==x['wanted_token']),'original token judgment')
        summary[arm]=dict(by_kind={k:dict(cases=len(v),verified=sum(x['readout']['verified'] for q,x in v),correct_activation=sum(x['active']==([k] if k!='neutral' else []) for q,x in v),recurrent_steps=sum(x['work'] for q,x in v)) for k in ('TAVIK','NELUM','neutral') for v in [subset(k)]},all_four_rule_position_cases_correct=sum(all(x['arms'][arm]['readout']['verified'] for q,x in rows if q['pair']==i) for i in range(6)),pair_count=6)
        tokens[arm]={k:dict(collections.Counter(x['readout']['text'] for q,x in subset(k))) for k in ('TAVIK','NELUM','neutral')}
    require(summary==r['totals'],'original aggregates')
    for q,x in rows:
        if not q['rule']:continue
        other=by[(q['pair'],not q['swap'],q['rule'])];a,b=[x['arms'][k] for k in ('attention','attention-counter-source')]
        ra=a['receipt']['sequence_reception'];rb=b['receipt']['sequence_reception']
        require(rb['source_sha256']==other['arms']['attention']['receipt']['sequence_reception']['source_sha256'],'exact counter-source sequence')
        changes['source']+=ra['source_sha256']!=rb['source_sha256']
        for k in ('view','attention'):
            changes[k]+=any(ra['owners'][o][k+'_sha256']!=rb['owners'][o][k+'_sha256'] for o in ('TAVIK','NELUM'))
        changes['logits']+=a['readout']['logits_sha256']!=b['readout']['logits_sha256'];changes['token']+=a['readout']['token']!=b['readout']['token'];changes['activation']+=a['active']!=b['active']
        e=x['explicit'];require(e['prompt_sha256']==pin(q['explicit']) and e['first_token']['verified']==(e['first_token']['token']==x['wanted_token']) and e['choice_correct']==(e['choice']==q['label']),'explicit control judgment')
        explicit['cases']+=1;explicit['first_token_correct']+=e['first_token']['verified'];explicit['two_choice_correct']+=e['choice_correct']
    require(dict(explicit)==r['explicit_control'],'explicit control aggregate')
    return dict(contract='dev586-native-sequence-audit-v1',archive=ARCHIVE,report=REPORT,cold=COLD,totals=summary,tokens=tokens,counter_source_changes=dict(changes),explicit_control=dict(explicit),native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
