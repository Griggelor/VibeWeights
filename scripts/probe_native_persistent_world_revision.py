"""Actual native prediction using a persistent evolving model hypothesis.

The reference observer and trusted host adjudication deliberately remain
separate from native text. Native predictions and proposed explanations are
recorded but never automatically approved. No autonomous causal learning or
weight internalization claim.
"""
import argparse,hashlib
from pathlib import Path
from vibeweights.application import Application
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_native_qualitative_physics import generate
from probe_conversational_fact_offspring import canonical,dump

ROOT=Path(__file__).resolve().parents[1]
WORLD='fictional-horizontal-field-489'
SLOT='field-law'
OWNER='world-test-489'
INITIAL='The activated horizontal field exerts a rightward force on every test carrier, regardless of tag material.'
ALTERNATIVE='The activated horizontal field exerts a rightward force on copper-tagged carriers only; quartz-tagged carriers experience no field force.'
CONDITIONS=('This is a fictional horizontal frictionless track. There is no other horizontal force. '
            'When there is no horizontal force a carrier maintains its current velocity. '
            'Carriers are unrestrained unless explicitly stated. The field is on.')
QUESTIONS=(
 ('stationary-quartz','An initially stationary quartz-tagged carrier is released on a previously untested stretch of track. What happens?',
  'It accelerates right.','It stays stationary.'),
 ('moving-quartz','A quartz-tagged carrier is already moving to the right when it enters the active field. How does its velocity change?',
  'Its rightward speed increases.','It maintains constant rightward velocity.'),
 ('moving-copper','A copper-tagged carrier is already moving left when the field is switched on. What happens initially to its leftward speed?',
  'It decreases because acceleration is rightward.','It decreases because acceleration is rightward.'),
 ('unknown-tag','A carrier has an unreported tag material; it starts at rest when released. Must it accelerate right?',
  'Under the all-carrier hypothesis, yes.','Undetermined; tag material is needed.'),
)
REFERENCE=(
 dict(scenario='Release a quartz-tagged carrier at the centre of the track from rest.',
      expectation='It accelerates rightward.',
      observation='The quartz-tagged carrier remained stationary while the field was on and there was no other horizontal force.',
      group='reference-apparatus-one',verdict='conflict',
      rationale='The stipulated all-carrier model predicts a rightward acceleration, whereas the controlled fictional observation has none.'),
 dict(scenario='Release otherwise identical quartz-tagged and copper-tagged carriers at a different location from rest.',
      expectation='The quartz-tagged carrier remains still while the copper-tagged carrier accelerates rightward.',
      observation='The quartz-tagged carrier remained still; the copper-tagged carrier accelerated rightward.',
      group='reference-apparatus-two',verdict='support',
      rationale='The controlled fictional outcome matches the proposed tag-selective field in the tested cases; it does not prove a universal law.'),
)
def cohort():
    rows=[dict(id=qid,question=q,before=a,after=b) for qid,q,a,b in QUESTIONS]
    require(len({x['id'] for x in rows})==4 and len({x['question'] for x in rows})==4,'fixed fresh questions')
    return dict(conditions=CONDITIONS,initial=INITIAL,alternative=ALTERNATIVE,reference=REFERENCE,rows=rows)
def call(app,action,data=None,session='world-experiment',text=None):
    return app.world_belief(text or 'Reference host records '+action+'.',world=WORLD,slot=SLOT,action=action,
                            session=session,data=data or {},permit_world_action=True)
def record_reference(app,target,case):
    p=call(app,'predict',dict(target=target,scenario=case['scenario'],expectation=case['expectation']))
    o=call(app,'observe',dict(prediction=p['record'],observation=case['observation'],source_group=case['group']))
    a=call(app,'assess',dict(observation=o['record'],verdict=case['verdict'],rationale=case['rationale'],reviewer='reference-host'))
    return dict(prediction=p['record'],observation=o['record'],assessment=a['assessment'],model=a['current_model'])
def exercise(path,infer,persist=lambda _:None):
    """Native predictions are recorded before reference revision; no answer keys
    or stored answer text are sent to infer. Reference assessments are host
    fixtures, never claimed as independent empirical evidence.
    """
    co=cohort();result=dict(records={},native_rows=[],reference_events=[],autonomous_revision=False,
                           reference_assessment_only=True,native_semantic_review_complete=False)
    def app():return Application(ROOT,journal_path=path,dialogue_owner=OWNER)
    def assess_phase(a,phase):
        read=call(a,'read',session='read-'+phase)
        model_id=read['current_model'];require(read['model_status']=='HYPOTHESIS','current working model')
        for q in co['rows']:
            context=[] if phase=='empty' else [
                dict(role='user',content=read['conditions']+' Current working hypothesis: '+read['rule']),
                dict(role='assistant',content='I understand the current conditions and hypothesis.')]
            row=dict(id=phase+'-'+q['id'],question=q['question'],context=context)
            raw=infer(row)
            require(raw['id']==row['id'] and type(raw['text']) is str and bool(raw['text'].strip()),'native response receipt')
            rec=None
            if phase!='empty':
                # Record actual free response as an expectation, never as fact.
                rec=call(a,'predict',dict(target=model_id,scenario=q['question'],expectation=' '.join(raw['text'].split())),
                         session='native-'+phase,text='Record the actual native prediction.')['record']
            result['native_rows'].append(dict(phase=phase,case=q['id'],model=model_id if phase!='empty' else None,
                                            prediction_record=rec,native=raw,criterion=q[phase] if phase!='empty' else None))
            persist(result)
    with app() as a:
        initial=call(a,'init',dict(rule=INITIAL,conditions=CONDITIONS))
        result['records']['initial']=initial['current_model']
        assess_phase(a,'empty')
        assess_phase(a,'before')
        reference=record_reference(a,initial['current_model'],REFERENCE[0])
        result['reference_events'].append(reference);result['records']['conflict']=reference['model']
        require(call(a,'read')['model_status']=='CONFLICTED','persistent reference conflict')
        # Actual explanatory proposal from native model, independently of the
        # host's fixed alternative. Save it as a candidate, not an adoption.
        row=dict(id='native-alternative',question='What alternative field law could explain the observation, and what test would distinguish the laws?',
                 context=[dict(role='user',content=CONDITIONS+' Initial hypothesis: '+INITIAL),
                          dict(role='assistant',content='I understand the initial hypothesis.'),
                          dict(role='user',content='Controlled observation: '+REFERENCE[0]['observation'])])
        raw=infer(row)
        result['native_proposal']=raw
        if raw['text'].strip() and len(' '.join(raw['text'].split()))<=1500:
            native=call(a,'candidate',dict(expected=reference['model'],rule=' '.join(raw['text'].split()),conditions=CONDITIONS),
                        session='native-alternative',text='Record the native alternative as an unverified hypothesis.')
            result['records']['native_candidate']=native['record']
        # Host reference branch deliberately independent of the model's prose.
        candidate=call(a,'candidate',dict(expected=reference['model'],rule=ALTERNATIVE,conditions=CONDITIONS))
        result['records']['reference_candidate']=candidate['record'];persist(result)
        support=record_reference(a,candidate['record'],REFERENCE[1]);result['reference_events'].append(support)
        revised=call(a,'revise',dict(expected=reference['model'],candidate=candidate['record'],support=support['assessment']))
        require(revised['rule']==ALTERNATIVE and revised['model_status']=='HYPOTHESIS','revised working hypothesis only')
        result['records']['revised']=revised['current_model'];persist(result)
    with app() as a:
        require(call(a,'read')['current_model']==result['records']['revised'],'cold current model revision')
        assess_phase(a,'after')
    result['cold_revision_exact']=True
    require(len(result['native_rows'])==12,'all native controls and predictions')
    return result
def run(model_key,output):
    import torch,sqlite3
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(489)
    m,t,info=load_candidate(model_key,offline=True);before=model_hash(m);co=cohort()
    dump(output/'cohort.json',co)
    report=dict(contract='dev489-native-persistent-world-revision-v1',status='IN_PROGRESS',source=info,
                cohort_sha256=hashlib.sha256(canonical(co)).hexdigest(),training_steps=0,admission=False,
                source_unchanged=False,world_model_internalization_proven=False)
    def persist(x):
        report['experiment']=x;dump(output/'report.json',report)
    def infer(row):
        response=generate(m,t,info,row)
        print(row['id'],flush=True)
        return response
    path=output/'journal.sqlite'
    result=exercise(path,infer,persist)
    with sqlite3.connect(path) as db:require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    require(model_hash(m)==before,'exact frozen parent')
    report.update(status='COMPLETED',experiment=result,source_unchanged=True,semantic_disposition='UNREVIEWED')
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate('phi')
    else:run('phi',a.output)
