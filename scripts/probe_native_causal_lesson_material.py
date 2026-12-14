"""Reproduce actual reviewed world experience as native causal lessons.
No optimizer, candidate weight write or training authorization.
"""
import argparse,json,hashlib
from pathlib import Path
from vibeweights.application import Application
from vibeweights.world_learning_material import WorldMaterialGrant
from vibeweights.world_causal_curriculum import compile_curriculum,validate_curriculum,native_examples
from probe_actual_world_experience_transfer import collect,ROOT,WORLD,SLOT,OWNER,PINS
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import canonical,dump
CONTRACT='dev502-actual-native-causal-lessons-v1'
BUNDLE_PINS={'linux':'5b2044469d6ef99fc213bea453c308d871b635b34d2888d8f16474c331ee3e4b',
             'windows':'f73606d353558970ae7d51ac260316e9dcddf364f489c82d4ee46185f2f26bd7'}

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def material(folder,output):
    output.mkdir(parents=True,exist_ok=False)
    source,exports,_=collect(folder,output)
    require({k:v['sha256'] for k,v in exports.items()}==BUNDLE_PINS,'exact previous dev497 material')
    compiled={}
    for os,b in exports.items():
        g=WorldMaterialGrant(**b['payload']['grant'])
        db=output/(os+'.sqlite')
        before=sha(db)
        with Application(ROOT,journal_path=db,dialogue_owner=OWNER) as a:
            c=compile_curriculum(a.dialogue_mode,g,b,permit_private_export=True)
            require(validate_curriculum(a.dialogue_mode,g,b,c,permit_private_export=True)==c['sha256'],'current exact curriculum')
        with Application(ROOT,journal_path=db,dialogue_owner=OWNER) as a:
            require(compile_curriculum(a.dialogue_mode,g,b,permit_private_export=True)==c,'cold curriculum equality')
        require(sha(db)==before,'source ledger unchanged')
        compiled[os]=c;dump(output/(os+'-curriculum.json'),c)
    a,b=(compiled[k]['payload']['curricula'] for k in ('linux','windows'))
    require(a==b,'cross-platform exact lesson content')
    require(len(a['rule-only'])==len(a['experience'])==4,'fixed actual material size')
    report=dict(contract=CONTRACT,status='MATERIAL_COMPILED',source=source,
                source_artifacts={k:p['id'] for k,p in PINS.items()},source_bundle_pins=BUNDLE_PINS,
                curricula={k:v['sha256'] for k,v in compiled.items()},
                cross_platform_lessons_equal=True,lesson_count_per_arm=4,
                native_tokenization_complete=False,training_steps=0,child_created=False,admission=False)
    dump(output/'report.json',report)
    return report,compiled['linux']

def tokenize(folder,output):
    import torch
    from safetensors.torch import save_file,load_file
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(502)
    report,c=material(folder,output)
    m,t,info=load_candidate('phi',offline=True,expected=report['source'])
    before=model_hash(m);require(before==report['source']['state_sha256'],'exact native source identity')
    arrays={};receipts={}
    for arm in ('rule-only','experience'):
        examples=native_examples(t,info,c,arm);rows=[]
        for i,e in enumerate(examples):
            k=f'{arm}.{i}'
            for field in ('input_ids','target_ids'):
                arrays[k+'.'+field]=e[field].contiguous()
            rows.append(dict(lesson_id=e['lesson_id'],revision=e['revision'],
                             input_sha256=tensor_hash(e['input_ids']),target_sha256=tensor_hash(e['target_ids']),
                             prompt_tokens=e['prompt_tokens'],target_tokens=e['target_ids'].numel()))
        receipts[arm]=dict(rows=rows,input_tokens=sum(arrays[f'{arm}.{i}.input_ids'].numel() for i in range(len(rows))),
                           target_tokens=sum(r['target_tokens'] for r in rows))
    path=output/'native-lessons.safetensors';save_file(arrays,str(path));restored=load_file(str(path))
    require(set(arrays)==set(restored) and all(torch.equal(v,restored[k]) for k,v in arrays.items()),'exact native lesson tensor reload')
    require(model_hash(m)==before,'no model material change')
    report.update(status='COMPLETED',native_tokenization_complete=True,source_unchanged=True,
                  native_lesson_sha256=sha(path),tensor_receipts=receipts,equal_compute_claim=False,
                  training_authorized=False)
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('material','prepare','tokenize'),required=True)
    p.add_argument('--folder',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='material':material(a.folder,a.output)
    elif a.phase=='prepare':
        from probe_actual_world_experience_transfer import load_archive
        import torch
        torch.set_num_threads(2)
        source=json.loads(load_archive(a.folder,'original')['report.json'])['source']
        load_candidate('phi',expected=source)
    else:tokenize(a.folder,a.output)
