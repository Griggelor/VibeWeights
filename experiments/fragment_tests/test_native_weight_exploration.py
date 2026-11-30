"""Actual tiny Qwen decoder layer mutation; not a semantic population trial."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.blind_fragment import BlindNativePool
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.native_weight_exploration import NativeBlockVariant,restore_native_variant
from test_qwen3_a0 import snapshot,build

def test_native_cow_mutation(snapshot,tmp_path):
    root=tmp_path/"fragments";build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    plan=[[0,2],[2,4]]
    # Both original spans are shared. Input is a native hidden state.
    x=torch.randn(1,5,pool.store.config.hidden_size,generator=torch.Generator().manual_seed(7))
    baseline=pool._span(2,4).forward(pool._span(0,2).forward(x))
    old={i:id(v) for i,v in pool.blocks.items()}
    clone=NativeBlockVariant(pool,plan,seed=91,rate=0.)
    variant=NativeBlockVariant(pool,plan,seed=91)
    assert clone.index==variant.index and clone.private_bytes()==0
    assert torch.equal(clone.forward(x),baseline)
    y=variant.forward(x)
    assert torch.isfinite(y).all() and not torch.equal(y,baseline)
    assert old=={i:id(pool.blocks[i]) for i in old}
    assert torch.equal(pool._span(2,4).forward(pool._span(0,2).forward(x)),baseline)
    assert variant.private_bytes()==pool._layer_bytes(pool.blocks[variant.index])
    assert len(variant.sharing_report()["shared_indices"])==3
    assert all(r["relative_delta"]==pytest.approx(.05 if r["rms"] else 0.,abs=1e-6)
               for r in variant.recipe["metrics"].values())
    recipe=variant.recipe;digest=variant.recipe_sha256
    variant.close();assert variant.private_bytes()==0
    with pytest.raises(ContractError):variant.forward(x)
    restored=restore_native_variant(pool,recipe,expected_sha256=digest)
    assert torch.equal(restored.forward(x),y)
    restored.close();clone.close()
    with pytest.raises(ContractError):restore_native_variant(pool,{**recipe,"rate":0.},expected_sha256=digest)
