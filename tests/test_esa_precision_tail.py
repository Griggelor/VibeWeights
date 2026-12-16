import torch
import pytest
from vibeweights.esa_precision_tail import tail_states,chunked_head

def test_chunked_head_reference_matches_small_oracle():
    g=torch.Generator().manual_seed(7)
    r=torch.randn(5,generator=g).bfloat16();y=torch.randn(5,generator=g).bfloat16()
    d=torch.randn(3,5,generator=g)*.001;w=torch.ones(5,dtype=torch.bfloat16)
    a,b=tail_states(r,y,d,w,1e-5)
    head=torch.randn(11,5,generator=g).bfloat16();bias=torch.randn(11,generator=g).bfloat16()
    l,ref=chunked_head(a,b,head,bias,chunk=3)
    torch.testing.assert_close(l,a@head.float().T+bias.float())
    torch.testing.assert_close(ref,(b[1:]-b[:1])@head.double().T)

def test_zero_delta_and_small_update():
    r=torch.ones(4).bfloat16();y=torch.ones(4).bfloat16()
    d=torch.tensor([[0.,0.,0.,0.],[.0001,0.,0.,0.]])
    a,b=tail_states(r,y,d,torch.ones(4),1e-5)
    assert torch.equal(a[0],a[1]) and torch.equal(b[0],b[1])
    assert not torch.equal(a[0],a[2])
    l,ref=chunked_head(a,b,torch.eye(4).bfloat16(),chunk=2)
    assert torch.count_nonzero(ref[0])==0 and torch.count_nonzero(ref[1])>0
    with pytest.raises(ValueError):chunked_head(a,b,torch.eye(4),chunk=0)
