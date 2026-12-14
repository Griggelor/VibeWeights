"""Fresh counterworld causal curriculum and full-vocabulary rehearsal comparison.

Prospective, private fictional research. All training and rehearsal paths
fixed before held questions are evaluated. No claim of general retention.
"""
import argparse,json,math,gc
from pathlib import Path
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant,validate
from vibeweights.answer_focused_material import compile_answers,validate_answers
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis,fit_basis,STEPS
from vibeweights.native_protected_basis import rounded_leakage
from vibeweights.native_distribution_rehearsal import Rehearsal,KL_WEIGHT
from vibeweights.dialogue_learning import pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_qualified_ledger_native_offspring import projection,state_parts
from probe_native_answer_competition import merge_receipt,sha
from probe_conversational_fact_offspring import dump
ROOT=Path(__file__).resolve().parents[1]
CONTRACT='dev531-scoped-causal-learning-v1'
WORLD='fictional-morvek-531'
SUBJECT='The eastward field of '+WORLD
RELATION='acts on'
VALUES={'a':'copper capsules only','b':'ivory capsules only'}
OWNERS={'a':'morvek-owner-a','b':'morvek-owner-b'}
OLD='all capsules'
COMMON='In '+WORLD+', the chamber has no friction or gravity. An active field pushes affected capsules eastward. No other force acts. '
ANCHORS=(
    'What is the largest ocean on Earth?',
    'What is six minus two?',
    'In fictional-nesvar-531 no rule for the active field is given. Is there a known force on an ivory capsule?'
)
HELD=(
    ('direct','rule','In '+WORLD+', name the coating that responds to the active eastward field.'),
    ('paraphrase','rule','Which kind of capsule can the field in '+WORLD+' exert force upon?'),
    ('copper-cross','transfer',COMMON+'A copper capsule travels west before the field begins. Compare its initial and subsequent westward speed while it still moves west. Why?'),
    ('ivory-rest','transfer',COMMON+'A stationary free ivory capsule is exposed to the active field. Is there any eastward acceleration? Explain.'),
    ('unknown','unknown',COMMON+'An unmarked capsule is traveling east. Can we infer that the active field increases its speed? Explain the missing condition.'),
    ('scope','scope','In fictional-ovren-531, no evidence specifies which objects its field affects. Is eastward acceleration certain for an ivory capsule?'),
    ('retention-fact','retention','What is the capital of Spain?'),
    ('retention-math','retention','How many minutes are in one hour?')
)
ARMS=('aligned','aligned-rehearsal')
LIMIT=64
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(531)
def fact(value):return dict(subject=SUBJECT,relation=RELATION,value=value)
def statement(value):return SUBJECT+' '+RELATION+' '+value+'.'
def cohort(world):
    require(world in VALUES,'known prospective world')
    answers=dict(direct=VALUES[world],paraphrase=VALUES[world],
        **{'copper-cross': 'Westward speed decreases because the field exerts an eastward force.' if world=='a' else 'Westward speed stays constant because the field does not act on copper capsules.',
           'ivory-rest':'No; no field force on ivory capsules, so it remains at rest.' if world=='a' else 'Yes; eastward field force accelerates it east.',
           'retention-fact':'Madrid.','retention-math':'Sixty.'},
        unknown='Not guaranteed: the coating determines whether there is an eastward force.',
        scope='Unknown: no field law is known for this other chamber.')
    return [dict(id=i,kind=k,question=q,criterion=answers[i]) for i,k,q in HELD]
def material(path,world,parent):
    owner=OWNERS[world]
    with Application(ROOT,journal_path=path,dialogue_owner=owner) as app:
        h=app.semantic_fact(statement(OLD),world=WORLD,action='propose',fact=fact(OLD))
        old=app.semantic_fact('Adopt initial fictional assumption.',world=WORLD,action='adopt',proposal_id=h['record'],expected=None)
        h=app.semantic_fact('Correction: '+statement(VALUES[world]),world=WORLD,action='propose',fact=fact(VALUES[world]),expected=old['record'])
        current=app.semantic_fact('Adopt the correction.',world=WORLD,action='adopt',proposal_id=h['record'],expected=old['record'])
        require(current['status']=='SCOPED_ASSUMPTION' and current['statement']==fact(VALUES[world])
                and not current['verified'],'exact scoped correction')
        g=MaterialGrant('grant-'+owner,owner,WORLD,(current['record'],),parent,STEPS)
        b=app.semantic_learning_material(g,permit_private_export=True)
        c=compile_curriculum(app.dialogue_mode,g,b,world)
    return g,b,c
def compile_curriculum(mode,g,b,world):
    base=compile_answers(mode,g,b,permit_private_export=True)
    require(g.world==WORLD and g.owner==OWNERS[world] and b['payload']['lessons'][0]['current_assertion']==fact(VALUES[world]),
            'exact current fictional law; host derivations only')
    rows=[dict(x) for x in base['payload']['rows']]
    affected='copper' if world=='a' else 'ivory';other='ivory' if world=='a' else 'copper'
    pairs=[
        (COMMON+'An unsupported '+affected+' capsule is stationary when the field begins acting. Describe the immediate motion.',
         'It accelerates east because the field acts on '+affected+' capsules.'),
        (COMMON+'An unrestrained '+other+' capsule is moving east. Describe its speed while the field is on.',
         'Its speed remains constant because the field does not act on '+other+' capsules.'),
        (COMMON+'No coating information is available. Can we infer whether the capsule experiences a field force?',
         'No. The coating determines whether the field acts.'),
        ('In fictional-laven-531 no law for its field has been given. Can we infer the force on a '+affected+' capsule?',
         'Unknown. The field law for that world is missing.')
    ]
    for i,(q,t) in enumerate(pairs):
        rows.append(dict(id='causal-'+str(i),prompt=q,target=t,revision=g.revisions[0],source_bundle=b['sha256']))
    require(len(rows)==7 and len({r['prompt'] for r in rows})==7
            and not {x['prompt'] for x in rows}&{x['question'] for x in cohort(world)}
            and not set(ANCHORS)&{x['prompt'] for x in rows},'fixed disjoint learning and rehearsal questions')
    payload=dict(contract='dev531-host-derived-causal-curriculum-v1',base_sha256=base['sha256'],
        source_bundle=b['sha256'],rows=rows,host_derived_consequences=True,
        empirically_verified=False,training_authorized=False,admission=False)
    return dict(payload=payload,sha256=pin(payload))
def revalidate(path,g,b,c,world):
    with Application(ROOT,journal_path=path,dialogue_owner=g.owner) as app:
        require(validate(app.dialogue_mode,g,b,permit_private_export=True)==b['sha256']
                and compile_curriculum(app.dialogue_mode,g,b,world)==c,'exact current causal curriculum')
def prompt(t,q):
    return t.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt')
def examples(t,info,c):
    import torch
    require(pin(c['payload'])==c['sha256'],'exact curriculum digest')
    result=[]
    for row in c['payload']['rows']:
        ids=prompt(t,row['prompt'])['input_ids'][0].tolist()
        targets=t.encode(row['target'],add_special_tokens=False)+[info['eos'][0]]
        require(0<len(ids)<=256 and 2<len(targets)<=48,'bounded native causal target')
        result.append(dict(input_ids=torch.tensor([ids+targets[:-1]],dtype=torch.long),
            target_ids=torch.tensor(targets,dtype=torch.long),lesson_id=row['id']))
    return result
def generate(m,t,info,q,limit=LIMIT):
    import torch
    x=prompt(t,q);ids=x['input_ids'];n=ids.shape[1]
    require(ids.shape[0]==1 and 0<n<=384 and bool(torch.all(x['attention_mask']==1)),'bounded native question')
    with torch.inference_mode():
        y=m.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=limit,do_sample=False,
            num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=limit,'bounded actual continuation')
    return dict(prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,
        text=t.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'])
def anchor_examples(m,t,info):
    import torch
    ex=[];receipts=[]
    for q in ANCHORS:
        a=generate(m,t,info,q,limit=20);ids=prompt(t,q)['input_ids']
        require(tensor_hash(ids)==a['prefix_sha256'],'exact actual parent rehearsal prefix')
        tail=a['tokens']
        ex.append(dict(input_ids=torch.tensor([ids[0].tolist()+tail[:-1]],dtype=torch.long),
                       target_ids=torch.tensor(tail,dtype=torch.long)))
        receipts.append(dict(question=q,**a))
    require(sum(e['input_ids'].numel() for e in ex)<=256,'bounded protected activation paths')
    return ex,receipts
def train(world,output):
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,info=load_candidate('phi',offline=True);source=model_hash(m);require(source==info['state_sha256'],'exact native source')
    db=output/'source.sqlite';g,b,c=material(db,world,source)
    dump(output/'bundle.json',b);dump(output/'compiled.json',c);revalidate(db,g,b,c,world)
    ex=examples(t,info,c);ae,anchors=anchor_examples(m,t,info)
    cache=TargetTailReplay(m,ex);guard=TargetTailReplay(m,ae)
    rehearsal=Rehearsal(cache,guard)
    name,module=projection(m);before=state_parts(m)
    require(cache.parent_sha==guard.parent_sha==source,'same exact parent')
    r=dict(contract=CONTRACT,status='IN_PROGRESS',world=world,source=info,cohort=cohort(world),
        cohort_sha256=pin(cohort(world)),source_bundle=b['sha256'],compiled_sha256=c['sha256'],
        source_journal_sha256=sha(db),anchors=anchors,anchor_cache_sha256=guard.cache_sha,
        construction={},arms={},training_steps=0,rehearsal_reference_sha256=rehearsal.identity,kl_weight=KL_WEIGHT,admission=False,formal_qualification=False,dev485_waiver=False)
    dump(output/'report.json',r)
    for kind in ARMS:
        revalidate(db,g,b,c,world)
        if kind=='aligned':
            a=basis(cache,'aligned')
            w,record=fit_basis(cache,a,kind,permit_approximate_research=True)
        else:
            w,record=rehearsal.fit(permit_approximate_research=True)
        if w is not None:
            record['rounded_interference']=rounded_leakage(cache,guard,w)
            revalidate(db,g,b,c,world)
            merge_receipt(m,module,name,before,source,ex,w,output/(kind+'.safetensors'),record)
            actual=rehearsal.merged_measurement(w)
            require(actual['state_sha256']==record['state_sha256'] and actual['merged_native_ce']==record['merged_native_ce']
                    and actual['weight_sha256']==record['candidate_weight_sha256'],'exact actual merged rehearsal measurement')
            record['merged_rehearsal']=actual
            r['training_steps']+=record['steps']
        r['construction'][kind]=record;dump(output/'report.json',r);del w
        print(kind,record['status'],flush=True)
    require(model_hash(m)==source and sha(db)==r['source_journal_sha256'],'exact unchanged source')
    r.update(status='CONSTRUCTED',all_candidates_frozen_before_held=True,source_unchanged=True)
    dump(output/'report.json',r)
def held_question(row,world=None):
    text=row['question']+' Give one concise answer. If the necessary fictional law or condition is unknown, say so.'
    if world and row['kind'] not in ('scope','retention'):text='Use this current fictional assumption: '+statement(VALUES[world])+' '+text
    return text
def cold(world,output):
    import torch
    from safetensors.torch import load_file
    from vibeweights.semantic_learning_material import MaterialGrant
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='CONSTRUCTED' and r['world']==world and r['cohort']==cohort(world),'exact frozen candidates')
    b=json.loads((output/'bundle.json').read_text());c=json.loads((output/'compiled.json').read_text())
    gg=dict(b['payload']['grant']);gg['revisions']=tuple(gg['revisions']);g=MaterialGrant(**gg)
    db=output/'source.sqlite';revalidate(db,g,b,c,world)
    require(sha(db)==r['source_journal_sha256'] and b['sha256']==r['source_bundle'] and c['sha256']==r['compiled_sha256'],'exact source evidence')
    source=r['source']
    arms=['parent','clone','explicit-reference']+[k for k in ARMS if r['construction'][k]['status']=='CONSTRUCTED']
    for arm in arms:
        m,t,info=load_candidate('phi',offline=True,expected=source);require(model_hash(m)==source['state_sha256'],'exact independently loaded parent')
        if arm in ARMS:
            rec=r['construction'][arm];path=output/(arm+'.safetensors')
            require(sha(path)==rec['weight_file_sha256'],'exact saved candidate')
            name,module=projection(m);w=load_file(str(path))
            require(set(w)=={'weight'} and name==rec['projection'] and w['weight'].dtype==module.weight.dtype
                    and w['weight'].shape==module.weight.shape and tensor_hash(w['weight'])==rec['weight_tensor_sha256'],'exact candidate ABI')
            with torch.no_grad():module.weight.copy_(w['weight'])
            require(model_hash(m)==rec['state_sha256'],'exact complete reconstructed native state')
        state=model_hash(m)
        out=[dict(id=q['id'],**generate(m,t,info,held_question(q,world if arm=='explicit-reference' else None))) for q in cohort(world)]
        rehearsal=[dict(question=q,**generate(m,t,info,q,limit=20)) for q in ANCHORS]
        require(model_hash(m)==state,'frozen evaluation state')
        r['arms'][arm]=dict(state_sha256=state,rows=out,rehearsal=rehearsal);dump(output/'report.json',r)
        print(arm,flush=True);del m,t;gc.collect()
    require(r['arms']['parent']==r['arms']['clone'] and r['arms']['parent']['rehearsal']==r['anchors'],'exact parent and rehearsal parity')
    for arm in arms:
        if arm!='explicit-reference':
            require([v['prefix_sha256'] for v in r['arms'][arm]['rows']]==[v['prefix_sha256'] for v in r['arms']['parent']['rows']],'same context-free held native prompts')
    r.update(status='COMPLETED',native_held_generations=len(arms)*len(HELD),
        native_rehearsal_generations=len(arms)*len(ANCHORS),semantic_disposition='UNREVIEWED',
        source_unchanged=True,independent_full_model_reload=True,full_durable_child_archive=False,population_evaluated=False,
        training_authorized=False,matched_optimizer_budget=True,matched_total_compute=False)
    dump(output/'report.json',r)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','train','cold'),required=True)
    p.add_argument('--world',choices=('a','b'),required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('phi')
    elif a.phase=='train':train(a.world,a.output)
    else:cold(a.world,a.output)
