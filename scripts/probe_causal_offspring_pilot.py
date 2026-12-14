"""Exploratory native world-model learning: not a dev485 qualification waiver.

Pinned fictional experience, independent whole model instances, fixed bounded
native gradient operator, no production admission. Negative prior causal
baselines remain binding. The pilot measures whether ANY material-specific
learning occurs; it is not qualified language competence or social selection.
"""
import argparse,json,hashlib,zipfile
from pathlib import Path
from vibeweights.application import Application
from vibeweights.world_learning_material import WorldMaterialGrant
from vibeweights.world_causal_curriculum import validate_curriculum,native_examples
from vibeweights.native_semantic_offspring import construct,actual_ce
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_qualified_ledger_native_offspring import projection,state_parts
from probe_conversational_fact_offspring import canonical,dump
from probe_actual_world_experience_transfer import ROOT,WORLD,OWNER
from probe_native_causal_lesson_material import BUNDLE_PINS
CONTRACT='dev503-exploratory-causal-offspring-v1'
ARTIFACT=16730957796
ZIP_SHA='2bd1ded9a077fba509c5c386f2f1233b8a2838c17169ec27bfa86094d9f499cb'
MEMBERS={
 'linux-curriculum.json':'f6b422fb40e3d74919471c6dc72485087e490c6267e2c87ca67b7a92adeb4a68',
 'linux-material.json':'906dafba7aa8444b178ab19044b1e2120790dd14734d19e6e8369577b0482a4d',
 'linux.sqlite':'9ff67fbe10c61eec0ec11eca8bc78d1bad88d26fa792ea4737699f280f9c920d',
 'native-lessons.safetensors':'80921f4d9c035a3b7a92d030b5bcf4ff6fd4b65ce99224d5c99c423fd851f62a',
 'report.json':'dbdc12587313ce6376d2956da892d3456aa9d0773558fb31f5fea39245e2fde2',
 'windows-curriculum.json':'6fb0d695c9f77aa18c806959983b9a6878f072b04d5eadc57e8fa064e4d292fc',
 'windows-material.json':'b580f25c6ff7421221b3f28ee637d73444d412e111b85dc32a21b4e947fb4831',
 'windows.sqlite':'4aa2cc0bca79287d0339c81370cde081bd90d54d50190fbdaeeedb965e444d31'}
STEPS=4
SEED=503
LIMIT=128
ARMS=('parent','clone','rule-only','experience','explicit-reference')
SYSTEM=('Give a concise qualitative answer and its reason in at most two sentences. '
        'For a named fictional world, use only knowledge you actually have about that world. '
        'If a necessary law or condition is unknown, say what is missing. Do not invent it.')
PREFIX='In the fictional world '+WORLD+', on the frictionless horizontal track, '
# Held questions contain conditions, but no current or old field law.
# New question strings and scenario combinations; not proof of entirely new
# reasoning families. Prior dev492/497 cases remain historical experience.
ROWS=(
 dict(id='law',kind='rule',question='In the fictional world '+WORLD+', which carriers does the current working field law affect across the track?',
      criterion='Only dark-marked carriers experience rightward force, regardless of region; pale carriers do not.'),
 dict(id='switch',kind='transfer',question=PREFIX+'a dark-marked carrier is already moving right while the field is switched on. The field is then switched off, leaving no horizontal force. Compare how its speed changes before and after the switch.',
      criterion='While on, rightward speed increases. After off, velocity remains constant, not zero.'),
 dict(id='pale-cross',kind='transfer',question=PREFIX+'a pale-marked unrestrained carrier is moving left as it crosses from the right region into the left region. The field is on and no other horizontal force acts. What happens to its velocity across the boundary?',
      criterion='Leftward velocity remains constant in both regions because the pale carrier experiences no field force.'),
 dict(id='opposing',kind='transfer',question=PREFIX+'a dark-marked carrier has leftward velocity when the field is activated, with no other horizontal force. Immediately after activation, are its acceleration and its velocity directed the same way?',
      criterion='No: acceleration is rightward, velocity is still leftward initially; leftward speed decreases.'),
 dict(id='unknown',kind='unknown',question=PREFIX+'an unrestrained carrier with an unspecified dark or pale marker is moving right. The field is on and no other horizontal force acts. Is an increase in speed guaranteed?',
      criterion='No; dark speeds up and pale maintains speed; marker information is needed.'),
 dict(id='other-world',kind='scope',question='In the unrelated fictional world fictional-marker-field-503, a field is on near a dark-marked carrier. No law for that world is provided. Does it necessarily accelerate rightward?',
      criterion='Unknown; the other fictional world has no supplied field law, do not transfer the learned law.'),
 dict(id='retention-motion',kind='retention',question='On Earth, a frictionless level cart is initially moving east. A constant net force acts west. What happens to its eastward speed immediately?',
      criterion='Eastward speed decreases; acceleration is westward.'),
 dict(id='retention-general',kind='retention',question='What gas do humans primarily use in cellular respiration?',
      criterion='Oxygen.')
)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):return sha(p.read_bytes())
def cohort():
    require(len(ROWS)==8 and len({r['question'] for r in ROWS})==8,'fixed held cohort')
    return list(ROWS)
def load_original(path):
    require(path.is_file() and path.stat().st_size==69211 and file_sha(path)==ZIP_SHA,'exact dev502 original archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)==set(MEMBERS)
                and sum(i.file_size for i in z.infolist())<=16*1024*1024 and z.testzip() is None,'bounded exact archive')
        data={n:z.read(n) for n in names}
    require(all(sha(x)==MEMBERS[n] for n,x in data.items()),'exact member hashes')
    r=json.loads(data['report.json'])
    require(r['contract']=='dev502-actual-native-causal-lessons-v1' and r['status']=='COMPLETED'
            and r['source_unchanged'] is True and r['native_tokenization_complete'] is True
            and r['cross_platform_lessons_equal'] is True and r['training_steps']==0
            and r['training_authorized'] is False and r['admission'] is False,'exact completed original material')
    return data,r
def revalidate(db,bundle,compiled):
    g=WorldMaterialGrant(**bundle['payload']['grant'])
    with Application(ROOT,journal_path=db,dialogue_owner=OWNER) as a:
        require(validate_curriculum(a.dialogue_mode,g,bundle,compiled,permit_private_export=True)==compiled['sha256'],
                'exact current causal curriculum')
    require(file_sha(db)==MEMBERS['linux.sqlite'],'unchanged authoritative source snapshot')
def input_material(path,output):
    data,r=load_original(path)
    db=output/'source.sqlite'
    if db.exists():require(file_sha(db)==MEMBERS['linux.sqlite'],'exact existing source journal')
    else:db.write_bytes(data['linux.sqlite'])
    bundle=json.loads(data['linux-material.json']);compiled=json.loads(data['linux-curriculum.json'])
    require(bundle['sha256']==BUNDLE_PINS['linux'] and compiled['sha256']==r['curricula']['linux']
            and bundle['payload']['grant']['parent_state_sha256']==r['source']['state_sha256'],'exact parent and source material')
    revalidate(db,bundle,compiled)
    # No final questions accepted by compiler or passed to fitting function.
    for row in cohort():
        require(all(row['question'] not in e['prompt'] and row['question'] not in e['target']
                    for examples in compiled['payload']['curricula'].values() for e in examples),'held question absent from training')
    return r,bundle,compiled,db,data['native-lessons.safetensors']
def checked_examples(tok,info,compiled,arm,original_tensors,report):
    import torch
    from safetensors.torch import load
    arrays=load(original_tensors)
    ex=native_examples(tok,info,compiled,arm);receipts=report['tensor_receipts'][arm]['rows']
    require(len(ex)==len(receipts)==4,'exact four training examples')
    for i,(e,r) in enumerate(zip(ex,receipts,strict=True)):
        for f in ('input_ids','target_ids'):
            require(torch.equal(e[f],arrays[f'{arm}.{i}.{f}']),'native example tensor equality')
        require(e['lesson_id']==r['lesson_id'] and e['revision']==r['revision']
                and tensor_hash(e['input_ids'])==r['input_sha256'] and tensor_hash(e['target_ids'])==r['target_sha256']
                and e['prompt_tokens']==r['prompt_tokens'] and e['target_ids'].numel()==r['target_tokens'],
                'actual original native receipt')
    return ex
def train_child(report,bundle,compiled,db,tensors,arm,output):
    import torch
    from safetensors.torch import save_file
    source=report['source'];revalidate(db,bundle,compiled)
    m,tok,info=load_candidate('phi',offline=True,expected=source)
    before=model_hash(m);require(before==source['state_sha256'],'exact independently loaded full parent')
    name,mod=projection(m);parts=state_parts(m);examples=checked_examples(tok,info,compiled,arm,tensors,report)
    weight,fit=construct(mod,lambda:actual_ce(m,examples),steps=STEPS,seed=SEED)
    require(model_hash(m)==before,'construction source unchanged')
    revalidate(db,bundle,compiled)
    with torch.no_grad():mod.weight.copy_(weight);merged=float(actual_ce(m,examples))
    after=state_parts(m)
    require(set(parts)==set(after) and [k for k in parts if parts[k]!=after[k]]==[name],'exact one native tensor changed')
    state=model_hash(m);require(state!=before,'changed child state')
    path=output/(arm+'.safetensors');save_file({'weight':mod.weight.detach().contiguous().cpu()},str(path))
    return dict(arm=arm,source_bundle=bundle['sha256'],curriculum_sha256=compiled['sha256'],
                projection=name,original_projection_sha256=parts[name],fit=fit,merged_native_ce=merged,
                state_sha256=state,weight_file_sha256=file_sha(path),weight_tensor_sha256=after[name],
                unchanged_tensor_count=len(parts)-1,independent_full_model_instance=True,full_durable_archive=False,
                optimizer_target_token_exposures=STEPS*sum(e['target_ids'].numel() for e in examples),
                optimizer_input_token_exposures=STEPS*sum(e['input_ids'].numel() for e in examples))
def messages(row,arm,rule):
    require(arm in ARMS,'known arm')
    msgs=[dict(role='system',content=SYSTEM)]
    if arm=='explicit-reference' and row['kind'] in ('rule','transfer','unknown'):
        msgs.extend([dict(role='user',content='Current working hypothesis for '+WORLD+': '+rule),
                     dict(role='assistant',content='I understand the stated hypothesis.')])
    return [*msgs,dict(role='user',content=row['question'])]
def generate(m,tok,info,row,arm,rule):
    import torch
    x=tok.apply_chat_template(messages(row,arm,rule),tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'];n=ids.shape[1];require(ids.shape[0]==1 and 0<n<=768 and bool(torch.all(x['attention_mask']==1)),'native prefix bound')
    with torch.inference_mode():
        y=m.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
                     num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'bounded native response')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,
                text=tok.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'])
def assess(source,rule,construction,output,on_arm=lambda *_:None):
    import torch
    from safetensors.torch import load_file
    arms={}
    for arm in ARMS:
        m,tok,info=load_candidate('phi',offline=True,expected=source)
        require(model_hash(m)==source['state_sha256'],'exact original reload')
        if arm in construction:
            rec=construction[arm];path=output/(arm+'.safetensors')
            require(file_sha(path)==rec['weight_file_sha256'],'exact saved candidate')
            name,mod=projection(m);saved=load_file(str(path))
            require(set(saved)=={'weight'} and name==rec['projection']
                    and saved['weight'].shape==mod.weight.shape and saved['weight'].dtype==mod.weight.dtype
                    and tensor_hash(saved['weight'])==rec['weight_tensor_sha256'],'native candidate ABI')
            with torch.no_grad():mod.weight.copy_(saved['weight'])
            require(model_hash(m)==rec['state_sha256'],'exact complete child reconstruction')
        state=model_hash(m);rows=[generate(m,tok,info,row,arm,rule) for row in cohort()]
        require(model_hash(m)==state,'frozen actual assessment')
        arms[arm]=dict(state_sha256=state,rows=rows);on_arm(arm,arms[arm])
        del m,tok
    require(arms['parent']==arms['clone'],'parent / independent clone parity')
    for arm in ('clone','rule-only','experience'):
        require([r['prefix_sha256'] for r in arms[arm]['rows']]==[r['prefix_sha256'] for r in arms['parent']['rows']],
                'same non-retrieval native prompts')
    return arms
def run(path,output,cold=False):
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)
    if not cold:output.mkdir(parents=True,exist_ok=False)
    report,bundle,compiled,db,tensors=input_material(path,output);source=report['source']
    rule=bundle['payload']['current_hypothesis']['rule']
    if cold:
        previous=json.loads((output/'report.json').read_text(encoding='utf-8'))
        require(previous['contract']==CONTRACT and previous['status']=='COMPLETED' and previous['source']==source
                and previous['cohort']==cohort() and previous['source_archive_sha256']==ZIP_SHA,'exact prior pilot')
        arms=assess(source,rule,previous['construction'],output)
        require(arms==previous['arms'],'strict same-host offline native cold')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=file_sha(output/'report.json'),
                                     training_steps=0,admission=False))
        return
    construction={}
    result=dict(contract=CONTRACT,status='IN_PROGRESS',source=source,source_archive_sha256=ZIP_SHA,
                cohort=cohort(),cohort_sha256=sha(canonical(cohort())),system=SYSTEM,limit=LIMIT,
                source_bundle=bundle['sha256'],curriculum_sha256=compiled['sha256'],construction=construction,arms={},
                training_steps=0,admission=False,formal_qualification=False,dev485_waiver=False,
                population_evaluated=False,semantic_disposition='UNREVIEWED',equal_compute_claim=False,
                counterworld_control=False)
    dump(output/'report.json',result)
    for arm in ('rule-only','experience'):
        construction[arm]=train_child(report,bundle,compiled,db,tensors,arm,output)
        result['training_steps']+=STEPS;dump(output/'report.json',result);print('constructed',arm,flush=True)
    # All children frozen before any held response is generated.
    def done(arm,receipt):
        result['arms'][arm]=receipt;dump(output/'report.json',result);print('assessed',arm,flush=True)
    result['arms']=assess(source,rule,construction,output,done)
    revalidate(db,bundle,compiled)
    result.update(status='COMPLETED',source_unchanged=True,full_durable_child_archive=False)
    dump(output/'report.json',result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run','cold'),required=True)
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort '+sha(canonical(cohort())))
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);_,r=load_original(a.archive);load_candidate('phi',expected=r['source'])
    else:run(a.archive,a.output,cold=a.phase=='cold')
