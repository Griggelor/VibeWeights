import copy
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import review_causal_offspring_pilot as m
from vibeweights.dialogue_learning import pin
from probe_conversational_fact_offspring import canonical

def fixture():
    rows=m.cohort();report_sha='a'*64
    cc={}
    for i,arm in enumerate(('rule-only','experience'),1):
        cc[arm]=dict(arm=arm,source_bundle=m.BUNDLE,curriculum_sha256=m.CURRICULUM,
            independent_full_model_instance=True,full_durable_archive=False,state_sha256=str(i)*64,
            weight_file_sha256='b'*64,weight_tensor_sha256='c'*64,
            optimizer_target_token_exposures=m.STEPS*(112 if arm=='rule-only' else 288),
            optimizer_input_token_exposures=m.STEPS*(214 if arm=='rule-only' else 624),
            fit=dict(steps=m.STEPS,rank=4,relative_cap=.01,realized_relative_frobenius=.001,
                     original_projection_unchanged=True,native_initial_ce=2.,native_zero_ce=2.,live_weight_write=False))
    arms={};annotations=[]
    for arm in m.ARMS:
        outputs=[]
        for row in rows:
            text=('Fixture positive response.' if arm in ('experience','explicit-reference') or row['kind'] in ('retention','unknown','scope') or (arm=='rule-only' and row['kind']=='rule')
                  else 'Fixture negative response.')
            x=dict(id=row['id'],prefix_sha256='d'*64,prefix_tokens=20,tokens=[1,2],text=text,terminated=True)
            outputs.append(x)
            good=text=='Fixture positive response.'
            annotations.append(dict(arm=arm,id=row['id'],native_sha256=pin(x),
                 answer='correct' if good else 'incorrect',reason='correct' if good else 'incorrect',rationale='Synthetic review fixture only.'))
        arms[arm]=dict(state_sha256=cc[arm]['state_sha256'] if arm in cc else m.PARENT,rows=outputs)
    report=dict(contract=m.PILOT,status='COMPLETED',source_archive_sha256=m.ZIP_SHA,
                source=dict(state_sha256=m.PARENT),source_bundle=m.BUNDLE,curriculum_sha256=m.CURRICULUM,
                source_unchanged=True,cohort=rows,cohort_sha256=m.sha(canonical(rows)),system=m.SYSTEM,limit=m.LIMIT,
                training_steps=2*m.STEPS,formal_qualification=False,dev485_waiver=False,admission=False,population_evaluated=False,
                semantic_disposition='UNREVIEWED',construction=cc,arms=arms)
    review=dict(contract=m.CONTRACT,reviewer='fixture-reviewer',report_sha256=report_sha,rows=annotations)
    cold=dict(contract=m.PILOT,cold_exact=True,report_sha256=report_sha,training_steps=0,admission=False)
    return report,review,report_sha,cold
def test_positive_diagnostic_is_not_admission():
    r,v,h,c=fixture()
    out=m.review_report(r,v,h,c)
    assert out['exploratory_experience_advantage']
    assert out['exploratory_learning_signal']=={'rule-only':False,'experience':True}
    assert out['summary']['experience']['transfer_correct']==3
    assert not out['admission'] and not out['independent_semantic_qualification']
    assert not m.review_report(r,v,h)['exploratory_experience_advantage']
def test_truncated_correct_content_not_whole_answer():
    r,v,h,c=fixture()
    row=r['arms']['experience']['rows'][1];row['terminated']=False
    next(x for x in v['rows'] if x['arm']=='experience' and x['id']==row['id'])['native_sha256']=pin(row)
    out=m.review_report(r,v,h,c)
    assert out['summary']['experience']['content_correct']==8
    assert out['summary']['experience']['whole_correct']==7
    assert not out['exploratory_experience_advantage']
def test_exact_review_and_clone_boundaries():
    r,v,h,c=fixture();v['rows'].pop()
    with pytest.raises(RuntimeError):m.review_report(r,v,h,c)
    r,v,h,c=fixture();v['rows'][8]['answer']='correct'
    with pytest.raises(RuntimeError):m.review_report(r,v,h,c)
    r,v,h,c=fixture();r['construction']['experience']['fit']['realized_relative_frobenius']=.02
    with pytest.raises(RuntimeError):m.review_report(r,v,h,c)
    r,v,h,c=fixture();c['report_sha256']='b'*64
    with pytest.raises(RuntimeError):m.review_report(r,v,h,c)
