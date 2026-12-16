import sys
from pathlib import Path
import torch
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.abi import ContractError
import vibeweights.native_context_contrast_basis as module
from cohort_context_contrast_basis import cohort,totals,curricula,WORLD,TRAIN_OTHER,MODES
from cohort_retention_rehearsal import cohort as previous

def test_contrast_first_positions_and_fixed_rank(monkeypatch):
    # Synthetic cache only, no native parity claim. Teacher-forced later
    # positions deliberately different from first prediction activations.
    class Cache:pass
    c=Cache();c.module=torch.nn.Linear(8,8)
    names=['recall-0','recall-1','recall-2',*(f'conditional-{s}-{p}' for s in (WORLD,TRAIN_OTHER) for p in ('ribbed','dotted')),'unknown','scope']
    c.examples=[dict(lesson_id=n) for n in names]
    c.rows=[]
    for i in range(9):
        x=torch.zeros(1,3,8);x[0,0,i%8]=1.;x[0,1,6]=10.;x[0,2,7]=11.
        c.rows.append(dict(projection_input=x,targets=torch.ones(3,dtype=torch.long)))
    monkeypatch.setattr(module,'assert_source',lambda x:None)
    aligned=torch.eye(8)[[0,1,2,7]]/2
    monkeypatch.setattr(module,'basis',lambda *_:aligned)
    a,b,r=module.contrast_basis(c,(WORLD,TRAIN_OTHER))
    assert torch.equal(a,aligned) and b.shape==(4,8)
    assert all(x['contrast_capture']>0.99999 for x in r['pairs'])
    assert all(x['aligned_capture']==0. for x in r['pairs'])
    c.rows[6]['projection_input']=c.rows[5]['projection_input'].clone()
    with pytest.raises(ContractError,match='finite nonzero actual contrast direction'):
        module.contrast_basis(c,(WORLD,TRAIN_OTHER))

def test_fresh_scopes_and_same_training_examples():
    for p in ('ribbed','dotted'):
        rows=cohort(p)
        assert len(rows)==14 and all('-616' not in q['prompt'] for q in rows)
        assert all(q['expected']==o['expected'] for q,o in zip(rows,previous(p),strict=True))
        assert totals([dict(id=q['id'],assessment=dict(verified=True)) for q in rows])['all_fourteen_correct']
    ex=curricula([dict(lesson_id='c'+str(i)) for i in range(9)],[dict(lesson_id='a'+str(i)) for i in range(4)])
    assert ex[MODES[0]]==ex[MODES[1]] and len(ex[MODES[0]])==13
