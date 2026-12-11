import pytest
import torch
from torch import nn
from vibeweights.abi import ContractError
from vibeweights.latent_port import ResidualAdapter,bind_residual_port


class TupleLayer(nn.Module):
    def forward(self,x):return x*2,'cache'


@pytest.mark.parametrize('tuple_output',[True,False])
def test_disabled_and_zero_exact_then_actual_bounded_write(tuple_output):
    torch.manual_seed(296)
    layer=TupleLayer() if tuple_output else nn.Identity()
    x=torch.randn(1,4,8)
    original=layer(x)
    adapter=ResidualAdapter(8,8,2,max_fraction=.1)
    def hidden(result):return result[0] if tuple_output else result
    for active,writes in ((False,0),(True,1)):
        reads=[]
        with bind_residual_port(layer,adapter=adapter,enabled=active,observe=reads.append) as t:
            out=layer(x)
        assert t=={'calls':1,'writes':writes}
        assert torch.equal(hidden(out),hidden(original))
        assert torch.equal(reads[0],hidden(original))
        if tuple_output:assert out[1]==original[1]
    with torch.no_grad():adapter.up.weight.normal_(0,2)
    with bind_residual_port(layer,adapter=adapter) as trace:out=layer(x)
    h=hidden(original);delta=hidden(out)-h
    assert trace['writes']==1 and not torch.equal(hidden(out),h)
    assert torch.all(delta.norm(dim=-1)<=.1*h.norm(dim=-1)+1e-6)
    assert torch.equal(hidden(layer(x)),h)


def test_separate_source_and_local_trainability():
    torch.manual_seed(1)
    a=ResidualAdapter(5,8,3)
    source=torch.randn(1,2,5,requires_grad=True)
    target=torch.randn(1,2,8)
    expected=target+.02
    opt=torch.optim.SGD(a.parameters(),lr=.5)
    before=(a(source,target)-expected).square().mean().item()
    for _ in range(10):
        opt.zero_grad()
        loss=(a(source,target)-expected).square().mean()
        loss.backward();opt.step()
    assert source.grad is None
    assert (a(source,target)-expected).square().mean().item()<before
    with bind_residual_port(nn.Identity(),adapter=a,source=lambda _:source):pass


def test_contract_and_hook_cleanup():
    layer=nn.Identity();x=torch.ones(1,2,8)
    a=ResidualAdapter(8,8,2)
    with pytest.raises(ContractError,match='tensor contract'):
        with bind_residual_port(layer,adapter=a,source=lambda _:torch.ones(1,3,8)):
            layer(x)
    assert not layer._forward_hooks and torch.equal(layer(x),x)
    with pytest.raises(ContractError,match='call budget'):
        with bind_residual_port(layer,max_calls=1):
            layer(x);layer(x)
    assert not layer._forward_hooks
    with pytest.raises(ContractError,match='tensor contract'):
        a(torch.full_like(x,float('nan')),x)
    with pytest.raises(ContractError):ResidualAdapter(8,8,9)
    with pytest.raises(ContractError):ResidualAdapter(8,8,2,max_fraction=float('inf'))


def test_observer_cannot_mutate_original_and_disabled_does_not_read_external():
    layer=nn.Identity();x=torch.ones(1,1,4)
    a=ResidualAdapter(4,4,2)
    def fail(_):raise AssertionError('disabled source called')
    with bind_residual_port(layer,adapter=a,enabled=False,source=fail,
                            observe=lambda h:h.zero_()):
        assert torch.equal(layer(x),x)
    assert x.sum()==4
