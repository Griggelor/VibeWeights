import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_competence import cohort,ARMS,summarize,qualification

def test_counterbalanced_fresh_competence_and_bounded_gate():
    c=cohort()
    assert len(c['train'])==72 and len(c['held'])==36
    assert {q['prompt'] for q in c['train']}.isdisjoint(q['prompt'] for q in c['held'])
    for split,n in [('train',16),('held',8)]:
        for i in range(n):
            sub=[q for q in c[split] if q['pair']==i]
            assert len(sub)==4
            for swap in (False,True):
                a,b=[q for q in sub if q['swap']==swap]
                assert a['options']==b['options'] and a['label']!=b['label']
    rows=[dict(arms={a:dict(readout=dict(verified=a=='trained' or q['rule'] is None),
        active=[q['rule']] if a=='trained' and q['rule'] else [],work=0 if a=='baseline' else 2) for a in ARMS})
        for q in c['held']]
    s=summarize(rows);assert qualification(s)['bounded_competence_pass']
    assert not qualification(s)['admission']
    s['trained']['all_four_rule_position_cases_correct']=0
    assert not qualification(s)['bounded_competence_pass']
