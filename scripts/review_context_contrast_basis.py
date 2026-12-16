"""Predeclared original dev643 context-basis review; no activation regeneration."""
import argparse,hashlib,json,zipfile,math
import torch
from safetensors.torch import load
from vibeweights.native_full_material import tensor_sha
from pathlib import Path
from vibeweights.dialogue_learning import require,pin
from cohort_context_contrast_basis import cohort,assess,totals,anchor_material,PATTERNS,ARMS,MODES,WORLD,TRAIN_OTHER
from cohort_retention_rehearsal import HELD_OTHER as OLD_HELD_OTHER
HELD_OTHER=OLD_HELD_OTHER.replace('-616','-643')
from vibeweights.context_responsive_material import CONTRACT as MATERIAL
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
CONTRACT='dev650-original-context-basis-review-v1'
LIMIT=256*1024**2
def sha(data):return hashlib.sha256(data).hexdigest()

def verify_bases(raw,r):
    require(sha(raw)==r['basis_file_sha256'],'exact saved original basis file')
    bases=load(raw);g=r['basis_geometry'];pins=r['basis_sha256']
    require(set(bases)==set(pins)==set(MODES) and {k:tensor_sha(a) for k,a in bases.items()}==pins,
        'exact original per-arm basis tensor digest')
    require(g['contract']=='practice-context-contrast-basis-v1' and g['rank']==4
        and g['required_contrast_directions']==g['remaining_aligned_directions']==2
        and g['first_answer_position_only'] and not g['held_activation_used']
        and g['aligned_sha256']==pins[MODES[0]] and g['contrast_sha256']==pins[MODES[1]],
        'exact original basis geometry contract')
    shapes={tuple(a.shape) for a in bases.values()}
    require(len(shapes)==1,'matched basis shape')
    for a in bases.values():
        require(a.ndim==2 and a.shape[0]==4 and a.shape[1]>=4 and a.dtype==torch.float32
            and bool(torch.isfinite(a).all()) and abs(float(a.norm())-1)<1e-6,
            'finite fixed normalized rank-four basis')
        q=a.double()/a.double().norm(dim=1,keepdim=True)
        require(float((q@q.T-torch.eye(4,dtype=torch.float64)).abs().max())<1e-5,
            'independent near-orthonormal saved basis geometry')
    for scope,v in zip((WORLD,TRAIN_OTHER),g['pairs'],strict=True):
        require(v['scope']==scope and v['practice_pair']==['conditional-'+scope+'-'+p for p in PATTERNS]
            and len(v['first_target_activation_sha256'])==2
            and all(type(h) is str and len(h)==64 and all(c in '0123456789abcdef' for c in h) for h in v['first_target_activation_sha256'])
            and math.isfinite(v['difference_norm']) and v['difference_norm']>0
            and -1.000001<=v['cosine']<=1.000001
            and 0<=v['aligned_capture']<=1.00001 and 0.99999<=v['contrast_capture']<=1.00001,
            'bounded recorded opposed-practice geometry')
    return True

def exact_archive(path,digest,pattern):
    require(path.stat().st_size<=LIMIT and sha(path.read_bytes())==digest,'exact bounded original archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and sum(v.file_size for v in z.infolist())<=LIMIT
            and z.testzip() is None,'bounded intact original members')
        rb=z.read('report.json');cb=z.read('cold.json');r=json.loads(rb);cold=json.loads(cb)
        b=json.loads(z.read('bundle.json'));c=json.loads(z.read('compiled.json'));a=json.loads(z.read('anchors.json'))
        attempts=json.loads(z.read('anchor-attempts.json'))
        require(r['contract']==cold['contract']=='dev643-native-context-contrast-basis-v1'
            and r['status']=='COMPLETED' and r['pattern']==pattern and r['source']['state_sha256']==SOURCE
            and cold['cold_exact'] is True and cold['report_sha256']==sha(rb)
            and cold['training_steps']==0 and not cold['admission'] and not r['admission']
            and r['all_candidates_frozen_before_held'] and not r['dev485_waiver']
            and not r['automatic_selection'] and r['approximate_operator_only']
            and r['matched_rows_and_training_token_counts'] and not r['matched_actual_compute'],'exact completed original native run')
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
        expected={'report.json','cold.json','bundle.json','compiled.json','source.sqlite','anchor-attempts.json','anchors.json','bases.safetensors',
            *(k+'.safetensors' for k,v in r['construction'].items() if v['status']=='CONSTRUCTED')}
        require(set(names)==expected,'exact original member set')
        require(set(r['construction'])==set(MODES),'all construction attempts')
        verify_bases(z.read('bases.safetensors'),r)
        require(len({v['training_examples_sha256'] for v in r['construction'].values()})==1
            and len({(v['input_token_count'],v['target_token_count']) for v in r['construction'].values()})==1
            and len({v['cache_sha256'] for v in r['construction'].values()})==1,'exact matched original training tokens and cache')
        for k,v in r['construction'].items():
            require(v['probe']['basis_sha256']==r['basis_sha256'][k] and v['parent_state_sha256']==SOURCE
                and v['row_count']==13 and v['rank']==4 and v['status'] in ('CONSTRUCTED','PROBE_REFUSED'),
                'exact per-arm basis, matched rows and probe receipt')
            if v['status']=='CONSTRUCTED':
                require(v['probe']['passed'] and v['steps']==16 and len(v['trajectory'])==16
                    and v['source_unchanged'] and sha(z.read(k+'.safetensors'))==v['weight_file_sha256'],
                    'exact rounded candidate bytes and original fit work')
                w=load(z.read(k+'.safetensors'))
                require(set(w)=={'weight'} and tensor_sha(w['weight'])==v['weight_tensor_sha256']==v['candidate_weight_sha256'],
                    'exact rounded native weight tensor')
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
    require(set(reports)==set(PATTERNS),'both completed original worlds required')
    worlds={}
    for p,r in reports.items():
        parent={x['id']:x['assessment']['verified'] for x in r['arms']['parent']['rows']}
        worlds[p]=dict(training_steps=r['training_steps'],native_generation_calls=r['native_generation_calls'],
            basis_geometry=r['basis_geometry'],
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
        native_regeneration=False,activation_geometry_independently_recomputed=False,automatic_selection=False,formal_qualification=False,admission=False)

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
