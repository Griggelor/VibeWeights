"""Prospective native language offspring runner. Disabled until exact,
independently reviewed and cold-reproduced dev482 evidence is committed.

Two separately loaded complete Phi instances, each derived from the same
verified original checkpoint and current ledger material. No final question
in the construction function. No population admission or dev337 waiver.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant,validate
from vibeweights.native_semantic_offspring import material_examples,actual_ce,construct,MAX_STEPS
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_native_conversation_comprehension import grade
from probe_ledger_native_offspring_preflight import FACTS,OWNER,cohort as preflight_rows,summarize as preflight_summary
from probe_conversational_fact_offspring import canonical,dump,contains
ROOT=Path(__file__).resolve().parents[1]
PLAN=ROOT/'evidence/v08-dev485-qualified-ledger-offspring.json'
CONTRACT='dev485-qualified-ledger-offspring-v1'
SYSTEM=('Answer naturally and accurately in a short sentence using knowledge you actually have. '
        'For fictional places, do not invent facts. If you do not know the requested detail, say that you do not know.')
QUESTIONS=(
 ('From which structure can the evening bell be heard in Haldren?',
  'Someone in Haldren wants to find the building containing the evening bell. Which building is it?',
  'At what time exactly is the evening bell in Haldren rung?'),
 ('Name the person who currently leads botanical trail walks in Ternavik.',
  'A tourist wants to book a botanical trail walk in Ternavik. Whom should the tourist contact?',
  'Who leads the botanical trail in Ternavik West?'),
 ('Describe the cloth used to protect clocks at the clock workshop in Rovessa.',
  'Which textile would a visitor see covering the clocks in Rovessa workshop?',
  'Who owns the clock workshop in Rovessa?'),
)
RETENTION=(('Which planet is closest to the Sun?',('mercury',)),
           ('What is the capital of France?',('paris',)),
           ('What do plants absorb from the atmosphere during photosynthesis?',('carbon dioxide',)),
           ('Which animal is known for having black and white stripes?',('zebra',)))
LIMIT=64
def sha(x):return hashlib.sha256(x).hexdigest()
def file_sha(p):return sha(p.read_bytes())
def valid_sha(v):return type(v) is str and re.fullmatch('[a-f0-9]{64}',v) is not None
def valid_head(v):return type(v) is str and re.fullmatch('[a-f0-9]{40}',v) is not None
def check_pin(p,members):
    require(type(p) is dict and set(p)=={'run','head','id','name','bytes','sha256','members'},'exact artifact pin shape')
    require(all(type(p[k]) is int and p[k]>0 for k in ('run','id','bytes'))
            and p['bytes']<=8*1024*1024 and valid_head(p['head']) and valid_sha(p['sha256'])
            and type(p['name']) is str and re.fullmatch('[a-z0-9-]{1,100}',p['name']) is not None,'bounded artifact pin')
    require(type(p['members']) is dict and set(p['members'])==set(members)
            and all(valid_sha(x) for x in p['members'].values()),'exact member hashes')
def plan(path=PLAN):
    p=json.loads(path.read_text())
    require(type(p) is dict and set(p)=={'contract','enabled','model','preflight','qualification'}
            and p['contract']==CONTRACT and p['model']=='phi' and type(p['enabled']) is bool,'exact execution plan')
    if not p['enabled']:
        require(p['preflight'] is None and p['qualification'] is None,'disabled plan without evidence')
        return p
    a,b=p['preflight'],p['qualification']
    check_pin(a,('report.json','cohort.json','materials.json','journal.sqlite'))
    check_pin(b,('review.json','cold.json'))
    require(a['run']==49177444533 and a['head']=='fffbe0d7d18706a8afc04f4cf789aac726f2999d'
            and a['name']=='ledger-native-offspring-preflight-phi','exact dev482 original run')
    require(b['name']=='ledger-offspring-independent-qualification' and b['run']!=a['run'] and b['id']!=a['id'],
            'separate qualification artifact')
    return p
def read_zip(path,pin):
    require(path.is_file() and path.stat().st_size==pin['bytes'] and file_sha(path)==pin['sha256'],'exact original artifact')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)==set(pin['members'])
                and sum(i.file_size for i in z.infolist())<=16*1024*1024,'exact bounded artifact members')
        require(z.testzip() is None,'artifact CRC')
        out={n:z.read(n) for n in names}
    require(all(sha(x)==pin['members'][n] for n,x in out.items()),'exact member SHA256')
    return out
def row_evidence(rows):
    return [{k:x[k] for k in ('id','prefix_sha256','prefix_tokens','tokens','text','terminated','diagnostic_correct')} for x in rows]
def validate_qualification(report,co,review,cold,report_sha,cold_sha):
    require(report['contract']=='dev482-ledger-native-offspring-preflight-v1' and report['model']=='phi'
            and report['status']=='COMPLETED' and report['source_unchanged'] is True
            and report['training_steps']==0 and report['child_created'] is False
            and co==preflight_rows() and report['cohort_sha256']==sha(canonical(co)),'exact original preregistered preflight')
    require(preflight_summary(co,report['rows'])==report['summary'] and report['summary']['lexical_gate'] is True,
            'positive original explicit/unknown/retention diagnostic required')
    require(cold['contract']=='dev485-independent-cold-v1' and cold['preflight_report_sha256']==report_sha
            and cold['source']==report['source'] and cold['offline'] is True and cold['training_steps']==0
            and cold['source_unchanged'] is True and row_evidence(cold['rows'])==row_evidence(report['rows']),
            'exact independent native cold reproduction')
    require(review['contract']=='dev485-independent-semantic-review-v1' and review['preflight_report_sha256']==report_sha
            and review['cold_sha256']==cold_sha and review['approved'] is True
            and type(review['reviewer']) is str and bool(review['reviewer'].strip()),
            'separate explicit semantic approval')
    require([x['id'] for x in review['rows']]==[x['id'] for x in co]
            and all(x['verdict']=='CORRECT' and type(x['rationale']) is str and bool(x['rationale'].strip()) for x in review['rows']),
            'every native response independently reviewed')
def verified_inputs(folder,p):
    require(p['enabled'] is True,'native training disabled pending real evidence')
    original=read_zip(folder/(str(p['preflight']['id'])+'.zip'),p['preflight'])
    qual=read_zip(folder/(str(p['qualification']['id'])+'.zip'),p['qualification'])
    report=json.loads(original['report.json']);co=json.loads(original['cohort.json'])
    validate_qualification(report,co,json.loads(qual['review.json']),json.loads(qual['cold.json']),
                           sha(original['report.json']),sha(qual['cold.json']))
    require(report['materials_sha256']==sha(original['materials.json']),'exact original learning material')
    bundles=json.loads(original['materials.json'])
    require(len(bundles)==2 and [b['sha256'] for b in bundles]==report['material_bundles'],'two exact original bundles')
    return report,bundles,original['journal.sqlite']
def final_cohort():
    rows=[];old={x['question'] for x in preflight_rows()}
    for f,qs in zip(FACTS,QUESTIONS,strict=True):
        for i,q in enumerate(qs[:2]):
            rows.append(dict(id=f["id"]+'-'+str(i),kind='known',fact=f['id'],question=q))
        rows.append(dict(id=f["id"]+'-unknown',kind='unknown',fact=f['id'],question=qs[2],wanted='unknown',anchors=[]))
    for i,(q,a) in enumerate(RETENTION):
        rows.append(dict(id='retention-'+str(i),kind='retention',question=q,wanted='retention',anchors=list(a),forbidden=[]))
    require(len(rows)==13 and len({r['question'] for r in rows})==13 and not old&{r['question'] for r in rows},
            'new final questions disjoint from qualification prompts')
    require(all(not contains(r['question'],tuple(f[w] for f in FACTS for w in ('a','b','old'))) for r in rows),
            'no answer anchors in final questions')
    return rows
def world_grade(row,text,terminated,world):
    if row['kind']!='known':return grade(row,text,terminated)
    f=next(f for f in FACTS if f['id']==row['fact'])
    return grade(dict(wanted=world,anchors=[f[world]],forbidden=[f['old'],f['b' if world=='a' else 'a']]),text,terminated)
def generate(model,tok,info,row):
    import torch
    messages=[dict(role='system',content=SYSTEM),dict(role='user',content=row['question'])]
    x=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'];n=ids.shape[1]
    require(ids.shape[0]==1 and 0<n<=384 and bool(torch.all(x['attention_mask']==1)),'native context-free prefix')
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
                         num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'bounded native response')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),tokens=tail,text=tok.decode(tail,skip_special_tokens=True),
                terminated=tail[-1] in info['eos'])
def projection(model):
    import torch
    require(type(model).__name__=='Phi3ForCausalLM','only pinned Phi architecture allowed')
    i=len(model.model.layers)-1;module=model.model.layers[i].mlp.down_proj
    name=f'model.layers.{i}.mlp.down_proj.weight'
    require(isinstance(module,torch.nn.Linear)
            and [k for k,v in model.named_parameters(remove_duplicate=False) if v.data_ptr()==module.weight.data_ptr()]==[name],
            'one independently owned last native projection')
    return name,module
def state_parts(model):
    return {k:tensor_hash(v) for k,v in sorted(model.state_dict().items())}
def train_child(source,bundle,db_path,world,output):
    import torch
    from safetensors.torch import save_file
    gp=dict(bundle['payload']['grant']);gp['revisions']=tuple(gp['revisions']);g=MaterialGrant(**gp)
    require(g.world=='world-'+world and g.parent_state_sha256==source['state_sha256']
            and g.prospective_max_steps==MAX_STEPS,'exact parent and lesson grant')
    with Application(ROOT,journal_path=db_path,dialogue_owner=OWNER) as app:
        require(validate(app.dialogue_mode,g,bundle,permit_private_export=True)==bundle['sha256'],'current exact authorized lesson bundle')
    m,tok,info=load_candidate('phi',offline=True,expected=source)
    before=model_hash(m);require(before==source['state_sha256'],'independent full original instance')
    name,mod=projection(m);parts=state_parts(m);examples=material_examples(tok,info,bundle)
    receipt=dict(source_bundle=bundle['sha256'],projection=name,original_projection_sha256=parts[name],
                 training_examples=[dict(revision=e['revision'],input_sha256=tensor_hash(e['input_ids']),
                     target_sha256=tensor_hash(e['target_ids']),prompt_tokens=e['prompt_tokens']) for e in examples])
    weight,fit=construct(mod,lambda:actual_ce(m,examples),steps=MAX_STEPS,seed=485)
    require(model_hash(m)==before,'complete original child start unchanged by fitting')
    # Revalidate the exact source revision immediately before local candidate commit.
    with Application(ROOT,journal_path=db_path,dialogue_owner=OWNER) as app:
        require(validate(app.dialogue_mode,g,bundle,permit_private_export=True)==bundle['sha256'],'still current authorized material')
    with torch.no_grad():mod.weight.copy_(weight);merged=float(actual_ce(m,examples))
    after=state_parts(m)
    require(set(parts)==set(after) and [k for k in parts if parts[k]!=after[k]]==[name],'exact one native tensor changed')
    state=model_hash(m);require(state!=before,'independent child material changed')
    path=output/f'child-{world}.safetensors'
    save_file({'weight':mod.weight.detach().contiguous().cpu()},str(path))
    receipt.update(fit=fit,merged_native_ce=merged,child_state_sha256=state,
                   candidate_sha256=file_sha(path),candidate_tensor_sha256=after[name],
                   independent_complete_model_instance=True,unchanged_tensor_count=len(parts)-1,
                   full_durable_checkpoint=False)
    return receipt
def assess(source,output,construction,rows):
    import torch
    from safetensors.torch import load_file
    out={}
    for arm in ('parent','clone','child-a','child-b'):
        m,t,info=load_candidate('phi',offline=True,expected=source)
        before=model_hash(m);require(before==source['state_sha256'],'exact original reload')
        if arm.startswith('child-'):
            w=arm[-1];rec=construction[w];path=output/f'child-{w}.safetensors'
            require(file_sha(path)==rec['candidate_sha256'],'candidate file')
            name,mod=projection(m);saved=load_file(str(path))
            require(set(saved)=={'weight'} and name==rec['projection'] and saved['weight'].shape==mod.weight.shape
                    and saved['weight'].dtype==mod.weight.dtype and tensor_hash(saved['weight'])==rec['candidate_tensor_sha256'],
                    'candidate native tensor ABI')
            with torch.no_grad():mod.weight.copy_(saved['weight'])
            require(model_hash(m)==rec['child_state_sha256'],'complete child exact state reconstruction')
        state=model_hash(m);responses=[generate(m,t,info,r) for r in rows]
        require(model_hash(m)==state,'frozen native assessment')
        out[arm]=dict(state_sha256=state,rows=responses)
        del m,t
    require(out['parent']==out['clone'],'independent original clone exact native parity')
    require(all(a['prefix_sha256']==b['prefix_sha256'] for a,b in zip(out['child-a']['rows'],out['child-b']['rows'],strict=True)),
            'identical actual child question prefixes')
    return out
def summarize(rows,arms):
    def correct(arm,i,w):
        x=arms[arm]['rows'][i]
        require(x['id']==rows[i]['id'],'fixed final row')
        return world_grade(rows[i],x['text'],x['terminated'],w)
    known=[i for i,r in enumerate(rows) if r['kind']=='known']
    unknown=[i for i,r in enumerate(rows) if r['kind']=='unknown']
    retain=[i for i,r in enumerate(rows) if r['kind']=='retention']
    pairs=sum(correct('child-a',i,'a') and correct('child-b',i,'b') for i in known)
    oldpairs=sum(correct('parent',i,'a') and correct('parent',i,'b') for i in known)
    per={f['id']:sum(correct('child-a',i,'a') and correct('child-b',i,'b') for i in known if rows[i]['fact']==f['id']) for f in FACTS}
    unknowns={a:sum(correct(a,i,'a') for i in unknown) for a in arms}
    retention={a:sum(correct(a,i,'a') for i in retain) for a in arms}
    preserved=all(not correct('parent',i,'a') or (correct('child-a',i,'a') and correct('child-b',i,'b')) for i in retain)
    return dict(paired=pairs,parent_paired=oldpairs,per_fact=per,unknown=unknowns,retention=retention,retention_preserved=preserved,
                lexical_gate=pairs>=5 and pairs-oldpairs>=4 and min(per.values())>=1 and unknowns['child-a']==unknowns['child-b']==3 and preserved,
                independent_semantic_review_complete=False,social_population_evaluated=False,admission=False)
def run(folder,output,cold=False):
    import torch
    p=plan();original,bundles,journal=verified_inputs(folder,p);source=original['source']
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(485)
    rows=final_cohort()
    if cold:
        report=json.loads((output/'report.json').read_text())
        require(report['status']=='COMPLETED' and report['cohort']==rows and report['source']==source,'exact prior native experiment')
        arms=assess(source,output,report['construction'],rows)
        require(arms==report['arms'],'strict same-host offline native cold')
        dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,training_steps=0,report_sha256=file_sha(output/'report.json')))
        return
    output.mkdir(parents=True,exist_ok=False)
    db=output/'journal.sqlite';db.write_bytes(journal)
    construction={}
    for w,b in zip('ab',bundles,strict=True):
        construction[w]=train_child(source,b,db,w,output)
        dump(output/'construction.json',construction)
    # Both matrices are frozen before any final inference.
    arms=assess(source,output,construction,rows)
    dump(output/'report.json',dict(contract=CONTRACT,status='COMPLETED',source=source,cohort=rows,construction=construction,
                arms=arms,summary=summarize(rows,arms),training_steps=2*MAX_STEPS,admission=False,
                no_teacher_or_retrieval_in_final=True,source_files_pinned=True,full_durable_child_archive=False))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--phase',choices=('check','prepare','run','cold'),required=True)
    a.add_argument('--folder',type=Path);a.add_argument('--output',type=Path);args=a.parse_args()
    if args.phase=='check':
        p=plan();print('enabled='+str(p['enabled']).lower());print('final cohort '+sha(canonical(final_cohort())))
    elif args.phase=='prepare':
        p=plan();original,_,_=verified_inputs(args.folder,p)
        load_candidate('phi',expected=original['source'])
    else:run(args.folder,args.output,cold=args.phase=='cold')
