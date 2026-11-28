"""Differentiable frozen input boundary and downstream-aware adapter fit."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.latent_bridge import LatentBridge
from vibeweights.receiver_bridge import fit_receiver_experiment
from test_qwen3_a0 import snapshot,build


def test_frozen_span_input_gradient_and_inference_parity(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    span=FragmentStore(root).load_span(2,4)
    h=torch.randn(1,3,32,requires_grad=True)
    before=[p.detach().clone() for layer in span.layers for p in layer.parameters()]
    actual=span.forward_grad(h)
    expected=span.forward(h.detach())
    assert torch.allclose(actual,expected,atol=1e-6,rtol=1e-6)
    actual.square().sum().backward()
    assert h.grad is not None and torch.isfinite(h.grad).all() and h.grad.norm()>0
    params=[p for layer in span.layers for p in layer.parameters()]
    assert all(p.grad is None and not p.requires_grad for p in params)
    assert all(torch.equal(a,b) for a,b in zip(before,params))
    with pytest.raises(ContractError,match='frozen gradient'):
        span.forward_grad(h.detach())
    with torch.inference_mode():
        with pytest.raises(ContractError,match='frozen gradient'):span.forward_grad(h)
    params[0].requires_grad_(True)
    with pytest.raises(ContractError,match='frozen gradient'):span.forward_grad(h)


def test_tiny_receiver_refinement_is_bounded_and_gated(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root);store=FragmentStore(root)
    train=[[7,8],[9,10],[11,12],[13,14],[7,10,12],[9,8,14]]
    held=[[7,9],[8,11],[10,13],[12,14]]
    out=tmp_path/'receiver'
    with pytest.raises(ContractError,match='training budget'):
        fit_receiver_experiment(store,1,2,train,held,output=out,rank=8,epochs=5)
    with pytest.raises(ContractError,match='disjoint inputs'):
        fit_receiver_experiment(store,1,2,train,train,output=out,rank=8,epochs=1)
    m=fit_receiver_experiment(store,1,2,train,held,output=out,rank=8,epochs=1)
    r=m['report']
    assert m['training_policy']=='receiver-loss-v1' and r['original_receiver_parameters_frozen']
    assert r['receiver_fit']['steps']==6
    assert len(r['receiver_fit']['training_losses'])==6
    assert set(r['arms'])=={'identity','initial','learned'}
    assert all(len(v)==4 for v in r['arms'].values())
    assert m['parameters']==32*(2*m['rank']+1)
    if r['admitted']:
        assert LatentBridge(store,1,2,out).forward(torch.zeros(1,2,32)).shape==(1,2,32)
    else:
        with pytest.raises(ContractError,match='not admitted'):LatentBridge(store,1,2,out)
