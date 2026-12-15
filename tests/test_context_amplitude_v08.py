import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_context_amplitude import cohort,assess,totals,WORLD,OTHER,SCALES
def test_context_amplitude_cohort_and_separate_competence():
    q=cohort();assert len(q)*len(SCALES)==32
    rows=[dict(id=x['id'],assessment=assess(x,dict(text=x['expected'],terminated=True))) for x in q]
    assert totals(rows)['all_eight_correct'] and totals(rows)['opposing_pairs']==2
    constant=[dict(id=x['id'],assessment=assess(x,dict(text='Striped only.',terminated=True))) for x in q]
    t=totals(constant)
    assert t['recall'] and t['confirmed_correct']==2 and t['opposing_pairs']==0
    assert not t['other_unknown'] and not t['wrong_scope'] and not t['retention']
