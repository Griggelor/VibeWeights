"""Read-only audit of exact original dev567/571/572 archives."""
import argparse,collections,hashlib,json
from pathlib import Path
import zipfile

PINS={
567:('b45234d10b3973fa4ab84a8423a859a1cd16cff18214c8bd223aa06728a6fdab','4aec94863c5f4112dda087c0b7302ca0fd60fa9675760cca4c323d3375456129','c285d69bb1981d72300b9713a43d5fc480ff122a66802e515a6c909077d42d81'),
571:('0cb8f3f81be10bc1380f189a750b16f543ccdafeac11319e8bd2d68e4a057938','7035f6db825e2f23c384399d4c8efa4cbf562d88207dd3f47a0e567fa747c380','9ed6dc18e049cd0ed57a9c6c95315a000328ceb93ce7de6ccd520ff9357b428f'),
572:('bd6107956eda4d6dbd75440468386cde868244d6138e32f917cb2e66aede43e4','70247ab3c5b5bf898a1afbddb1eaf0285b3ba9ef650a9440517e85f3bf33f94f','b71523075466b44dfb11500a4192c5d28b2d3cae8713374382e2146066fc4bc6')}
CORES={'TAVIK':'fa76c4453f502b32f26de64083324d801f64e149b80d1ff5bfd1904b27fb25c3','NELUM':'72efef0a45e9633a8b93d78c1717ee52e90f973f501e52ef9aa62e25a5813d3b'}

def sha(x):return hashlib.sha256(x).hexdigest()
def pin(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode())
def check(ok,msg):
    if not ok:raise ValueError(msg)

def audit(dev,path):
    a,b,c=PINS[dev];check(sha(path.read_bytes())==a,'original archive')
    with zipfile.ZipFile(path) as z:
        rb=z.read('report.json');cb=z.read('cold.json')
        check(sha(rb)==b and sha(cb)==c,'original reports')
        r=json.loads(rb);cold=json.loads(cb)
        for k,v in CORES.items():check(sha(z.read('material/'+k+'.safetensors'))==v,'original core')
        check(sha(z.read('material/report.json'))==r['material_report_sha256'],'original material report')
        if dev!=571:check(sha(z.read('heads.zip'))==r['head_archive_sha256'],'original head archive')
    check(r['status']=='COMPLETED' and cold['cold_exact'] and cold['report_sha256']==b and r['held_heads_frozen']
          and r['native_generation_calls']==r['native_core_training_steps']==0 and not r['admission'],'original execution')
    check(pin(r['cohort'])==r['cohort_sha256'],'original cohort pin')
    n=16 if dev==567 else 28
    check(r['native_full_prompt_forwards']==2*n and cold['native_full_prompt_forwards']==n,'native forward counts')
    summary={};raw=[]
    for split in ('practice','held'):
        tasks=r['cohort'][split];rows=r[split];check(len(tasks)==len(rows)==n,'exact cohort rows')
        if dev!=567:
            for i in range(6):
                for swap in (False,True):
                    q,w=[x for x in tasks if x['pair']==i and x['swap']==swap]
                    check(q['options']==w['options'] and q['label']!=w['label'],'opposing rule control')
        for task,row in zip(tasks,rows,strict=True):
            check(task['id']==row['id'],'exact row id');wanted=row['native']['wanted_token']
            owners=row['owners'] if dev==571 else {'group':row['arms']}
            for owner,arms in sorted(owners.items()):
                for arm,v in sorted(arms.items()):
                    check(v['readout']['verified']==(v['readout']['token']==wanted),'native token judgment')
                    key=f'{split}/{owner}/{arm}';s=summary.setdefault(key,dict(rule=0,neutral=0,work=0,targets=[],updates=0,depths=[]))
                    s['neutral' if task['rule'] is None else 'rule']+=v['readout']['verified'];s['work']+=v['work']
                    if arm not in ('ordinary','exploration','adaptive'):continue
                    rec=v['receipt']
                    if dev==571:
                        evidence=rec['evidence'];updates=int(rec['update'] is not None);depth=rec['actual_recurrent_steps'];obs=v['observations']
                        check(v['work']==rec['total_recurrent_steps'],'private work')
                        check(len(obs)==2*len(evidence),'private assessment count')
                        for i,e in enumerate(evidence):
                            check(e['before']['verified']==obs[2*i]['verified']==(obs[2*i]['token']==wanted) and e['after']['verified']==obs[2*i+1]['verified']==(obs[2*i+1]['token']==wanted),'private raw assessment')
                    else:
                        gd=rec['group_depth'];evidence=gd['evidence'];updates=len(gd['updates']);depth=len(rec['rounds']);obs=row['diagnostic_native_readouts']
                        check(v['work']==rec['actual_recurrent_steps']==gd['applied_recurrent_steps']+gd['shadow_recurrent_steps'],'group work')
                        check(len(obs)==2*len(evidence),'group assessment count')
                        for i,e in enumerate(evidence):
                            check(e['continuation']['verified']==obs[2*i]['verified']==(obs[2*i]['token']==wanted) and e['stop']['verified']==obs[2*i+1]['verified']==(obs[2*i+1]['token']==wanted),'group raw assessment')
                    for e in evidence:
                        before=e['before'] if dev==571 else e['stop'];after=e['after'] if dev==571 else e['continuation']
                        target=1. if after['verified'] and not before['verified'] else -1. if before['verified'] and not after['verified'] else None
                        check(e['target']==target,'verified adjacent credit');s['targets'].append(target)
                    s['updates']+=updates;s['depths'].append(depth)
                    if split=='held':
                        check(not evidence and not updates and v['readout']==arms['fixed'+str(depth)]['readout'],'held frozen same-depth parity')
            if split=='held':raw.append(dict(id=task['id'],rule=task['rule'],pair=task.get('pair'),wanted=wanted,owners={k:{a:v['readout'] for a,v in sorted(arms.items())} for k,arms in sorted(owners.items())}))
    for k,s in summary.items():
        s['depths']=dict(sorted(collections.Counter(map(str,s['depths'])).items()));s['targets']=dict(sorted(collections.Counter(map(str,s['targets'])).items()))
    if dev==571:
        for owner,v in r['totals'].items():
            for arm,x in v.items():
                s=summary['held/'+owner+'/'+arm];check(s['rule']==sum(x['by_kind'][k]['verified'] for k in CORES) and s['neutral']==x['by_kind']['neutral']['verified'],'private totals')
                check(x['all_four_rule_position_cases_correct']==sum(all(y['owners'][owner][arm]['verified'] for y in raw if y['pair']==i) for i in range(6)),'private pair score')
    else:
        for arm,x in r['totals'].items():
            v=x if dev==567 else x['by_kind'];s=summary['held/group/'+arm]
            check(s['rule']==sum(v[k]['verified'] for k in CORES) and s['neutral']==v['neutral']['verified'] and s['work']==sum(v[k]['recurrent_steps'] for k in (*CORES,'neutral')),'group totals')
            if dev==572:check(x['all_four_rule_position_cases_correct']==sum(all(y['owners']['group'][arm]['verified'] for y in raw if y['pair']==i) for i in range(6)),'group pair score')
    return dict(dev=dev,archive_sha256=a,report_sha256=b,cold_sha256=c,cohort_sha256=r['cohort_sha256'],summary=summary,held_rows=raw,original_gate_changed=False,native_regeneration=False)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=[audit(d,a.directory/f'dev{d}-original.zip') for d in PINS]
    check(result[1]['cohort_sha256']==result[2]['cohort_sha256'],'exact shared prospective cohort')
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
