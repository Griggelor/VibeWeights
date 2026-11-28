"""Causality, parameter-matched normalized features, and real tiny integration."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.latent_bridge import bridge_features,fit_features,apply_bridge,fit_bridge_experiment,LatentBridge
from vibeweights.qwen3_fragments import FragmentStore
from test_qwen3_a0 import snapshot,build


def test_normalized_causal_features_are_prefix_local():
    gen=torch.Generator().manual_seed(7)
    h=torch.randn(1,8,12,generator=gen)
    h[:,0]*=1000
    f=bridge_features(h,'causal-rms-v2')
    assert f.shape==(1,8,24)
    assert torch.allclose(f[:,:4],bridge_features(h[:,:4],'causal-rms-v2'))
    assert torch.allclose(bridge_features(3*h,'token-rms-v2'),bridge_features(h,'token-rms-v2'),atol=1e-6)
    assert torch.isfinite(bridge_features(torch.zeros_like(h),'causal-rms-v2')).all()
    with pytest.raises(ContractError,match='feature contract'):bridge_features(h,'unknown')


def test_causal_mapping_fits_without_cross_sequence_leak():
    gen=torch.Generator().manual_seed(13)
    w=torch.randn(16,8,generator=gen)*.1
    def target(x):return x+bridge_features(x,'causal-rms-v2')@w
    seq=[torch.randn(1,8,8,generator=gen) for _ in range(12)]
    t,stats=fit_features([(x,target(x)) for x in seq],representation='causal-rms-v2',rank=16)
    held=torch.randn(1,9,8,generator=gen)
    y=apply_bridge(held,t,representation='causal-rms-v2')
    assert stats['feature_width']==16 and stats['train_tokens']==96
    assert (y-target(held)).norm()<(held-target(held)).norm()*.02
    assert torch.allclose(y[:,:5],apply_bridge(held[:,:5],t,representation='causal-rms-v2'),atol=1e-6)
    with pytest.raises(ContractError,match='tensor shape'):apply_bridge(held,t)


def test_tiny_conditioned_bridge_binding(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root);store=FragmentStore(root)
    train=[[7,8],[9,10],[11,12],[13,14],[7,10,12],[9,8,14]]
    held=[[7,9],[8,11],[10,13],[12,14]]
    for mode,rank in [('token-rms-v2',8),('causal-rms-v2',5)]:
        out=tmp_path/mode
        m=fit_bridge_experiment(store,1,2,train,held,output=out,rank=rank,representation=mode)
        assert m['representation']==mode
        assert m['report']['fit']['feature_width']==32*(2 if mode=='causal-rms-v2' else 1)
        assert m['parameters']==32*((3 if mode=='causal-rms-v2' else 2)*m['rank']+1)
        if m['report']['admitted']:
            assert LatentBridge(store,1,2,out).forward(torch.zeros(1,2,32)).shape==(1,2,32)
        else:
            with pytest.raises(ContractError,match='not admitted'):LatentBridge(store,1,2,out)
