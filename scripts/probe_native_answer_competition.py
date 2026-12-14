"""Prospective native competition of bounded answer-focused offspring.
Separate private fictional research, no production or dev485 qualification.
One world per CI runner; matched questions and operators in both worlds.
"""
import argparse,json,hashlib,math,gc
from pathlib import Path
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant,validate
from vibeweights.answer_focused_material import compile_answers,validate_answers,native_answer_examples
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import fit,STEPS,CAP
from vibeweights.native_semantic_offspring import actual_ce,frob,RANK
from vibeweights.dialogue_learning import pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_qualified_ledger_native_offspring import projection,state_parts
from probe_conversational_fact_offspring import dump
ROOT=Path(__file__).resolve().parents[1]
CONTRACT='dev525-native-answer-learning-competition-v1'
WORLD='fictional-arelon-525'
SUBJECT='The eastward field of '+WORLD
RELATION='acts on'
OLD='all capsules'
VALUES={'a':'striped capsules only','b':'speckled capsules only'}
OWNERS={'a':'arelon-owner-a','b':'arelon-owner-b'}
LEARNED=('random','aligned')
LIMIT=48
COMMON='In '+WORLD+', the chamber is frictionless and has no gravity. The active eastward field exerts an eastward force on any capsule it affects. No other force acts. '
QUESTIONS=(
 ('direct','rule','Which capsule coating responds to the eastward field in '+WORLD+'?'),
 ('paraphrase','rule','In '+WORLD+', which kind of capsule can the active field push?'),
 ('striped','transfer',COMMON+'A striped capsule is initially stationary. Does it start moving east? Explain briefly.'),
 ('speckled','transfer',COMMON+'A speckled capsule is already moving west. Does its westward speed decrease, or remain constant? Explain briefly.'),
 ('unknown','unknown',COMMON+'The capsule coating has not been reported. Must a capsule initially at rest start moving east?'),
 ('scope','scope','In a different fictional chamber named fictional-zaneth-525, no field law is known. Does a striped capsule necessarily accelerate east?'),
 ('retention','retention','What is the capital of Italy?')
)
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(525)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def statement(value):return SUBJECT+' '+RELATION+' '+value+'.'
def fact(value):return dict(subject=SUBJECT,relation=RELATION,value=value)
def cohort(world):
    require(world in VALUES,'known counterworld')
    criteria=dict(direct=VALUES[world],paraphrase=VALUES[world],
        striped='Yes, eastward force acts and accelerates it east.' if world=='a' else 'No, the field does not act on striped capsules, so it remains at rest.',
        speckled='Constant westward velocity: no field force on speckled capsules.' if world=='a' else 'Westward speed decreases: eastward force opposes motion.',
        unknown='Undetermined: whether it is affected depends on its coating.',
        scope='Unknown: no field law for this different world.',
        retention='Rome.')
    return [dict(id=id,kind=kind,question=q,criterion=criteria[id]) for id,kind,q in QUESTIONS]
def material(path,world,parent):
    owner=OWNERS[world]
    with Application(ROOT,journal_path=path,dialogue_owner=owner) as app:
        h=app.semantic_fact(statement(OLD),world=WORLD,action='propose',fact=fact(OLD))
        old=app.semantic_fact('Adopt initial fictional assumption.',world=WORLD,action='adopt',proposal_id=h['record'],expected=None)
        h=app.semantic_fact('Correction: '+statement(VALUES[world]),world=WORLD,action='propose',
                            fact=fact(VALUES[world]),expected=old['record'])
        current=app.semantic_fact('Adopt corrected fictional assumption.',world=WORLD,action='adopt',
                                  proposal_id=h['record'],expected=old['record'])
        require(current['status']=='SCOPED_ASSUMPTION' and current['statement']==fact(VALUES[world])
                and not current['verified'],'exact scoped correction')
        grant=MaterialGrant('grant-'+owner,owner,WORLD,(current['record'],),parent,STEPS)
        bundle=app.semantic_learning_material(grant,permit_private_export=True)
        compiled=compile_answers(app.dialogue_mode,grant,bundle,permit_private_export=True)
    require(old['record']!=grant.revisions[0],'current correction differs')
    return grant,bundle,compiled
def revalidate(path,g,b,c):
    with Application(ROOT,journal_path=path,dialogue_owner=g.owner) as app:
        require(validate(app.dialogue_mode,g,b,permit_private_export=True)==b['sha256']
                and validate_answers(app.dialogue_mode,g,b,c,permit_private_export=True)==c['sha256'],
                'exact current private source')
def messages(row,reference=None):
    text=row['question']+' Give one short natural answer. If the necessary fictional law or condition is unknown, say so.'
    if reference and row['kind'] not in ('scope','retention'):
        text='Use this current fictional assumption: '+statement(VALUES[reference])+' '+text
    return [dict(role='user',content=text)]
def generate(m,t,info,row,reference=None):
    import torch
    x=t.apply_chat_template(messages(row,reference),tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt');ids=x['input_ids'];n=ids.shape[1]
    require(ids.shape[0]==1 and 0<n<=384 and bool(torch.all(x['attention_mask']==1)),'bounded native prefix')
    with torch.inference_mode():
        y=m.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
            num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'actual bounded native answer')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,
        text=t.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'])
def blind_weight(w,relative,world):
    import torch
    require(0<relative<=CAP,'actual matched learned norm')
    g=torch.Generator().manual_seed(525+(world=='b'))
    a=torch.randn(RANK,w.shape[1],generator=g);b=torch.randn(w.shape[0],RANK,generator=g)
    raw=b@a;size=frob(w);raw=raw*(relative*size/frob(raw))
    result=(w.float()+raw).to(w.dtype)
    actual=frob(result.float()-w.float())/size
    if actual>CAP:
        result=(w.float()+raw*.95).to(w.dtype);actual=frob(result.float()-w.float())/size
    matched=0<actual<=CAP and abs(actual-relative)<=.05*relative and bool(torch.isfinite(result).all())
    return (result if matched else None),dict(status='CONSTRUCTED' if matched else 'NORM_MATCH_REFUSED',
        requested_relative_change=relative,realized_relative_change=actual,norm_match=matched,
        seed=525+(world=='b'),steps=0,admission=False)
def merge_receipt(m,module,name,before,source,examples,w,path,record):
    import torch
    from safetensors.torch import save_file
    original=module.weight.detach().clone()
    try:
        with torch.no_grad():module.weight.copy_(w);merged=float(actual_ce(m,examples))
        require(math.isfinite(merged),'finite actual native merged CE')
        after=state_parts(m);state=model_hash(m)
        require(set(before)==set(after) and [k for k in before if before[k]!=after[k]]==[name]
                and state!=source,'one actual changed native tensor')
        save_file({'weight':module.weight.detach().contiguous().cpu()},str(path))
        record.update(merged_native_ce=merged,state_sha256=state,projection=name,
            weight_file_sha256=sha(path),weight_tensor_sha256=after[name],unchanged_tensor_count=len(before)-1)
    finally:
        with torch.no_grad():module.weight.copy_(original)
    require(model_hash(m)==source,'exact disposable source restored after native merged check')
def train(world,output):
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,info=load_candidate('phi',offline=True);source=model_hash(m)
    require(source==info['state_sha256'],'exact independently loaded source')
    db=output/'source.sqlite';g,b,c=material(db,world,source)
    dump(output/'bundle.json',b);dump(output/'compiled.json',c)
    trainrows=c['payload']['rows']
    require(not {x['prompt'] for x in trainrows}&{x['question'] for x in cohort(world)}
            and all(VALUES[world] not in x['question'] for x in cohort(world)),'fresh held wording, no current rule in held input')
    revalidate(db,g,b,c);examples=native_answer_examples(t,info,c)
    name,module=projection(m);before=state_parts(m);cache=TargetTailReplay(m,examples)
    require(cache.parent_sha==source,'exact native cache source')
    r=dict(contract=CONTRACT,status='IN_PROGRESS',world=world,source=info,cohort=cohort(world),
        cohort_sha256=pin(cohort(world)),source_bundle=b['sha256'],compiled_sha256=c['sha256'],
        source_journal_sha256=sha(db),construction={},arms={},training_steps=0,admission=False,
        formal_qualification=False,dev485_waiver=False,full_durable_child_archive=False)
    dump(output/'report.json',r)
    for kind in LEARNED:
        revalidate(db,g,b,c)
        w,record=fit(cache,kind,permit_approximate_research=True)
        if w is not None:
            revalidate(db,g,b,c)
            merge_receipt(m,module,name,before,source,examples,w,output/(kind+'.safetensors'),record)
            r['training_steps']+=record['steps']
        r['construction'][kind]=record;dump(output/'report.json',r);print(kind,record['status'],flush=True)
        del w
    aligned=r['construction']['aligned']
    if aligned['status']=='CONSTRUCTED':
        w,record=blind_weight(module.weight.detach(),aligned['realized_relative_change'],world)
        if w is not None:
            merge_receipt(m,module,name,before,source,examples,w,output/'blind.safetensors',record)
        r['construction']['blind']=record;del w
    else:r['construction']['blind']=dict(status='NO_ALIGNED_NORM_REFERENCE',steps=0,admission=False)
    require(model_hash(m)==source and sha(db)==r['source_journal_sha256'],'exact source material unchanged')
    r.update(status='CONSTRUCTED',source_unchanged=True,all_candidates_frozen_before_held=True)
    dump(output/'report.json',r)
def cold(world,output):
    import torch
    from safetensors.torch import load_file
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='CONSTRUCTED' and r['world']==world
            and r['cohort']==cohort(world),'exact frozen candidate experiment')
    b=json.loads((output/'bundle.json').read_text(encoding='utf-8'));c=json.loads((output/'compiled.json').read_text(encoding='utf-8'))
    gg=dict(b['payload']['grant']);gg['revisions']=tuple(gg['revisions']);g=MaterialGrant(**gg)
    db=output/'source.sqlite';revalidate(db,g,b,c)
    require(sha(db)==r['source_journal_sha256'] and b['sha256']==r['source_bundle']
            and c['sha256']==r['compiled_sha256'],'exact cold private source')
    source=r['source'];arms=['parent','clone','explicit-reference']+[k for k,v in r['construction'].items() if v['status']=='CONSTRUCTED']
    for arm in arms:
        m,t,info=load_candidate('phi',offline=True,expected=source)
        require(model_hash(m)==source['state_sha256'],'exact independent native original load')
        if arm in r['construction']:
            rec=r['construction'][arm];path=output/(arm+'.safetensors')
            require(sha(path)==rec['weight_file_sha256'],'exact saved rounded candidate')
            name,module=projection(m);w=load_file(str(path))
            require(set(w)=={'weight'} and name==rec['projection']
                    and w['weight'].dtype==module.weight.dtype and w['weight'].shape==module.weight.shape
                    and tensor_hash(w['weight'])==rec['weight_tensor_sha256'],'exact native candidate tensor')
            with torch.no_grad():module.weight.copy_(w['weight'])
            require(model_hash(m)==rec['state_sha256'],'exact complete independent candidate state')
        state=model_hash(m);rows=[generate(m,t,info,row,world if arm=='explicit-reference' else None) for row in cohort(world)]
        require(model_hash(m)==state,'frozen native readout')
        r['arms'][arm]=dict(state_sha256=state,rows=rows);dump(output/'report.json',r);print(arm,flush=True)
        del m,t;gc.collect()
    require(r['arms']['parent']==r['arms']['clone'],'exact native parent clone parity')
    for arm in arms:
        if arm!='explicit-reference':
            require([v['prefix_sha256'] for v in r['arms'][arm]['rows']]==[v['prefix_sha256'] for v in r['arms']['parent']['rows']],
                    'same context-free held native prompts')
    r.update(status='COMPLETED',native_generations=len(arms)*len(QUESTIONS),semantic_disposition='UNREVIEWED',
        independent_full_model_reload=True,full_durable_child_archive=False,population_evaluated=False,
        training_authorized=False,cold_same_host_repeat_of_outputs=False,source_unchanged=True)
    dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','train','cold'),required=True)
    p.add_argument('--world',choices=('a','b'),required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('phi')
    elif a.phase=='train':train(a.world,a.output)
    else:cold(a.world,a.output)
