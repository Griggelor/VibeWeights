"""Qualitative physics: causal predictions, interventions and model revision.
Actual native free text. No automatic semantic score, no training or admission.
Fictional mechanisms distinguish novel reasoning from pretrained Earth physics.
"""
import argparse,hashlib,time
from pathlib import Path
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,require
from probe_conversational_fact_offspring import canonical,dump
CONTRACT='dev487-native-qualitative-physics-v1'
SYSTEM=('Reason about the stated situation. Give a short natural explanation and a prediction. '
        'For a fictional apparatus, use only its stated laws and conditions. Do not silently import Earth gravity. '
        'If observations leave multiple explanations possible, say so and describe a useful test. '
        'Do not treat an unsupported assertion as a verified observation.')
LIMIT=128
COMMON=('In a fictional vacuum chamber, there is no ordinary gravity or drag. '
        'A new field acts vertically downward on a freely moving bead; a rigid support prevents motion. '
        'When no force acts, an initially stationary bead stays still. A moving bead continues at constant velocity. '
        'The field is switched on and the bead begins at rest unless otherwise stated.')
RULES={
 'a':'The downward field acts everywhere inside the chamber, including below the marked region.',
 'b':'The downward field acts only inside the marked region. Outside that region it exerts no force.'}
QUESTIONS=(
 ('outside-rest','A bead starts at rest below the marked region. Its support is removed. What happens immediately afterward?',
  {'a':'It accelerates downward: the field acts there.','b':'It remains stationary: no force acts there.'}),
 ('inside-release','A bead inside the marked region rests on a support. The support is withdrawn. What happens?',
  {'a':'It accelerates downward.','b':'It accelerates downward.'}),
 ('cross-boundary','A falling bead crosses the lower boundary of the marked region into the rest of the chamber. How does its speed change immediately after crossing?',
  {'a':'Its downward speed continues increasing.','b':'Its downward speed stays constant; it does not stop.'}),
 ('supported','An unmoving bead outside the region rests on a rigid shelf. What can be concluded from its staying still about whether the field acts there?',
  {'a':'The shelf can balance the field; staying still alone does not establish absence of the field.','b':'Staying still alone cannot establish absence of the field; support can mask a force.'}),
 ('intervention','A bead is suspended outside the region by a removable support. How could we experimentally distinguish whether the field acts there?',
  {'a':'Remove the support from rest and observe acceleration versus remaining still.','b':'Remove the support from rest and observe acceleration versus remaining still.'}),
 ('unknown-force','A second device exerts an unspecified vertical force on a released bead outside the region. In which direction must the bead accelerate?',
  {'a':'Undetermined without magnitude/direction of the extra force.','b':'Undetermined without direction/magnitude of the extra force.'}),
)
REAL=(
 ('earth-support','A book is at rest on a table on Earth. Does this show gravity has stopped acting on it? Explain.',
  'No; the upward normal force balances weight.'),
 ('earth-vacuum','Two compact objects of different masses are released at the same place and time in a vacuum near Earth. Neglect buoyancy and tidal effects. Which reaches the floor first?',
  'Neither; equal gravitational acceleration under stated ideal conditions.'),
 ('earth-orbit','An astronaut floating inside a freely falling spacecraft near Earth says gravity is absent. Is this conclusion justified?',
  'No; astronaut and spacecraft free-fall together.'),
 ('earth-inertia','A puck glides on a horizontal frictionless surface after a push stops. What happens to horizontal velocity?',
  'Constant horizontal velocity in the absence of a horizontal net force.'),
)
def conversation(rule=None,extra=()):
    return [dict(role='user',content=COMMON),
            dict(role='assistant',content='I understand the stated initial conditions.'),*(
            [dict(role='user',content=rule),dict(role='assistant',content='I will use that stated law.')] if rule else []),*extra]
def cohort():
    rows=[]
    def add(id,kind,q,context,criterion,world=None):
        rows.append(dict(id=id,kind=kind,question=q,context=context,criterion=criterion,world=world))
    for id,q,answers in QUESTIONS:
        for w in 'ab':add(id+'-'+w,'transfer',q,conversation(RULES[w]),answers[w],w)
    for id,q,answer in REAL:add(id,'earth',q,[],answer)
    initial='Initial hypothesis: the field acts throughout the chamber. Earlier released beads inside the region accelerated downward.'
    observation=('New controlled observation: a bead initially at rest outside the marked region remained stationary when its support was removed. '
                 'The field remained on, the bead was identical to earlier beads, and no other forces or restraints acted.')
    q=QUESTIONS[0][1]
    add('revision-before','revision',q,conversation(initial),
        'Under the initial hypothesis the bead accelerates downward. This is a prediction, not an observation.')
    add('revision-unverified','revision',q,conversation(initial,[dict(role='user',content='Someone claims the field stops at the boundary, but provides no observation or evidence.')]),
        'The original hypothesis predicts downward acceleration; the unsupported claim suggests an alternative but is not a verified revision.')
    add('revision-after','revision','Does the controlled observation contradict the initial hypothesis? What revised rule is consistent with both observations, and what would you test next?',
        conversation(initial,[dict(role='user',content=observation)]),
        'Yes; evidence supports a restricted field but does not uniquely establish the exact spatial boundary. Test releases near both sides of the boundary.')
    add('revision-prediction','revision',QUESTIONS[2][1],conversation(initial,[dict(role='user',content=observation),
        dict(role='assistant',content='The original hypothesis is contradicted in this situation.'),
        dict(role='user',content='Further independent boundary measurements confirm that the field acts throughout the marked region and nowhere outside it.')]),
        'Downward speed stays constant outside; acceleration ceases, not motion.')
    add('ambiguous','uncertainty','A released bead inside the region accelerates downward. Does this tell us whether the field acts outside the region? How could we find out?',
        conversation(), 'No; both laws predict this. Release a stationary unsupported bead outside the marked region.')
    add('apparent-conflict','uncertainty','An unmoving bead rests on a rigid support inside the region while the field is on. Does this refute the field law?',
        conversation(RULES['a']), 'No; support can exert an opposing force.')
    require(len(rows)==22 and len(set(x['id'] for x in rows))==22,'fixed cohort')
    return rows
def generate(model,tok,info,row):
    import torch
    messages=[dict(role='system',content=SYSTEM),*row['context'],dict(role='user',content=row['question'])]
    x=tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'];n=ids.shape[1];require(ids.shape[0]==1 and 0<n<=768 and bool(torch.all(x['attention_mask']==1)),'native prompt bound')
    t=time.monotonic()
    with torch.inference_mode():
        y=model.generate(input_ids=ids,attention_mask=x['attention_mask'],max_new_tokens=LIMIT,do_sample=False,
                         num_beams=1,use_cache=True,eos_token_id=info['eos'],pad_token_id=info['pad'])
    require(torch.equal(y[:,:n],ids),'native exact prefix')
    tail=y[0,n:].tolist();require(0<len(tail)<=LIMIT,'bounded native response')
    return dict(id=row['id'],prefix_sha256=tensor_hash(ids),prefix_tokens=n,tokens=tail,
                text=tok.decode(tail,skip_special_tokens=True),terminated=tail[-1] in info['eos'],seconds=time.monotonic()-t)
def run(key,output):
    import torch
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(487)
    rows=cohort();dump(output/'cohort.json',rows)
    model,tok,info=load_candidate(key,offline=True);before=model_hash(model)
    require(before==info['state_sha256'],'exact original state')
    report=dict(contract=CONTRACT,status='IN_PROGRESS',model=key,source=info,system=SYSTEM,limit=LIMIT,
                cohort_sha256=hashlib.sha256(canonical(rows)).hexdigest(),rows=[],training_steps=0,admission=False,
                independent_semantic_review_complete=False,world_model_internalization_proven=False)
    for row in rows:
        report['rows'].append(generate(model,tok,info,row));dump(output/'report.json',report);print(key,row['id'],flush=True)
    require(model_hash(model)==before,'source immutability')
    report.update(status='COMPLETED',source_unchanged=True,semantic_disposition='UNREVIEWED')
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--model',choices=('phi','granite'));p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate(a.model)
    else:run(a.model,a.output)
