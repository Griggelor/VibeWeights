import copy
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
from cohort_retention_rehearsal import anchors,cohort,assess,totals,anchor_material,curricula

def test_fixed_parent_rehearsal_and_held_pair_contract():
    a,b=cohort('ribbed'),cohort('dotted')
    assert [q['prompt'] for q in a]==[q['prompt'] for q in b]
    assert [q['id'] for q,v in zip(a,b,strict=True) if q['expected']!=v['expected']]==['recall-1','recall-2']
    records=[]
    for q in anchors():
        answer=dict(text=q['expected'],terminated=True,tokens=[1,2])
        records.append(dict(task=q,answer=answer,assessment=assess(q,answer)))
    m=anchor_material(records,'a'*64)
    assert not m['payload']['training_authorized'] and not m['payload']['held_material_present']
    bad=copy.deepcopy(records);bad[0]['answer']['text']='N';bad[0]['assessment']=assess(bad[0]['task'],bad[0]['answer'])
    with pytest.raises(ContractError,match='fixed parent anchor must be verified'):anchor_material(bad,'a'*64)
    common=[dict(lesson_id='c'+str(i)) for i in range(9)]
    for i in range(3,7):common[i]['lesson_id']='conditional-'+str(i)
    extra=[dict(lesson_id=q['id']) for q in anchors()]
    arms=curricula(common,extra)
    assert arms['repeat-context'][:9]==arms['retain-context'][:9]==common
    assert len(arms['repeat-context'])==len(arms['retain-context'])==13
    assert arms['repeat-context'][9:]==common[3:7] and arms['retain-context'][9:]==extra
    rows=[dict(id=q['id'],assessment=assess(q,dict(text=q['expected'],terminated=True))) for q in a]
    assert totals(rows)['all_fourteen_correct'] and totals(rows)['opposing_pairs']==2
