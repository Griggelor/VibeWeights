import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_stratified_publication import cohort,BUDGETS
from cohort_context_publication import cohort as old
def test_prospective_stratified_comparison_cohort():
    c=cohort();assert all(len(v)==8 for v in c.values())
    assert not {q['question'] for v in c.values() for q in v}&{q['question'] for v in old().values() for q in v}
    assert BUDGETS['stratified']=={**BUDGETS['sgd'],'stratified_publication':1}
    for rows in c.values():
        assert sum(q['kind']=='recall' for q in rows)==2
        assert {q['expected'] for q in rows if q['kind']=='conditional'}=={'striped','speckled'}
