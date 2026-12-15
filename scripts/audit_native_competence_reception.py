"""Read-only original dev575/dev577 audit. No native regeneration."""
import argparse, collections, hashlib, json, zipfile
from pathlib import Path

PINS={575:('6549e99178e4c5da65b29aec823368970e2fa6e61fa3f4ad5b2f717def82364d','9a07b6c5ef47b701e72868909e28bb51b51d49cd0fa69c52e227f68f1dd09836','82f4d69a4c903711825b6700bafb8a4e48c354aa7c1edf6d5a428467eba9ed88'),577:('c81b5aedc16b2c553bfe563b2fd2ac41ed8b1259c744b474471239782bca9e0e','bead8f097ff9935273f6d4698e2cfafcf8faf19e9929205413c04035fcd984cd','a2d6db9a31ea70c745bdc6a23896dd09961cf7353b0291a6575c549f15048985')}

def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def require(ok,msg):
    if not ok:raise ValueError(msg)

def audit(dev,path):
    a,b,c=PINS[dev];require(sha(path.read_bytes())==a,'original archive')
    with zipfile.ZipFile(path) as z:
        rb=z.read('report.json');cb=z.read('cold.json');require(sha(rb)==b and sha(cb)==c,'original reports')
        r=json.loads(rb);cold=json.loads(cb);m=z.read('material/report.json');require(sha(m)==r['material_report_sha256'],'material receipt')
        if dev==575:
            for k,v in r['files'].items():require(sha(z.read(k+'.safetensors'))==v['file'],'new material bytes')
        else:require(sha(z.read('material/specialist.safetensors'))==json.loads(m)['child_weight_file_sha256'],'child material bytes')
    require(r['status']=='COMPLETED' and cold['cold_exact'] and cold['report_sha256']==b and not r['admission'] and pin(r['cohort'])==r['cohort_sha256'],'original completion and cohort')
    out=dict(dev=dev,archive=a,report=b,cold=c,native_regeneration=False,admission=False)
    if dev==575:
        require(len(r['cohort']['train'])==72 and len(r['held'])==len(r['cohort']['held'])==36 and r['side_training_steps']==384,'original work')
        rows=list(zip(r['cohort']['held'],r['held'],strict=True));summary={};tokens={}
        for arm in r['totals']:
            def subset(k):return [(q,x['arms'][arm]) for q,x in rows if (q['rule'] or 'neutral')==k]
            for q,x in rows:
                v=x['arms'][arm];require(q['id']==x['id'] and v['readout']['verified']==(v['readout']['token']==x['native']['wanted_token']),'original token judgment')
            summary[arm]=dict(by_kind={k:dict(cases=len(v),verified=sum(x['readout']['verified'] for q,x in v),correct_activation=sum(x['active']==([k] if k!='neutral' else []) for q,x in v),recurrent_steps=sum(x['work'] for q,x in v)) for k in ('TAVIK','NELUM','neutral') for v in [subset(k)]},all_four_rule_position_cases_correct=sum(all(x['arms'][arm]['readout']['verified'] for q,x in rows if q['pair']==i) for i in range(8)),pair_count=8)
            tokens[arm]={k:dict(collections.Counter(x['readout']['text'] for q,x in subset(k))) for k in ('TAVIK','NELUM','neutral')}
        require(summary==r['totals'] and not r['qualification']['bounded_competence_pass'],'original aggregates')
        out.update(totals=summary,tokens=tokens,qualification=r['qualification'],training=r['training'])
    else:
        require(len(r['rows'])==len(r['cohort'])==4 and not cold['native_outputs_regenerated'],'original historical readback')
        counts={m:collections.Counter() for m in ('original','critical')};calls=output=prefix=0
        for q,x in zip(r['cohort'],r['rows'],strict=True):
            require(q['id']==x['id'] and pin([x['initial'],x['variants']])==x['raw_sha256'] and x['all_generations_before_assessment'],'original response binding')
            v=[*x['initial'].values(),*(a for m in x['variants'].values() for p in m.values() for a in p.values())];require(len(v)==x['core_calls']==10,'actual calls')
            calls+=len(v);output+=sum(len(a['tokens']) for a in v);prefix+=sum(a['prefix_tokens'] for a in v)
            for mode in counts:
                for owner,p in x['variants'][mode].items():
                    e=x['assessment']['modes'][mode]['evidence'][owner];changed=any(p['with'][f]!=p['without'][f] for f in ('text','tokens','terminated'));require(changed==e['output_changed'],'actual receiver comparison')
                    counts[mode]['changed_receiver_outputs']+=changed
                    for kind in ('individual','group'):
                        s=e['individual' if kind=='individual' else 'conditional_group'];a,b=s['with'],s['without'];t=1 if a['verified'] and not b['verified'] and a['utility']>b['utility'] else -1 if b['verified'] and not a['verified'] and a['utility']<b['utility'] else 0
                        require(e[kind+'_verified_change']==t,'original verified transition')
                        counts[mode][kind+'_repairs']+=t==1;counts[mode][kind+'_harms']+=t==-1
        require((calls,output,prefix)==(r['actual_native_calls'],r['actual_output_tokens'],r['actual_prefix_tokens']),'original cost')
        for m,v in counts.items():require(all(r['totals'][m][k]==n for k,n in v.items()),'original reception counts')
        out.update(totals=r['totals'],counts={k:dict(v) for k,v in counts.items()},rows=r['rows'],calls=calls,output_tokens=output,prefix_tokens=prefix)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps([audit(n,a.directory/f'dev{n}-original.zip') for n in PINS],sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
