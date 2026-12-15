import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cohort_native_context_learning import cohort,assess,totals,WORLD,TRAIN_OTHER
def test_same_questions_opposite_recalled_laws_and_held_scope():
    a,b=cohort('ribbed'),cohort('dotted')
    assert len(a)==len(b)==12
    assert [q['prompt'] for q in a]==[q['prompt'] for q in b]
    assert [q['id'] for q,v in zip(a,b,strict=True) if q['expected']!=v['expected']]==['recall-1','recall-2']
    assert all(TRAIN_OTHER not in q['prompt'] for q in a)
    assert all(q['expected'] not in q['prompt'].lower() for q in a if q['kind']=='recall')
    rows=[dict(id=q['id'],assessment=assess(q,dict(text=q['expected'],terminated=True))) for q in a]
    assert totals(rows)['all_twelve_correct'] and totals(rows)['opposing_pairs']==2
    constant=[dict(id=q['id'],assessment=assess(q,dict(text='Ribbed capsules only.',terminated=True))) for q in a]
    assert totals(constant)['recall']==2 and totals(constant)['opposing_pairs']==0
    assert totals(constant)['wrong_scope']==0
