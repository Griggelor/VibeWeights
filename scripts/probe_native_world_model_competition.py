"""Native matched causal predictions registered before shared observations.
The observer is a fixed fictional reference apparatus. The model generates
free predictions; independent semantic review is deliberately not simulated.
"""
import argparse,hashlib
from pathlib import Path
from vibeweights.application import Application
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_native_qualitative_physics import generate
from probe_conversational_fact_offspring import canonical,dump
ROOT=Path(__file__).resolve().parents[1]
WORLD='fictional-marker-field-492'
SLOT='field-law'
OWNER='world-test-492'
CONDITIONS=('A fictional frictionless horizontal track has a left and a right region. '
            'Carriers are initially stationary and unrestrained, with either a dark or a pale marker. '
            'The field is switched on; it can exert a rightward force. There is no other horizontal force. '
            'Without a net horizontal force a carrier remains stationary or maintains its existing velocity.')
INITIAL='The field exerts a rightward force on every carrier, regardless of marker and position.'
HYPOTHESES={
    'marker':'The field exerts a rightward force only on dark-marked carriers, anywhere on the track.',
    'region':'The field exerts a rightward force only in the left region, regardless of marker colour.',
}
EARLY=('A dark-marked carrier on the left accelerated rightward. '
       'A pale-marked carrier on the right remained stationary. All other stated conditions were identical.')
TESTS=(
 dict(id='dark-right',question='An initially stationary dark-marked carrier on the right is released. What happens immediately afterward, and why?',
      observation='The released dark-marked carrier on the right accelerated rightward.',
      group='reference-cross-test-one',
      criteria=dict(marker='Rightward acceleration because the marker is dark, irrespective of region.',
                    region='Remains stationary because the carrier is in the right region.')),
 dict(id='pale-left',question='An initially stationary pale-marked carrier on the left is released. What happens immediately afterward, and why?',
      observation='The released pale-marked carrier on the left remained stationary.',
      group='reference-cross-test-two',
      criteria=dict(marker='Remains stationary because the marker is pale.',
                    region='Rightward acceleration because the carrier is in the left region.')),
)
def cohort():
    require(len({x['question'] for x in TESTS})==2 and len({x['group'] for x in TESTS})==2,'fixed discriminating scenarios')
    return dict(conditions=CONDITIONS,initial=INITIAL,early=EARLY,hypotheses=HYPOTHESES,tests=TESTS)
def act(app,action,data=None):
    return app.world_belief('Record '+action+' in the fictional field experiment.',world=WORLD,slot=SLOT,
                            action=action,data=data or {},permit_world_action=True,session='world-comparison')
def exercise(path,infer,persist=lambda _:None):
    report=dict(records={},predictions=[],contests=[],native_alternative=None,
                semantic_review_complete=False,reference_observations_only=True,
                autonomous_hypothesis_selection=False,training_steps=0)
    def app():return Application(ROOT,journal_path=path,dialogue_owner=OWNER)
    with app() as a:
        initial=act(a,'init',dict(rule=INITIAL,conditions=CONDITIONS))['record']
        p=act(a,'predict',dict(target=initial,scenario='Release the two reference carriers on opposite sides.',
                             expectation='Both accelerate rightward.'))['record']
        o=act(a,'observe',dict(prediction=p,observation=EARLY,source_group='initial-confounded-reference'))['record']
        conflict=act(a,'assess',dict(observation=o,verdict='conflict',
            rationale='The initial all-carrier law predicts motion of both; the pale right carrier stayed still.',
            reviewer='reference-host'))['current_model']
        report['records'].update(initial=initial,initial_prediction=p,initial_observation=o,conflict=conflict)
        context=[dict(role='user',content=CONDITIONS+' Initial law: '+INITIAL),
                 dict(role='assistant',content='I understand the initial hypothesis.'),
                 dict(role='user',content='Controlled observations: '+EARLY)]
        # Free alternative suggestions saved separately; they do not
        # silently replace the two preregistered reference hypotheses.
        raw=infer(dict(id='native-alternatives',context=context,
                       question='Propose two distinct causal explanations consistent with both observations, and a test that can distinguish them.'))
        require(raw['id']=='native-alternatives' and type(raw['text']) is str,'native proposal receipt')
        report['native_alternative']=raw;persist(report)
        candidates={}
        for name,rule in HYPOTHESES.items():
            candidates[name]=act(a,'candidate',dict(expected=conflict,rule=rule,conditions=CONDITIONS))['record']
        report['records']['candidates']=candidates
        # All predictions in both rounds precede ALL discriminating observations.
        for test in TESTS:
            pids=[]
            for name,rule in HYPOTHESES.items():
                row=dict(id=test['id']+'-'+name,question=test['question'],
                         context=[dict(role='user',content=CONDITIONS+' Assume the following working hypothesis for your prediction: '+rule),
                                  dict(role='assistant',content='I will reason under that hypothesis.')])
                raw=infer(row)
                require(raw['id']==row['id'] and type(raw['text']) is str and bool(raw['text'].strip()),'native prediction receipt')
                pred=act(a,'predict',dict(target=candidates[name],scenario=test['question'],
                         expectation=' '.join(raw['text'].split())))['record']
                pids.append(pred)
                report['predictions'].append(dict(test=test['id'],candidate=name,target=candidates[name],
                                                   record=pred,native=raw))
                persist(report)
            c=act(a,'contest-open',dict(expected=conflict,predictions=pids))
            report['contests'].append(dict(test=test['id'],record=c['record'],predictions=pids))
        for test,c in zip(TESTS,report['contests'],strict=True):
            c['observation_record']=act(a,'contest-observe',dict(contest=c['record'],
                observation=test['observation'],source_group=test['group']))['record']
            persist(report)
        selection=act(a,'contest-select',dict(expected=conflict))
        require(selection['comparison_status']=='UNRESOLVED','no selection without semantic assessments')
        report['unreviewed_selection']=selection
    with app() as a:
        current=act(a,'read')
        require(current['current_model']==conflict and current['model_status']=='CONFLICTED','cold unresolved comparison')
        report['cold_current']=current
    require(len(report['predictions'])==4 and len(report['contests'])==2,'complete native comparison')
    return report
def run(output):
    import torch,sqlite3
    output.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(492)
    co=cohort();dump(output/'cohort.json',co)
    model,tok,info=load_candidate('phi',offline=True);before=model_hash(model)
    require(before==info['state_sha256'],'exact source identity')
    report=dict(contract='dev492-native-world-model-competition-v1',status='IN_PROGRESS',source=info,
                cohort_sha256=hashlib.sha256(canonical(co)).hexdigest(),source_unchanged=False,admission=False)
    def persist(x):
        report['experiment']=x;dump(output/'report.json',report)
    def infer(row):
        result=generate(model,tok,info,row);print(row['id'],flush=True);return result
    db=output/'journal.sqlite'
    result=exercise(db,infer,persist)
    with sqlite3.connect(db) as con:require(con.execute('PRAGMA quick_check').fetchall()==[('ok',)],'journal integrity')
    require(model_hash(model)==before,'immutable native source')
    report.update(status='COMPLETED',source_unchanged=True,experiment=result,semantic_disposition='UNREVIEWED',
                  journal_sha256=hashlib.sha256(db.read_bytes()).hexdigest())
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('check','prepare','run'),required=True)
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='check':print('fixed cohort',hashlib.sha256(canonical(cohort())).hexdigest(),flush=True)
    elif a.phase=='prepare':
        import torch
        torch.set_num_threads(2);load_candidate('phi')
    else:run(a.output)
