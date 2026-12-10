from pathlib import Path
import sys
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_weight_refinement as p


def test_masked_weight_objective():
    a=torch.tensor([[2.,99.]],requires_grad=True)
    b=torch.tensor([[1.,-99.]])
    m=torch.tensor([[True,False]])
    loss=p.objective(a,b,m)
    assert float(loss.detach())==1.
    loss.backward()
    assert a.grad.tolist()==[[2.,0.]]
    with pytest.raises(ValueError):p.objective(a,torch.zeros_like(b),m)


def test_refinement_keeps_inactive_exact():
    z=torch.tensor([[2.,9.]])
    target=torch.tensor([[1.,0.]])
    mask=torch.tensor([[True,False]])
    out,steps=p.refine(lambda x:x,z,target,mask,mask)
    assert len(steps)==10
    assert out[0,1].item()==9.
    assert p.objective(out,target,mask)<p.objective(z,target,mask)


def test_fresh_cohorts_and_gates():
    x,y=p.cohort('validation');a,b=p.cohort('held')
    assert torch.bincount(y).tolist()==[20]*10
    assert not torch.equal(x,a)
    r={s:{'original':{'accuracy':.99},'initial':{'accuracy':.87},'refined':{'accuracy':.95}} for s in p.SEEDS}
    assert p.gates(r,1.,.5)=={'weight_improved':True,'bounded_retention':True,'no_accuracy_regression':True}
    r['held']['refined']['accuracy']=.90
    assert not p.gates(r,1.,.5)['bounded_retention']
