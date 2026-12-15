import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_joint_conflict_control import cohort,ARMS,WORLDS,BUDGETS,readout,summarize
from cohort_structured_conflict import cohort as prior
from vibeweights.social_native_text import normalize_budget

def test_fresh_matched_counterworlds_and_explicit_budget():
    for a in ARMS:assert normalize_budget(BUDGETS[a])==BUDGETS[a]
    x,y=[cohort(p) for p in WORLDS]
    for s in ('practice','held'):
        assert not {q['question'] for q in x[s]}&{q['question'] for q in prior(WORLDS[0])[s]}
        for a,b in zip(x[s],y[s],strict=True):
            assert a['question']==b['question'] and a['expected']!=b['expected']
    assert BUDGETS['joint']['max_native_calls']==BUDGETS['independent']['max_native_calls']==6

def test_withheld_not_assessed_and_exposure_reported():
    q=cohort(WORLDS[0])['held'][0];o=q['observer'];receiver=next(k for k in q['private_observations'] if k!=o)
    answer=dict(text=q['expected'],terminated=True)
    r=dict(members=[o,receiver],contributions={o:answer,receiver:dict(private='must not assess')},
        verified=True,utility=1.,updates=[],core_calls=3,native_text=dict(
        exchange=dict(initial={o:answer}),communication=dict(published=[o],updates=[]),
        reception=dict(updates=[],evidence={}),public_learning_resolution=dict(all_public_responses_classified=True,
        response_count=2,effective_learning=False),actual_output_tokens=3,actual_prefix_tokens=12))
    v=readout(q,r,'joint')
    assert v['receiver_verified'] is None and not v['receiver_public']
    s=summarize([dict(readout=v)])
    assert s['group_correct']==1 and s['receiver_correct']==0 and s['receiver_unexposed']==1
