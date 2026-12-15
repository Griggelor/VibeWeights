import sys
from pathlib import Path
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_latent_functional_learning as p


def test_unpack_gradient_and_order():
    raw=torch.arange(12,dtype=torch.float32).reshape(1,3,4).requires_grad_()
    mask=torch.tensor([[True,False,True,False],[False,True,True,False],[False,False,False,False]])
    out=p.unpack(raw,mask,(2,2))
    assert out.tolist()==[[0,2],[5,6]]
    out.sum().backward()
    assert torch.equal(raw.grad[0],mask.float())


def test_masked_step_and_fail_closed():
    x=torch.tensor([1.,2.,3.],requires_grad=True)
    active=torch.tensor([True,False,True])
    r=p.normalized_step(x,x.square().sum(),.1,active)
    assert r['update_norm']==pytest.approx(.1)
    assert x[1].item()==2.
    with pytest.raises(ValueError):p.normalized_step(x,(x*0).sum(),.1,active)


def test_disjoint_data_and_exact_control():
    w=p.ref.reference().state_dict()[p.ref.KEY]
    r=p.assess(w,{'original':w,'initial':w,'latent':-w,'direct':w})
    assert len({v['input_sha256'] for v in r.values()})==3
    assert all(v['arms']['original']['metrics']['relative_l2']==0. for v in r.values())
    assert all(v['arms']['latent']['metrics']['relative_l2']==pytest.approx(2.) for v in r.values())
