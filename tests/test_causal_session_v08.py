import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.causal_session import CausalAdapterSession

def make():
    torch.manual_seed(311)
    a=CausalInstructionAdapter(16,width=8)
    with torch.no_grad():a.output.weight.normal_()
    return a.eval().requires_grad_(False)

def test_incremental_chunks_match_causal_reference():
    a=make();s=torch.randn(2,12,16);t=torch.randn_like(s)
    full=a(s,t);session=CausalAdapterSession(a);parts=[]
    for lo,hi in ((0,5),(5,6),(6,9),(9,12)):
        parts.append(session.step(s[:,lo:hi],t[:,lo:hi],offset=lo))
    assert torch.allclose(torch.cat(parts,dim=1),full,atol=2e-6,rtol=2e-5)
    assert session.tokens==12
    session.close()
    with pytest.raises(ContractError):session.step(s[:,:1],t[:,:1],offset=12)
    other=CausalAdapterSession(a)
    assert torch.allclose(other.step(s,t,offset=0),full)
    assert other.tokens==12

def test_invalid_stream_fails_closed():
    a=make();s=torch.randn(1,3,16)
    session=CausalAdapterSession(a)
    with pytest.raises(ContractError):session.step(s,s,offset=1)
    assert session.closed
    with pytest.raises(ContractError):session.step(s,s,offset=0)
    session=CausalAdapterSession(a)
    session.step(s,s,offset=0)
    with torch.no_grad():a.output.weight.add_(1)
    with pytest.raises(ContractError):session.step(s,s,offset=3)
    assert session.closed
    with pytest.raises(ContractError):CausalAdapterSession(a.requires_grad_(True))

def test_budget_and_zero_init():
    a=CausalInstructionAdapter(8,width=4).eval().requires_grad_(False)
    s=torch.randn(1,256,8);session=CausalAdapterSession(a)
    assert not torch.count_nonzero(session.step(s,s,offset=0))
    with pytest.raises(ContractError):session.step(s[:,:1],s[:,:1],offset=256)
