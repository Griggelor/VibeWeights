"""Synthetic known mapping and tiny frozen Qwen3 integration."""
import json
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.latent_bridge import fit_residual,apply_bridge,fit_bridge_experiment,LatentBridge
from test_qwen3_a0 import snapshot,build


def test_compact_residual_fit_and_shuffled_control():
    gen=torch.Generator().manual_seed(7)
    x=torch.randn(96,8,generator=gen)
    held=torch.randn(16,8,generator=gen)
    a=torch.randn(8,2,generator=gen);b=torch.randn(2,8,generator=gen)
    bias=torch.randn(8,generator=gen)
    def target(v):return v+(v@a)@b+bias
    t,stats=fit_residual(x,target(x),rank=8)
    control,_=fit_residual(x,target(x),rank=8,shuffle=True)
    want=target(held)
    y=apply_bridge(held[None],t)[0]
    bad=apply_bridge(held[None],control)[0]
    assert stats['rank']==8
    assert (y-want).norm()<(held-want).norm()*.002
    assert (y-want).norm()<(bad-want).norm()*.002
    with pytest.raises(ContractError,match='tensor shape'):
        apply_bridge(held[None],{**t,'bias':torch.zeros(7)})
    with pytest.raises(ContractError,match='fit contract'):
        fit_residual(x,target(x),rank=65)


def test_tiny_real_boundary_experiment(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    store=FragmentStore(root)
    train=[[7,8],[9,10],[11,12],[13,14],[7,10,12],[9,8,14]]
    held=[[7,9],[8,11],[10,13],[12,14]]
    out=tmp_path/'bridge'
    with pytest.raises(ContractError,match='disjoint inputs'):
        fit_bridge_experiment(store,1,2,train,train,output=out,rank=8)
    m=fit_bridge_experiment(store,1,2,train,held,output=out,rank=8)
    assert m['binding']['source_stop']==1 and m['binding']['target_start']==2
    assert m['parameters']==32*(2*m['rank']+1)
    assert m['report']['fit']['train_tokens']==14
    assert all(len(v)==4 for v in m['report']['arms'].values())
    assert m['report']['admitted']==m['report']['passed']
    with pytest.raises(ContractError,match='manifest/boundary'):
        LatentBridge(store,1,3,out)
    if m['report']['admitted']:
        loaded=LatentBridge(store,1,2,out)
        assert loaded.forward(torch.zeros(1,2,32)).shape==(1,2,32)
        raw=bytearray((out/'bridge.safetensors').read_bytes());raw[-1]^=1
        (out/'bridge.safetensors').write_bytes(raw)
        with pytest.raises(ContractError,match='artifact integrity'):
            LatentBridge(store,1,2,out)
    else:
        with pytest.raises(ContractError,match='not admitted'):
            LatentBridge(store,1,2,out)
    assert json.loads((out/'manifest.json').read_text(encoding='utf-8'))['manifest']==m
