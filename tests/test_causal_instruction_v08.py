import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.causal_instruction import CausalInstructionAdapter

def test_zero_identity_causality_and_bound():
    torch.manual_seed(306);a=CausalInstructionAdapter(16,width=8)
    s=torch.randn(1,9,16);t=torch.randn_like(s)
    assert torch.equal(t+a(s,t),t)
    with torch.no_grad():a.output.weight.normal_()
    d=a(s,t);changed=s.clone();changed[:,5:]+=100
    assert torch.allclose(d[:,:5],a(changed,t)[:,:5],atol=1e-6)
    assert torch.allclose(d[:,:5],a(s[:,:5],t[:,:5]),atol=1e-6)
    assert torch.all(d.norm(dim=-1)<=.25*t.norm(dim=-1)+1e-6)
    assert torch.count_nonzero(d)>0

def test_local_gradients_and_contract():
    torch.manual_seed(2);a=CausalInstructionAdapter(8,width=4)
    s=torch.randn(1,5,8,requires_grad=True);t=torch.randn_like(s,requires_grad=True)
    desired=torch.full_like(t,.02);opt=torch.optim.Adam(a.parameters(),lr=.01)
    before=float((a(s,t)-desired).square().mean().detach())
    for _ in range(20):
        opt.zero_grad();loss=(a(s,t)-desired).square().mean();loss.backward();opt.step()
    assert float((a(s,t)-desired).square().mean().detach())<before
    assert s.grad is None and t.grad is None
    with pytest.raises(ContractError):a(s,t[:,:4])
    with pytest.raises(ContractError):a(torch.full_like(s,float('nan')),t)
    with pytest.raises(ContractError):a(torch.zeros(1,257,8),torch.zeros(1,257,8))
