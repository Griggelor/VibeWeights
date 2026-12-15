"""Disposable native context-responsive fit, two curricula on the same frozen parent.
Uses the existing explicitly approximate, per-basis native parity-probed operator.
No production training permission, no dev485 waiver, no held selection.
"""
import argparse,gc,json
from pathlib import Path
import torch
from safetensors.torch import load_file
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant
from vibeweights.context_responsive_material import compile_context,validate_context,native_examples,MODES,PATTERNS
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis,fit_basis,STEPS
from vibeweights.dialogue_learning import require,pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from probe_qualified_ledger_native_offspring import projection,state_parts
from probe_native_answer_competition import merge_receipt,sha
from probe_scoped_causal_learning import generate
from probe_conversational_fact_offspring import dump
from audit_actual_update_geometry import PARENT
from cohort_native_context_learning import cohort,assess,totals,WORLD,TRAIN_OTHER,LIMIT,ARMS

CONTRACT='dev592-native-context-responsive-learning-v1'
ROOT=Path(__file__).resolve().parents[1]
def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(592)
def material(path,pattern):
    owner='context-592-'+pattern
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
    examples={k:native_examples(t,info,c,k) for k in MODES}
    require(all(torch.equal(a['input_ids'],v['input_ids']) and torch.equal(a['target_ids'],v['target_ids'])
        for a,v in zip(examples['recall-only'][:3],examples['context-contrast'][:3],strict=True)),'common actual native examples')
    held=cohort(pattern);require(not {q['prompt'] for q in held}&{q['prompt'] for arm in MODES for q in c['payload']['curricula'][arm]},'disjoint held questions')
    shared=TargetTailReplay(m,examples['recall-only'][:3]);a=basis(shared,'aligned')
    require(shared.parent_sha==PARENT,'same native basis source')
    common_pin=shared.cache_sha;del shared
    name,module=projection(m);before=state_parts(m)
    r=dict(contract=CONTRACT,status='TRAINING',pattern=pattern,cohort=held,cohort_sha256=pin(held),
        source=info,source_bundle=b['sha256'],compiled_sha256=c['sha256'],journal_sha256=sha(db),
        shared_basis_sha256=tensor_hash(a),shared_recall_cache_sha256=common_pin,
        construction={},arms={},training_steps=0,admission=False,dev485_waiver=False)
    dump(output/'report.json',r)
    for arm in MODES:
        revalidate(db,g,b,c);ex=examples[arm];cache=TargetTailReplay(m,ex)
        require(cache.parent_sha==PARENT and tensor_hash(a)==r['shared_basis_sha256'],'same fixed shared basis')
        w,record=fit_basis(cache,a,arm,permit_approximate_research=True)
        record['input_token_count']=sum(e['input_ids'].numel() for e in ex)
        record['target_token_count']=sum(e['target_ids'].numel() for e in ex)
        record['row_count']=len(ex)
        if w is not None:
            revalidate(db,g,b,c)
            merge_receipt(m,module,name,before,PARENT,ex,w,output/(arm+'.safetensors'),record)
            r['training_steps']+=record['steps']
        r['construction'][arm]=record;dump(output/'report.json',r);del w,cache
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
    read_material(output,r);return r
def run(pattern,output,cold=False):
    setup();r=read_report(pattern,output,'COMPLETED' if cold else 'CONSTRUCTED');arms=evaluate(pattern,output,r)
    if cold:
        require(arms==r['arms'],'exact independent native cold response replay')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha(output/'report.json'),
            native_generation_calls=len(arms)*12,training_steps=0,admission=False))
    else:
        r.update(status='COMPLETED',arms=arms,native_generation_calls=len(arms)*12,
            approximate_operator_only=True,full_durable_child_archive=False,automatic_selection=False,
            context_free_recall_distinct_from_conditional_context=True,matched_row_count_not_token_compute=True,
            general_semantic_qualification=False,admission=False)
        dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','train','run','cold'))
    p.add_argument('--pattern',choices=PATTERNS);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_candidate('phi')
    elif a.phase=='train':train(a.pattern,a.output)
    else:run(a.pattern,a.output,cold=a.phase=='cold')
