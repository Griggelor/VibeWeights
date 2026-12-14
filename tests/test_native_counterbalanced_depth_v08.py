import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_counterbalanced_depth import cohort,ARMS

def test_paired_counterbalanced_native_cohort():
    rows=cohort()
    assert len(rows['practice'])==len(rows['held'])==28
    assert {q['prompt'] for q in rows['practice']}.isdisjoint(q['prompt'] for q in rows['held'])
    for group in rows.values():
        for pair in range(6):
            sub=[q for q in group if q['pair']==pair]
            assert len(sub)==4
            for swap in (True,False):
                a,b=[q for q in sub if q['swap']==swap]
                assert a['options']==b['options'] and a['label']!=b['label']
            for rule in ('TAVIK','NELUM'):
                assert {q['label'] for q in sub if q['rule']==rule}=={'A','B'}
    assert ARMS==('baseline','fixed1','fixed2','fixed3','ordinary','exploration')
