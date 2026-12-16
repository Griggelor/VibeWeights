import pytest
import torch
from vibeweights.esa_gradient_reference import head_vjp,gradient_metrics,within_limits

@pytest.mark.parametrize("dtype",[torch.float32,torch.bfloat16])
def test_chunked_reference_matches_dense(dtype):
    g=torch.Generator().manual_seed(7)
    w=torch.randn(31,13,generator=g).to(dtype)
    x=torch.randn(5,31,generator=g).to(dtype)
    ref=(x.double()@w.double()).to(dtype)
    got=head_vjp(x,w,chunk=7)
    torch.testing.assert_close(got,ref,rtol=0,atol=0)
    assert got.dtype==dtype
    assert torch.equal(head_vjp(torch.zeros_like(x),w,7),torch.zeros_like(got))

def test_local_gradient_against_native_autograd():
    g=torch.Generator().manual_seed(21)
    x=torch.randn(9,8,generator=g)
    right=torch.randn(8,4,generator=g)
    left=torch.randn(6,4,generator=g).requires_grad_()
    base=torch.randn(9,6,generator=g)
    weight=torch.randn(17,6,generator=g)
    hidden=(base+(x@right)@left.T).tanh()
    logits=hidden@weight.T
    selected=logits[-3:]
    ce=torch.nn.functional.cross_entropy(selected,torch.tensor([2,7,5]))
    full=torch.autograd.grad(ce,left,retain_graph=True)[0]
    grad=torch.autograd.grad(ce,selected,retain_graph=True)[0]
    native_input=torch.zeros_like(hidden);native_input[-3:]=head_vjp(grad,weight,chunk=5)
    fast=torch.autograd.grad(hidden,left,grad_outputs=native_input)[0]
    assert within_limits(gradient_metrics(full,fast),relative=1e-5,cosine=.99999)

def test_reject_bad_material():
    x=torch.ones(2,5);w=torch.ones(5,3)
    with pytest.raises(ValueError):head_vjp(x,w,0)
    with pytest.raises(ValueError):head_vjp(x,w.requires_grad_(),2)
    with pytest.raises(ValueError):head_vjp(x,w.detach().double(),2)
    w=w.detach();w[0,0]=float("nan")
    with pytest.raises(ValueError):head_vjp(x,w,2)
    assert not within_limits(gradient_metrics(torch.zeros(2,2),torch.zeros(2,2)))
