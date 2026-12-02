import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.q8_linear import Q8Linear,TILE

def test_q8_reconstruction_and_bytes():
    rng=torch.Generator().manual_seed(127001)
    layer=torch.nn.Linear(128,70,dtype=torch.float32)
    with torch.no_grad():
        layer.weight.copy_(torch.randn((70,128),generator=rng));layer.weight[0,:64].zero_()
        layer.bias.copy_(torch.randn((70,),generator=rng))
    q=Q8Linear.from_linear(layer)
    g=layer.weight.detach().reshape(70,2,64)
    m=g.abs().amax(-1);scale=torch.where(m>0,m/127,torch.ones_like(m))
    expected=(torch.round(g/scale.unsqueeze(-1)).clamp(-127,127)*scale.unsqueeze(-1)).reshape(70,128)
    actual=torch.cat([q.tile_weight(0,TILE),q.tile_weight(TILE,70)])
    assert torch.equal(actual,expected)
    assert torch.all((actual-layer.weight.detach()).abs()<=scale.repeat_interleave(64,dim=1)*.5+1e-6)
    x=torch.randn((1,5,128),generator=rng)
    assert torch.allclose(q(x),torch.nn.functional.linear(x,expected,layer.bias),atol=2e-5,rtol=2e-5)
    assert q.payload_bytes()==70*128+70*2*4+70*4
    assert not list(q.parameters()) and set(q.state_dict())=={"packed","scales","bias"}
    assert q.packed.dtype==torch.int8
    with pytest.raises(ContractError):q.tile_weight(0,65)
    with pytest.raises(ContractError):q(x.double())

def test_invalid_q8_storage():
    with pytest.raises(ContractError):Q8Linear(torch.full((1,64),-128,dtype=torch.int8),torch.ones((1,1)))
    with pytest.raises(ContractError):Q8Linear(torch.zeros((1,64),dtype=torch.uint8),torch.ones((1,1)))
    with pytest.raises(ContractError):Q8Linear(torch.zeros((1,64),dtype=torch.int8),torch.zeros((1,1)))
