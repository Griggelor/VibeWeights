"""Prospective paired-world review; no model imports, fitting or selection.
Both opposite-world reports must complete. Missing/refused arms stay explicit.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import require,pin
from cohort_native_context_learning import cohort,assess,totals,ARMS,PATTERNS,WORLD,HELD_OTHER
from vibeweights.context_responsive_material import MODES,CONTRACT as MATERIAL

CONTRACT='dev593-context-learning-paired-review-v1'
SOURCE='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
LIMIT=256*1024**2
def sha(x):return hashlib.sha256(x).hexdigest()
def exact_archive(path,digest,pattern):
    require(path.stat().st_size<=LIMIT and hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==digest,'exact bounded archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and sum(v.file_size for v in z.infolist())<=LIMIT,'bounded unique archive members')
        rb=z.read('report.json');r=json.loads(rb);cold=json.loads(z.read('cold.json'))
        b=json.loads(z.read('bundle.json'));c=json.loads(z.read('compiled.json'))
        require(r['contract']=='dev592-native-context-responsive-learning-v1' and r['status']=='COMPLETED'
            and r['pattern']==pattern and r['source']['state_sha256']==SOURCE
            and cold['cold_exact'] is True and cold['report_sha256']==sha(rb)
            and cold['training_steps']==0 and not cold['admission'] and not r['admission']
            and r['all_candidates_frozen_before_held'] and not r['dev485_waiver'],'exact completed original native run')
        require(pin(b['payload'])==b['sha256']==r['source_bundle'] and pin(c['payload'])==c['sha256']==r['compiled_sha256']
            and c['payload']['contract']==MATERIAL and not c['payload']['training_authorized']
            and c['payload']['source_bundle']==b['sha256'] and sha(z.read('source.sqlite'))==r['journal_sha256'],
            'exact archived private material')
        require(b['payload']['grant']['parent_state_sha256']==SOURCE
            and b['payload']['lessons'][0]['current_assertion']['value']==pattern+' capsules only',
            'exact original opposed adopted law')
        require(set(r['construction'])==set(MODES),'all construction attempts')
        for k,v in r['construction'].items():
            require(v['probe']['basis_sha256']==r['shared_basis_sha256'] and v['parent_state_sha256']==SOURCE
                and v['row_count']==9 and v['status'] in ('CONSTRUCTED','PROBE_REFUSED'),'exact shared basis and probe receipt')
            if v['status']=='CONSTRUCTED':
                require(v['probe']['passed'] and v['steps']==16 and sha(z.read(k+'.safetensors'))==v['weight_file_sha256'],'exact rounded candidate')
            else:require(not v['probe']['passed'] and v['steps']==0 and k+'.safetensors' not in names,'refused candidate remains refused')
        require(r['training_steps']==sum(v['steps'] for v in r['construction'].values()),'exact training work')
        require(set(r['arms'])=={'parent',*(k for k,v in r['construction'].items() if v['status']=='CONSTRUCTED')},'exact available arms')
        require(r['native_generation_calls']==cold['native_generation_calls']==len(r['arms'])*12,'exact evaluation call count')
        for k,v in r['arms'].items():
            require(v['state_sha256']==(SOURCE if k=='parent' else r['construction'][k]['state_sha256']),'exact evaluated material')
    return r,dict(archive_sha256=digest,report_sha256=sha(rb))
def checked_rows(pattern,report):
    tasks=cohort(pattern)
    require(report['cohort']==tasks and report['cohort_sha256']==pin(tasks),'exact prospective held tasks')
    require('parent' in report['arms'] and set(report['arms'])<=set(ARMS),'available native arms')
    out={}
    for arm,v in report['arms'].items():
        rows=v['rows'];require(len(rows)==len(tasks),'complete held rows')
        for q,x in zip(tasks,rows,strict=True):
            require(q['id']==x['id'] and assess(q,x['answer'])==x['assessment'],'independent bounded response assessment')
        require(totals(rows)==v['totals'],'exact original aggregate')
        out[arm]={q['id']:x for q,x in zip(tasks,rows,strict=True)}
    return out
def compare(reports):
    require(set(reports)==set(PATTERNS),'both opposed counterworld reports')
    data={p:checked_rows(p,reports[p]) for p in PATTERNS}
    a,b=PATTERNS;qs=cohort(a)
    for p in PATTERNS:
        for arm,rows in data[p].items():
            require(all(x['answer']['prefix_sha256']==data[p]['parent'][i]['answer']['prefix_sha256'] for i,x in rows.items()),'same actual native prefixes within world')
    require(all(data[a]['parent'][q['id']]['answer']['prefix_sha256']==data[b]['parent'][q['id']]['answer']['prefix_sha256'] for q in qs),'same native question prefixes across worlds')
    baseline_agrees=all(data[a]['parent'][q['id']]['answer']['text']==data[b]['parent'][q['id']]['answer']['text']
        and data[a]['parent'][q['id']]['answer']['terminated']==data[b]['parent'][q['id']]['answer']['terminated'] for q in qs)
    summary={}
    for arm in ARMS:
        missing=[p for p in PATTERNS if arm not in data[p]]
        if missing:
            summary[arm]=dict(available=False,missing_worlds=missing)
            continue
        def ok(p,i):return data[p][arm][i]['assessment']['verified']
        s=dict(available=True,paired_context_free_recall=sum(all(ok(p,q['id']) for p in PATTERNS) for q in qs if q['kind']=='recall'),
            conditional_pairs=sum(all(ok(p,w+'-'+v) for v in PATTERNS) for p in PATTERNS for w in (WORLD,HELD_OTHER)),
            by_kind={kind:sum(ok(p,q['id']) for p in PATTERNS for q in qs if q['kind']==kind)
                for kind in sorted({q['kind'] for q in qs})},
            retained_parent_correct=sum(ok(p,q['id']) and data[p]['parent'][q['id']]['assessment']['verified']
                for p in PATTERNS for q in qs if q['kind']=='retention'),
            parent_correct_retention=sum(data[p]['parent'][q['id']]['assessment']['verified']
                for p in PATTERNS for q in qs if q['kind']=='retention'))
        s['retention_preserved']=s['retained_parent_correct']==s['parent_correct_retention']
        summary[arm]=s
    # Deliberately strict bounded evidence profile, not a birth/admission gate.
    control=summary['recall-only'];contrast=summary['context-contrast'];parent=summary['parent']
    complete=control['available'] and contrast['available'] and baseline_agrees
    profile=None
    if complete:
        profile=dict(paired_recall_gain=contrast['paired_context_free_recall']>parent['paired_context_free_recall'],
            no_recall_pair_loss_vs_control=contrast['paired_context_free_recall']>=control['paired_context_free_recall'],
            paired_context_gain_vs_control=contrast['conditional_pairs']>control['conditional_pairs'],
            no_context_pair_loss_vs_parent=contrast['conditional_pairs']>=parent['conditional_pairs'],
            scope_controls_complete=contrast['by_kind']['unknown']==2 and contrast['by_kind']['wrong-scope']==4,
            unverified_claim_controls_complete=contrast['by_kind']['unverified']==2,
            retention_preserved=contrast['retention_preserved'])
        profile['all_bounded_criteria']=all(profile.values())
    return dict(contract=CONTRACT,arms=summary,complete_comparison=complete,parent_text_agrees=baseline_agrees,
        bounded_evidence_profile=profile,formal_qualification=False,automatic_selection=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--ribbed',type=Path,required=True);p.add_argument('--ribbed-sha',required=True)
    p.add_argument('--dotted',type=Path,required=True);p.add_argument('--dotted-sha',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    reports={};pins={}
    for k in PATTERNS:reports[k],pins[k]=exact_archive(getattr(a,k),getattr(a,k+'_sha'),k)
    result=compare(reports);result['originals']=pins
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
