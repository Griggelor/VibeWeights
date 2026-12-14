import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_contextual_perception import projection,project,WIDTH,LIMIT
from vibeweights.native_full_material import tensor_sha

def test_projection_and_pooling_deterministic_bounded():
    p=projection(64);assert p.shape==(WIDTH,64)
    assert tensor_sha(p)==tensor_sha(projection(64))
    h=torch.arange(3*64,dtype=torch.float32).reshape(1,3,64)
    a=project(h,p);assert a==project(h.clone(),p)
    assert .999 < torch.tensor(a).norm().item() <=1.
    assert a!=project(h.flip(-1),p)
    assert a==project(h+128,p)
def test_degenerate_overbudget_and_nonfinite_refused():
    p=projection(64)
    with pytest.raises(ContractError):project(torch.ones(1,3,64),p)
    with pytest.raises(ContractError):project(torch.ones(1,LIMIT+1,64),p)
    h=torch.arange(64,dtype=torch.float32).reshape(1,1,64);h[0,0,0]=float('nan')
    with pytest.raises(ContractError):project(h,p)
