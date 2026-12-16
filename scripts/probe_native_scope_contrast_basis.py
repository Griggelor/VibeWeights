"""Disposable native contextual fit with fixed verified parent rehearsal.
Uses the existing explicitly approximate, per-basis native parity-probed operator.
No production training permission, no dev485 waiver, no held selection.
"""
import argparse,gc,json
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant
from vibeweights.context_responsive_material import compile_context,validate_context,native_examples
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import fit_basis,STEPS
from vibeweights.native_context_contrast_basis import contrast_basis
from native_scope_contrast_basis import scope_basis
from scope_contrast_practice_material import compile_scope,examples as scope_examples
from vibeweights.dialogue_learning import require,pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection,state_parts
from probe_native_answer_competition import merge_receipt,sha
from probe_scoped_causal_learning import generate
from probe_conversational_fact_offspring import dump
from audit_actual_update_geometry import PARENT
from cohort_scope_contrast_basis import cohort,assess,assess_anchor,totals,WORLD,TRAIN_OTHER,LIMIT,ARMS,MODES,PATTERNS,anchors,anchor_material,examples as rehearsal_examples,curricula

CONTRACT='dev656-native-scope-contrast-basis-v1'
ROOT=Path(__file__).resolve().parents[1]
def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(656)
def material(path,pattern):
    owner='context-656-'+pattern
    f=dict(subject='The eastward field of '+WORLD,relation='acts on',value=pattern+' capsules only')
    with Application(ROOT,journal_path=path,dialogue_owner=owner) as app:
        h=app.semantic_fact(f['subject']+' acts on '+f['value']+'.',world=WORLD,action='propose',fact=f)
        a=app.semantic_fact('Adopt this exact fictional assumption.',world=WORLD,action='adopt',proposal_id=h['record'],expected=None)
        require(a['status']=='SCOPED_ASSUMPTION' and a['statement']==f and not a['verified'],'private fictional source assumption')
        g=MaterialGrant('grant-'+owner,owner,WORLD,(a['record'],),PARENT,STEPS)
        b=app.semantic_learning_material(g,permit_private_export=True)
        c=compile_context(app.dialogue_mode,g,b,training_other=TRAIN_OTHER,permit_private_export=True)
    return g,b,c
def revalidate(path,g,b,c):
    with Application(ROOT,journal_path=path,dialogue_owner=g.owner) as app:
        require(validate_context(app.dialogue_mode,g,b,c,training_other=TRAIN_OTHER,
            permit_private_export=True)==c['sha256'],'exact live contextual source material')
def read_material(output,r):
    b=json.loads((output/'bundle.json').read_text(encoding='utf-8'));c=json.loads((output/'compiled.json').read_text(encoding='utf-8'))
    gp=dict(b['payload']['grant']);gp['revisions']=tuple(gp['revisions']);g=MaterialGrant(**gp)
    revalidate(output/'source.sqlite',g,b,c)
    require(b['sha256']==r['source_bundle'] and c['sha256']==r['compiled_sha256']
        and sha(output/'source.sqlite')==r['journal_sha256'],'exact frozen private material source')
    return g,b,c
def train(pattern,output):
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,info=load_candidate('phi',offline=True);require(model_hash(m)==PARENT,'exact frozen parent')
    db=output/'source.sqlite';g,b,c=material(db,pattern);revalidate(db,g,b,c)
    dump(output/'bundle.json',b);dump(output/'compiled.json',c)
    held=cohort(pattern)
    require(not {q['prompt'] for q in held}&({q['prompt'] for q in anchors()}|
        {q['prompt'] for q in c['payload']['curricula']['context-contrast']}),'disjoint held questions')
    receipts=[]
    for q in anchors():
        answer=generate(m,t,info,q['prompt'],limit=LIMIT)
        receipts.append(dict(task=q,answer=answer,assessment=assess_anchor(q,answer)))
    dump(output/'anchor-attempts.json',dict(source=info,rows=receipts,held_material_present=False))
    require(model_hash(m)==PARENT,'unchanged frozen parent after rehearsal capture')
    if not all(v['assessment']['verified'] for v in receipts):
        dump(output/'report.json',dict(contract=CONTRACT,status='ANCHOR_REFUSED',pattern=pattern,source=info,
            cohort=held,cohort_sha256=pin(held),anchor_attempts=receipts,training_steps=0,admission=False))
        require(False,'all fixed parent anchors must pass before fitting')
    anchors_bound=anchor_material(receipts,PARENT)
    dump(output/'anchors.json',anchors_bound)
    common=native_examples(t,info,c,'context-contrast')
    scope_material=compile_scope(b,c,WORLD,TRAIN_OTHER)
    require(not {q['prompt'] for q in held}&{q['prompt'] for q in scope_material['payload']['rows']},'disjoint new scope practice')
    dump(output/'scope-material.json',scope_material)
    scope=scope_examples(t,info,scope_material,b,c,WORLD,TRAIN_OTHER)
    examples=curricula(common,rehearsal_examples(t,info,anchors_bound,PARENT),scope)
    shared=TargetTailReplay(m,common);aligned,contrast,base_geometry=contrast_basis(shared,(WORLD,TRAIN_OTHER))
    scope_cache=TargetTailReplay(m,scope);candidate,geometry,activations=scope_basis(scope_cache,contrast)
    require(scope_cache.parent_sha==PARENT,'same exact scope activation source')
    scope_cache_sha=scope_cache.cache_sha;del scope_cache
    save_file(activations,str(output/'scope-activations.safetensors'))
    bases=dict(zip(MODES,(contrast,candidate),strict=True))
    save_file(bases,str(output/'bases.safetensors'))
    require(shared.parent_sha==PARENT,'same native basis source')
    common_pin=shared.cache_sha;del shared
    name,module=projection(m);before=state_parts(m)
    r=dict(contract=CONTRACT,status='TRAINING',pattern=pattern,cohort=held,cohort_sha256=pin(held),
        source=info,source_bundle=b['sha256'],compiled_sha256=c['sha256'],journal_sha256=sha(db),
        basis_sha256={k:tensor_hash(a) for k,a in bases.items()},basis_file_sha256=sha(output/'bases.safetensors'),
        basis_geometry=geometry,base_geometry=base_geometry,shared_context_cache_sha256=common_pin,
        scope_material_sha256=scope_material['sha256'],scope_cache_sha256=scope_cache_sha,
        scope_activation_file_sha256=sha(output/'scope-activations.safetensors'),
        anchor_material_sha256=anchors_bound['sha256'],anchor_generation_calls=len(receipts),
        construction={},arms={},training_steps=0,admission=False,dev485_waiver=False)
    dump(output/'report.json',r)
    for arm in MODES:
        revalidate(db,g,b,c);ex=examples[arm];cache=TargetTailReplay(m,ex);a=bases[arm]
        require(cache.parent_sha==PARENT and tensor_hash(a)==r['basis_sha256'][arm],'fixed pre-held per-arm basis')
        w,record=fit_basis(cache,a,arm,permit_approximate_research=True)
        record['input_token_count']=sum(e['input_ids'].numel() for e in ex)
        record['target_token_count']=sum(e['target_ids'].numel() for e in ex)
        record['row_count']=len(ex)
        record['training_examples_sha256']=pin([{k:tensor_hash(e[k]) for k in ('input_ids','target_ids')} for e in ex])
        if w is not None:
            revalidate(db,g,b,c)
            merge_receipt(m,module,name,before,PARENT,ex,w,output/(arm+'.safetensors'),record)
            r['training_steps']+=record['steps']
        r['construction'][arm]=record;dump(output/'report.json',r);del w,cache
    require(len({v['training_examples_sha256'] for v in r['construction'].values()})==1
        and len({(v['input_token_count'],v['target_token_count']) for v in r['construction'].values()})==1,
        'exact same training material and token counts')
    require(model_hash(m)==PARENT and sha(db)==r['journal_sha256'],'unchanged parent and private source')
    r.update(status='CONSTRUCTED',all_candidates_frozen_before_held=True)
    dump(output/'report.json',r)
def evaluate(pattern,output,r):
    arms={}
    for arm in ARMS:
        if arm!='parent' and r['construction'][arm]['status']!='CONSTRUCTED':continue
        m,t,info=load_candidate('phi',offline=True,expected=r['source'])
        require(model_hash(m)==PARENT,'independent exact parent')
        if arm!='parent':
            rec=r['construction'][arm];f=output/(arm+'.safetensors');require(sha(f)==rec['weight_file_sha256'],'exact candidate bytes')
            name,module=projection(m);w=load_file(str(f))
            require(set(w)=={'weight'} and name==rec['projection'] and w['weight'].shape==module.weight.shape
                and w['weight'].dtype==module.weight.dtype and tensor_hash(w['weight'])==rec['weight_tensor_sha256'],'exact candidate tensor')
            with torch.no_grad():module.weight.copy_(w['weight'])
            require(model_hash(m)==rec['state_sha256'],'exact independently reconstructed child state')
        state=model_hash(m);rows=[]
        for q in cohort(pattern):
            a=generate(m,t,info,q['prompt'],limit=LIMIT);rows.append(dict(id=q['id'],answer=a,assessment=assess(q,a)))
        require(model_hash(m)==state,'frozen native evaluation')
        arms[arm]=dict(state_sha256=state,rows=rows,totals=totals(rows));del m,t;gc.collect()
    require(all([q['answer']['prefix_sha256'] for q in v['rows']]==[q['answer']['prefix_sha256'] for q in arms['parent']['rows']] for v in arms.values()),'matched actual question prefixes')
    return arms
def read_report(pattern,output,status):
    r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']==status and r['pattern']==pattern
        and r['cohort']==cohort(pattern) and r['cohort_sha256']==pin(cohort(pattern)),'exact prospective report')
    _,b,c=read_material(output,r)
    scope=json.loads((output/'scope-material.json').read_text(encoding='utf-8'))
    require(scope==compile_scope(b,c,WORLD,TRAIN_OTHER) and scope['sha256']==r['scope_material_sha256'],
        'exact frozen paired scope practice')
    require(sha(output/'scope-activations.safetensors')==r['scope_activation_file_sha256'],'exact saved scope activations')
    act=load_file(str(output/'scope-activations.safetensors'))
    from vibeweights.native_full_material import tensor_sha
    require(set(act)=={'scope-same','scope-other'} and [tensor_sha(act[k]) for k in ('scope-same','scope-other')]==r['basis_geometry']['scope_activation_sha256'],
        'exact original saved practice activation identities')
    m=json.loads((output/'anchors.json').read_text(encoding='utf-8'))
    require(m==anchor_material(m['payload']['rows'],PARENT) and m['sha256']==r['anchor_material_sha256']
        and r['anchor_generation_calls']==4,'exact frozen parent rehearsal')
    require(sha(output/'bases.safetensors')==r['basis_file_sha256'],'exact saved basis file')
    bs=load_file(str(output/'bases.safetensors'))
    require(set(bs)==set(MODES) and {k:tensor_hash(a) for k,a in bs.items()}==r['basis_sha256']
        and all(r['construction'][k]['probe']['basis_sha256']==r['basis_sha256'][k] for k in MODES),
        'exact recorded basis identity')
    return r
def run(pattern,output,cold=False):
    setup();r=read_report(pattern,output,'COMPLETED' if cold else 'CONSTRUCTED');arms=evaluate(pattern,output,r)
    if cold:
        require(arms==r['arms'],'exact independent native cold response replay')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
            native_generation_calls=len(arms)*14,training_steps=0,admission=False))
    else:
        r.update(status='COMPLETED',arms=arms,native_generation_calls=len(arms)*14,
            approximate_operator_only=True,full_durable_child_archive=False,automatic_selection=False,
            context_free_recall_distinct_from_conditional_context=True,parent_rehearsal_not_adopted_fact=True,matched_rows_and_training_token_counts=True,matched_actual_compute=False,practice_anchor_generation_calls=4,
            general_semantic_qualification=False,admission=False)
        dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','train','run','cold'))
    p.add_argument('--pattern',choices=PATTERNS);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='train':train(a.pattern,a.output)
    else:run(a.pattern,a.output,cold=a.phase=='cold')
