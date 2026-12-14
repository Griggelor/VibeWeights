"""Read-only retrospective dev555 audit; preserve all original judgments."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ARCHIVE='bc6aebabf27d8de2de1f1083baa286939fb0f26aa8f16bb0f6ef0a4d56562e56'
REPORT='1f236daff4d6e72a76fb3e54934df937944c098c8293b98e2f431a966dab1eaa'
COLD='b255aa6e8858bbc67d8b461d5b61664be3c4348348b63fa654a22eb289906e9c'
FILES={'TAVIK.safetensors':'fa76c4453f502b32f26de64083324d801f64e149b80d1ff5bfd1904b27fb25c3',
       'NELUM.safetensors':'72efef0a45e9633a8b93d78c1717ee52e90f973f501e52ef9aa62e25a5813d3b'}
OWNERS=('TAVIK','NELUM')
ARMS=('fixed1','fixed2','fixed3','adaptive')

def sha(v):return hashlib.sha256(v).hexdigest()
def check(ok,msg):
    if not ok:raise ValueError(msg)

def audit(path):
    check(sha(path.read_bytes())==ARCHIVE,'exact original archive')
    with zipfile.ZipFile(path) as z:
        check(len(z.namelist())==4 and set(z.namelist())=={'report.json','cold.json',*FILES},'exact original members')
        for k,v in FILES.items():check(sha(z.read(k))==v,'exact original core material')
        rb=z.read('report.json');cb=z.read('cold.json')
        check(sha(rb)==REPORT and sha(cb)==COLD,'exact original reports')
    r=json.loads(rb);c=json.loads(cb)
    check(r['status']=='COMPLETED' and c['cold_exact'] is True and c['report_sha256']==REPORT,'original cold receipt')
    check(r['native_full_prompt_forwards']==32 and c['native_full_prompt_forwards']==16 and r['native_generation_calls']==0
          and r['native_core_training_steps']==0 and r['cores_unchanged'] and r['held_heads_frozen'] and not r['admission'],'frozen original run')
    check(r['initial_heads']==r['heads_before_held'] and r['local_depth_updates']==0,'no original learning')
    check(all(v['revision']==0 and not any(v['weights']) for v in r['initial_heads'].values()),'neutral head state')
    same_pairs={};rows=[];practice_transitions=changed_logits=0
    for split in ('practice','held'):
        tasks=r['cohort'][split];results=r[split]
        check(len(tasks)==len(results)==16,'exact cohort cardinality')
        pairs=[]
        for i in range(6):
            a,b=tasks[2*i:2*i+2]
            check(a['rule']=='TAVIK' and b['rule']=='NELUM','exact paired rules')
            pairs.append(a['label']==b['label'])
        same_pairs[split]=sum(pairs)
        for q,x in zip(tasks,results,strict=True):
            check(q['id']==x['id'] and set(x['owners'])==set(OWNERS),'exact task and owners')
            wanted=x['native']['wanted_token']
            for k,v in sorted(x['owners'].items()):
                d=v['receipt'];h=r['initial_heads'][k]
                check(d['core_sha256']==h['core_sha256'] and d['initial_head_sha256']==h['sha256']
                    and d['initial_head_revision']==0 and d['update'] is None and d['actual_recurrent_steps']==1
                    and d['all_decisions_before_oracle'] and d['token_generation_calls']==0,'neutral actual local decision')
                check(v['adaptive']['verified']==(v['adaptive']['token']==wanted),'exact readout judgment')
                if split=='practice':
                    a,b=v['diagnostic_native_readouts'];ev=d['evidence'][0]
                    check(len(d['evidence'])==1 and d['diagnostic_shadow_steps']==1 and d['total_recurrent_steps']==2
                        and ev['target'] is None and ev['applied'] is False and a==v['adaptive'],'exact private shadow comparison')
                    check(ev['before']['verified']==a['verified']==(a['token']==wanted)
                        and ev['after']['verified']==b['verified']==(b['token']==wanted)
                        and a['verified']==b['verified'],'no verified transition')
                    practice_transitions+=1;changed_logits+=a['logits_sha256']!=b['logits_sha256']
                else:
                    check(d['diagnostic_shadow_steps']==0 and not d['evidence'] and not v['diagnostic_native_readouts']
                        and v['adaptive']==v['fixed1'],'exact held neutral policy')
                    for arm in ARMS:check(v[arm]['verified']==(v[arm]['token']==wanted),'exact fixed readout judgment')
                    rows.append(dict(id=q['id'],rule=q['rule'],owner=k,wanted_token=wanted,
                        baseline_token=x['native']['baseline_token'],arms={a:v[a] for a in ARMS}))
    check(practice_transitions==32 and same_pairs=={'practice':6,'held':6} and len(rows)==32,'exact original diagnostic coverage')
    scores={}
    for k in OWNERS:
        scores[k]={}
        for a in ARMS:
            scores[k][a]={}
            for kind in (*OWNERS,'neutral'):
                v=[x for x in rows if x['owner']==k and (x['rule'] or 'neutral')==kind]
                scores[k][a][kind]=dict(cases=len(v),verified=sum(x['arms'][a]['verified'] for x in v),
                    recurrent_steps=len(v)*(1 if a=='adaptive' else int(a[-1])))
    check(scores==r['totals'],'exact reported aggregate scores')
    baseline={k:sum(x['native']['baseline_token']==x['native']['wanted_token'] for q,x in zip(r['cohort']['held'],r['held'],strict=True)
        if (q['rule'] or 'neutral')==k) for k in (*OWNERS,'neutral')}
    return dict(contract='dev569-retrospective-dev555-audit-v1',run=49411661259,artifact=16818213840,
        head='bc0b0a8661b36aa0cac4316e6bca82e17cec5ed0',archive_sha256=ARCHIVE,report_sha256=REPORT,cold_sha256=COLD,
        practice_transitions=practice_transitions,practice_changed_logits=changed_logits,qualified_updates=0,
        same_label_pairs=same_pairs,held_baseline=baseline,held_scores=scores,held_rows=rows,
        learned_adaptive_gain_proven=False,original_gate_changed=False,native_regeneration=False,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(audit(a.archive),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
