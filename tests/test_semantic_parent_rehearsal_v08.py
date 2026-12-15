import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
from cohort_retention_rehearsal import assess as strict,cohort as original
from cohort_retention_rehearsal_semantic import anchors,assess_anchor,anchor_material,cohort,assess

def test_semantic_practice_anchor_does_not_change_held_grammar():
    q=anchors()[0];a=dict(text="Oxygen's chemical symbol is O.",terminated=True,tokens=[1,2])
    assert not strict(q,a)['verified'] and assess_anchor(q,a)['verified']
    assert not assess_anchor(q,{**a,'text':'O or N'})['verified']
    assert not assess_anchor(q,{**a,'text':"Oxygen's chemical symbol is N."})['verified']
    assert not assess_anchor(q,{**a,'terminated':False})['verified']
    rows=[]
    for i,task in enumerate(anchors()):
        answer=a if i==0 else dict(text=task['expected'],terminated=True,tokens=[1,2])
        rows.append(dict(task=task,answer=answer,assessment=assess_anchor(task,answer)))
    m=anchor_material(rows,'a'*64)
    assert m['payload']['practice_grammar_revised_after_dev617_refusal'] and not m['payload']['held_grammar_changed']
    for p in ('ribbed','dotted'):
        assert cohort(p)==original(p)
        for task in cohort(p):
            assert assess(task,a)==strict(task,a)
    rows[0]['assessment']['verified']=False
    with pytest.raises(ContractError):anchor_material(rows,'a'*64)
