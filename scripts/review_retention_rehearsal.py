"""Original dev620 evidence review; a single completed world is not a pair."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import require,pin
from cohort_retention_rehearsal_semantic import cohort,assess,totals,anchor_material,PATTERNS,ARMS,MODES,WORLD
from cohort_retention_rehearsal import HELD_OTHER
from vibeweights.context_responsive_material import CONTRACT as MATERIAL
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
CONTRACT='dev632-original-retention-rehearsal-review-v1'
LIMIT=256*1024**2
def sha(data):return hashlib.sha256(data).hexdigest()

def exact_archive(path,digest,pattern):
    require(path.stat().st_size<=LIMIT and sha(path.read_bytes())==digest,'exact bounded original archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and sum(v.file_size for v in z.infolist())<=LIMIT
            and z.testzip() is None,'bounded intact original members')
        rb=z.read('report.json');cb=z.read('cold.json');r=json.loads(rb);cold=json.loads(cb)
        b=json.loads(z.read('bundle.json'));c=json.loads(z.read('compiled.json'));a=json.loads(z.read('anchors.json'))
        attempts=json.loads(z.read('anchor-attempts.json'))
        require(r['contract']==cold['contract']=='dev620-native-context-retention-rehearsal-v2'
            and r['status']=='COMPLETED' and r['pattern']==pattern and r['source']['state_sha256']==SOURCE
            and cold['cold_exact'] is True and cold['report_sha256']==sha(rb)
            and cold['training_steps']==0 and not cold['admission'] and not r['admission']
            and r['all_candidates_frozen_before_held'] and not r['dev485_waiver']
            and not r['automatic_selection'] and r['approximate_operator_only'],'exact completed original native run')
        require(pin(b['payload'])==b['sha256']==r['source_bundle'] and pin(c['payload'])==c['sha256']==r['compiled_sha256']
            and c['payload']['contract']==MATERIAL and not c['payload']['training_authorized']
            and c['payload']['source_bundle']==b['sha256'] and sha(z.read('source.sqlite'))==r['journal_sha256'],
            'exact archived private source')
        require(b['payload']['grant']['parent_state_sha256']==SOURCE
            and b['payload']['lessons'][0]['current_assertion']['value']==pattern+' capsules only',
            'exact original opposed adopted law')
        require(a==anchor_material(a['payload']['rows'],SOURCE) and a['sha256']==r['anchor_material_sha256']
            and attempts['rows']==a['payload']['rows'] and attempts['source']==r['source']
            and attempts['held_material_present'] is False
            and r['anchor_generation_calls']==r['practice_anchor_generation_calls']==4,
            'exact four actual practice parent anchors')
        require(set(r['construction'])==set(MODES),'all construction attempts')
        for k,v in r['construction'].items():
            require(v['probe']['basis_sha256']==r['shared_basis_sha256'] and v['parent_state_sha256']==SOURCE
                and v['row_count']==13 and v['rank']==4 and v['status'] in ('CONSTRUCTED','PROBE_REFUSED'),
                'exact shared basis, matched rows and probe receipt')
            if v['status']=='CONSTRUCTED':
                require(v['probe']['passed'] and v['steps']==16 and len(v['trajectory'])==16
                    and v['source_unchanged'] and sha(z.read(k+'.safetensors'))==v['weight_file_sha256'],
                    'exact rounded candidate bytes and original fit work')
            else:require(not v['probe']['passed'] and v['steps']==0 and k+'.safetensors' not in names,
                'refused candidate remains refused')
        require(r['training_steps']==sum(v['steps'] for v in r['construction'].values()),'exact training work')
        require(set(r['arms'])=={'parent',*(k for k,v in r['construction'].items() if v['status']=='CONSTRUCTED')},
            'exact available arms')
        require(r['native_generation_calls']==cold['native_generation_calls']==len(r['arms'])*14,'exact native evaluation and cold call counts')
        tasks=cohort(pattern);require(r['cohort']==tasks and r['cohort_sha256']==pin(tasks),'unchanged original held grammar and cohort')
        for k,v in r['arms'].items():
            require(v['state_sha256']==(SOURCE if k=='parent' else r['construction'][k]['state_sha256']),'exact evaluated material identity')
            for q,x in zip(tasks,v['rows'],strict=True):
                require(q['id']==x['id'] and assess(q,x['answer'])==x['assessment'],'recomputed original bounded response')
            require(totals(v['rows'])==v['totals']
                and [x['answer']['prefix_sha256'] for x in v['rows']]==[x['answer']['prefix_sha256'] for x in r['arms']['parent']['rows']],
                'exact original totals and matched prefixes')
    return r,dict(archive_sha256=digest,report_sha256=sha(rb),cold_sha256=sha(cb))

def review(reports):
    require(bool(reports) and set(reports)<=set(PATTERNS),'completed original world subset')
    worlds={}
    for p,r in reports.items():
        parent={x['id']:x['assessment']['verified'] for x in r['arms']['parent']['rows']}
        worlds[p]=dict(training_steps=r['training_steps'],native_generation_calls=r['native_generation_calls'],
            anchors=[dict(id=x['task']['id'],text=x['answer']['text'],verified=x['assessment']['verified'])
                for x in r['anchor_rows']] if 'anchor_rows' in r else None,
            arms={k:dict(totals=v['totals'],retained_parent_correct=sum(x['assessment']['verified'] and parent[x['id']]
                for x in v['rows'] if x['id'].startswith('retention-')),
                parent_correct_retention=sum(parent[i] for i in parent if i.startswith('retention-')),
                responses=[dict(id=x['id'],text=x['answer']['text'],terminated=x['answer']['terminated'],
                    verified=x['assessment']['verified']) for x in v['rows']]) for k,v in r['arms'].items()},
            construction={k:{field:v[field] for field in ('status','steps','row_count','input_token_count','target_token_count',
                'baseline_ce','merged_native_ce') if field in v} for k,v in r['construction'].items()})
    paired=None
    if set(reports)==set(PATTERNS):
        a,b=PATTERNS;qs=cohort(a)
        data={p:{arm:{x['id']:x for x in v['rows']} for arm,v in r['arms'].items()} for p,r in reports.items()}
        require(all(data[a]['parent'][q['id']]['answer']['prefix_sha256']==data[b]['parent'][q['id']]['answer']['prefix_sha256']
            for q in qs),'same actual held prefixes across worlds')
        baseline=all(data[a]['parent'][q['id']]['answer']['text']==data[b]['parent'][q['id']]['answer']['text']
            and data[a]['parent'][q['id']]['answer']['terminated']==data[b]['parent'][q['id']]['answer']['terminated'] for q in qs)
        summary={}
        for arm in ARMS:
            missing=[p for p in PATTERNS if arm not in data[p]]
            if missing:summary[arm]=dict(available=False,missing_worlds=missing);continue
            def ok(p,i):return data[p][arm][i]['assessment']['verified']
            summary[arm]=dict(available=True,paired_recall=sum(all(ok(p,q['id']) for p in PATTERNS) for q in qs if q['kind']=='recall'),
                conditional_pairs=sum(all(ok(p,w+'-'+v) for v in PATTERNS) for p in PATTERNS for w in (WORLD,HELD_OTHER)),
                by_kind={kind:sum(ok(p,q['id']) for p in PATTERNS for q in qs if q['kind']==kind) for kind in sorted({q['kind'] for q in qs})},
                retained_parent_correct=sum(worlds[p]['arms'][arm]['retained_parent_correct'] for p in PATTERNS),
                parent_correct_retention=sum(worlds[p]['arms'][arm]['parent_correct_retention'] for p in PATTERNS))
        paired=dict(parent_text_agrees=baseline,arms=summary)
    return dict(contract=CONTRACT,worlds=worlds,missing_worlds=[p for p in PATTERNS if p not in reports],
        paired=paired,paired_comparison_complete=paired is not None,retrospective_regrading=False,
        native_regeneration=False,automatic_selection=False,formal_qualification=False,admission=False)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in PATTERNS:
        p.add_argument('--'+k,type=Path);p.add_argument('--'+k+'-sha')
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    reports={};pins={}
    for k in PATTERNS:
        path=getattr(a,k);digest=getattr(a,k+'_sha')
        require((path is None)==(digest is None),'archive and digest paired')
        if path is not None:
            reports[k],pins[k]=exact_archive(path,digest,k)
            with zipfile.ZipFile(path) as z:reports[k]['anchor_rows']=json.loads(z.read('anchors.json'))['payload']['rows']
    result=review(reports);result['originals']=pins
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({**result,'worlds':{p:{**v,'arms':{k:{f:x for f,x in arm.items() if f!='responses'} for k,arm in v['arms'].items()}}
        for p,v in result['worlds'].items()}},sort_keys=True))
