import sys
from pathlib import Path
import torch,pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
import native_scope_contrast_basis as module
from cohort_scope_contrast_basis import cohort,curricula,MODES
from cohort_retention_rehearsal import cohort as old

def test_scope_direction_fixed_rank_and_saved_activations(monkeypatch):
    class Cache:pass
    c=Cache();c.examples=[dict(lesson_id='scope-pair-same'),dict(lesson_id='scope-pair-other')]
    a=torch.zeros(1,2,8);b=a.clone();a[0,0,4]=1;b[0,0,5]=1;a[0,1,7]=9
    c.rows=[dict(projection_input=v,targets=torch.ones(2,dtype=torch.long)) for v in (a,b)]
    monkeypatch.setattr(module,'assert_source',lambda x:None)
    control=torch.eye(8)[:4]/2
    new,g,act=module.scope_basis(c,control)
    assert new.shape==control.shape and g['scope_control_capture']==0 and g['scope_candidate_capture']>0.99999
    assert torch.equal(act['scope-same'],a[0,0].double())
    c.rows[1]['projection_input']=a.clone()
    with pytest.raises(ContractError,match='finite scope basis direction'):module.scope_basis(c,control)

def test_fresh_matched_scope_cohort():
    for p in ('ribbed','dotted'):
        rows=cohort(p)
        assert len(rows)==14 and all('-616' not in q['prompt'] for q in rows)
        assert [x['expected'] for x in rows]==[x['expected'] for x in old(p)]
    groups=curricula([dict(lesson_id='a'+str(i)) for i in range(9)],
        [dict(lesson_id='b'+str(i)) for i in range(4)],[dict(lesson_id='c'+str(i)) for i in range(2)])
    assert groups[MODES[0]]==groups[MODES[1]] and len(groups[MODES[0]])==15
