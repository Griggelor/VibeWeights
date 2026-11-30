import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.random_weight_exploration import relative_mutation

def test_relative_random_weight_mutation():
    x=torch.linspace(-1,1,1000,dtype=torch.float32).reshape(20,50);before=x.clone()
    y,r=relative_mutation(x,17)
    assert torch.equal(x,before) and not torch.equal(x,y)
    assert torch.equal(y,relative_mutation(x,17)[0])
    assert not torch.equal(y,relative_mutation(x,18)[0])
    assert r["relative_delta"]==pytest.approx(.05,abs=1e-6)
    clone,c=relative_mutation(x,17,0.)
    assert torch.equal(clone,x) and clone.data_ptr()!=x.data_ptr() and c["changed"]==0
    z,r=relative_mutation(torch.zeros(4),17)
    assert torch.equal(z,torch.zeros(4)) and r["relative_delta"]==0
    for bad in (.1,-.05,True):
        with pytest.raises(ContractError):relative_mutation(x,17,bad)
    with pytest.raises(ContractError):relative_mutation(torch.tensor([float("nan")]),17)
