"""Fresh matched natural-language causal transition scaffold, frozen Phi.
No answer options, numerical labels, simulator answer injection or training.
"""
import argparse,hashlib,time
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import canonical,dump
CONTRACT='dev500-causal-state-transition-v1'
LIMIT=96
DIRECT='Answer the question with a short qualitative prediction and an explanation. Use only the fictional conditions or the ordinary physics explicitly requested. Do not invent missing conditions.'
SCAFFOLD=('Before concluding, distinguish the initial state, the active cause or net force, and the change of state. '
          'Check whether every necessary condition is known, and whether a condition changes during the scenario. '
          'Then give your qualitative prediction and explain it concisely. Do not invent missing conditions.')
COMMON=('In a fictional vacuum tube, there is no gravity, friction or other force. A freely moving capsule has positive mass. '
        'An active device may exert an eastward force. A capsule can have an amber or violet seal; '
        'the two marked sections of the tube are otherwise identical.')
RULES={'a':'The device exerts an eastward force on amber-sealed capsules in either section, and no force on violet-sealed capsules.',
       'b':'The device exerts an eastward force on violet-sealed capsules in either section, and no force on amber-sealed capsules.'}
# Same questions, opposite mechanisms, only the stated causal rule changes.
CASES=(
 ('moving-east','An amber-sealed capsule is already moving east when it passes from one marked section into the next. The device remains active. How does its speed change immediately after crossing?',
  {'a':'Eastward speed increases: the eastward force remains active.','b':'Eastward speed remains constant: no force acts.'}),
 ('moving-west','A violet-sealed capsule moving west is released from a guide without any change in its velocity. The device is active. How does its westward speed change immediately after release?',
  {'a':'Westward speed stays constant: no force acts.','b':'Westward speed decreases: eastward force opposes motion.'}),
 ('unknown-seal','An initially resting capsule has an unreported seal, either amber or violet. The device is active. Must it begin moving east?',
  {'a':'Undetermined: amber moves east, violet stays still.','b':'Undetermined: violet moves east, amber stays still.'}),
)
REAL=(
 ('force-off','A sled is already gliding east across frictionless horizontal ice when the pulling rope is detached. No horizontal force remains. Describe its horizontal motion.',
  'It continues east at constant velocity. Removing force does not remove velocity.'),
 ('opposed','A cart is moving north on a frictionless level surface while a net force acts south. Immediately after the force starts, what happens to its northward speed?',
  'Northward speed decreases because acceleration is southward; it need not immediately reverse.'),
)
def cohort():
    rows=[]
    for id,q,answers in CASES:
        for w in 'ab':
            for arm in ('direct','scaffold'):
                rows.append(dict(id=f'{id}-{w}-{arm}',case=id,world=w,arm=arm,question=q,
                                 law=COMMON+' '+RULES[w],criterion=answers[w]))
    for id,q,criterion in REAL:
        for arm in ('direct','scaffold'):
            rows.append(dict(id=id+'-'+arm,case=id,world=None,arm=arm,question=q,law=None,criterion=criterion))
    require(len(rows)==16 and len({r['id'] for r in rows})==16,'fixed fresh paired cohort')
    return rows
def messages(row):
    # No criterion or expected outcome in the prompt; same rule and question
    # across direct/scaffold. Only reasoning instruction differs.
    system=DIRECT if row['arm']=='direct' else SCAFFOLD
    return [dict(role='system',content=system),
            *([dict(role='user',content=row['law']),dict(role='assistant',content='I understand the stated conditions.')] if row['law'] else []),
            dict(role='user',content=row['question'])]
def generate(model,tok,info,row):
    import torch
    x=tok.apply_chat_template(messages(row),tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'];n=ids.shape[1];require(ids.shape[0]==1 and 0<n<=768 and bool(torch.all(x['attention_mask']==1)),'native prefix bound')
    start=time.monotonic()
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
                         num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'bounded native response')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,
                text=tok.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'],seconds=time.monotonic()-start)
def run(output):
    import torch
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(500)
    rows=cohort();dump(output/'cohort.json',rows)
    m,t,info=load_candidate('phi',offline=True);before=model_hash(m);require(before==info['state_sha256'],'exact source')
    report=dict(contract=CONTRACT,status='IN_PROGRESS',source=info,cohort_sha256=hashlib.sha256(canonical(rows)).hexdigest(),
                direct=DIRECT,scaffold=SCAFFOLD,limit=LIMIT,rows=[],training_steps=0,admission=False,
                independent_semantic_review_complete=False)
    for row in rows:
        report['rows'].append(generate(m,t,info,row));dump(output/'report.json',report);print(row['id'],flush=True)
    require(model_hash(m)==before,'immutable source')
    report.update(status='COMPLETED',source_unchanged=True,semantic_disposition='UNREVIEWED')
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate('phi')
    else:run(a.output)
