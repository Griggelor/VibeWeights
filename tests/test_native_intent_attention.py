import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_intent_attention import NativeIntentAttention
from vibeweights.located_memory import compose_located_memory
from test_located_memory import material


def test_attention_trainable_and_exact_state_restore():
    torch.manual_seed(329)
    a=NativeIntentAttention(4,width=3)
    x=torch.randn(1,5,4,requires_grad=True)
    a(x).sum().backward()
    assert x.grad is None
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in a.parameters())
    a.calibrate(2.)
    b=NativeIntentAttention(4,width=3)
    b.load_state_dict(a.state_dict(),strict=True)
    assert torch.equal(a(x),b(x)) and float(b.threshold)==2.
    with pytest.raises(ContractError):
        a(torch.ones(1,257,4))
    with pytest.raises(ContractError):
        a(torch.ones(1,5,4,dtype=torch.float64))


def test_candidate_only_changes_local_relevance():
    e,u,l=material(True,False,True)
    x=torch.ones(1,3,4);y=torch.ones(1,5,4)
    reference=compose_located_memory(e,u,l,x,y,prompt_len=3)
    a=NativeIntentAttention(4,width=3)
    with torch.no_grad():
        for p in a.parameters():
            p.zero_()
        a.network[-1].bias.fill_(1.)
    a.eval().requires_grad_(False)
    result=compose_located_memory(e,u,l,x,y,prompt_len=3,intent_gate=a)
    assert all(torch.equal(i,j) for i,j in zip(reference[:4],result[:4]))
    assert reference[4]==result[4]
    a.calibrate(2.)
    result=compose_located_memory(e,u,l,x,y,prompt_len=3,intent_gate=a)
    assert torch.count_nonzero(result[0])==0 and not bool(result[3][0]) and result[4] is None
    a.train()
    with pytest.raises(ContractError):
        compose_located_memory(e,u,l,x,y,prompt_len=3,intent_gate=a)
