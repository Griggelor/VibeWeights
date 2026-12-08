import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.competence_objectives import content_preference,retention_kl

def test_preference_gradient_and_lengths():
    a=torch.tensor([-2.,-3.],requires_grad=True);b=torch.tensor([-1.],requires_grad=True)
    loss=content_preference(a,b);loss.backward()
    assert torch.all(a.grad<0) and torch.all(b.grad>0)
    assert content_preference(a.detach()+2,b.detach())<loss.detach()
    with pytest.raises(ContractError):content_preference(a,b,margin=float('nan'))

def test_retention_gradient_and_reference_frozen():
    r=torch.randn(3,8,requires_grad=True);q=torch.randn(3,8,requires_grad=True)
    loss=retention_kl(r,q);loss.backward()
    assert r.grad is None and q.grad is not None
    assert abs(float(retention_kl(r,r)))<1e-6
    with pytest.raises(ContractError):retention_kl(r,q[:2])
