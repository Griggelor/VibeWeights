import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_counterbalanced_group import cohort,totals,ARMS
from cohort_native_counterbalanced_depth import cohort as private_cohort

def test_group_and_private_use_identical_prospective_paired_cohort():
    assert cohort()==private_cohort()
    rows=[]
    for q in cohort()['held']:
        rows.append(dict(arms={a:dict(readout=dict(verified=(a=='adaptive' or q['rule']=='TAVIK')),
            work=0 if a=='baseline' else 1) for a in ARMS}))
    out=totals(rows)
    assert out['adaptive']['all_four_rule_position_cases_correct']==6
    assert out['fixed1']['all_four_rule_position_cases_correct']==0
    assert out['adaptive']['by_kind']['neutral']['verified']==4
    assert out['baseline']['by_kind']['TAVIK']['recurrent_steps']==0
