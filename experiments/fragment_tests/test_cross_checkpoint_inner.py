"""Cross-source and cross-width activation adaptation with frozen actual blocks."""
import torch
import pytest
from transformers import Qwen3Config,Qwen3ForCausalLM
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.fragment_adapters import FrozenPrefix
from vibeweights.inner_span_task import InnerSpan,adapt_latent
from test_qwen3_a0 import snapshot,build


def test_rectangular_adapter_grad_and_anchor():
    h=torch.randn(1,4,8)
    l=torch.randn(8,3,requires_grad=True);r=torch.randn(3,12,requires_grad=True)
    b=torch.zeros(12,requires_grad=True)
    t={'left':l,'right':r,'bias':b}
    y=adapt_latent(h,t,target_width=12)
    assert y.shape==(1,4,12)
    assert torch.allclose(y[:,:2],adapt_latent(h[:,:2],t,target_width=12),atol=1e-6)
    y.square().sum().backward()
    assert all(v.grad is not None and torch.isfinite(v.grad).all() for v in t.values())
    zero={**t,'right':torch.zeros(3,12)}
    assert torch.equal(adapt_latent(h,zero,target_width=12),torch.nn.functional.pad(h,(0,4)))
    with pytest.raises(ContractError,match='shape'):adapt_latent(h,t,target_width=10)


def test_different_checkpoint_and_width_frozen_receiver(snapshot,tmp_path):
    a=tmp_path/'a';build(snapshot,a)
    other=tmp_path/'other';other.mkdir()
    torch.manual_seed(29)
    cfg=Qwen3Config(vocab_size=128,hidden_size=48,intermediate_size=96,
        num_hidden_layers=5,num_attention_heads=4,num_key_value_heads=2,
        head_dim=12,max_position_embeddings=128,tie_word_embeddings=True,
        use_sliding_window=False,attention_bias=False)
    Qwen3ForCausalLM(cfg).eval().save_pretrained(other,safe_serialization=True)
    (other/'LICENSE').write_text('Synthetic independent fixture.\n',encoding='utf-8')
    b=tmp_path/'b';build(other,b)
    source=FrozenPrefix(FragmentStore(a),1)
    receiver=FragmentStore(b)
    core=InnerSpan(source,2,4,receiver_store=receiver)
    assert core.ref['source_width']==32 and core.ref['receiver_width']==48
    assert core.ref['receiver_store_sha256']!=source.ref['store_sha256']
    h=core.latent([7,9,10])
    t={'left':torch.randn(32,4,requires_grad=True),'right':torch.randn(4,48,requires_grad=True),
       'bias':torch.zeros(48,requires_grad=True),'w':torch.randn(48,requires_grad=True),'b':torch.zeros(1,requires_grad=True)}
    score=core.score(h,t)
    assert score.shape==(1,)
    score.square().sum().backward()
    assert all(v.grad is not None and torch.isfinite(v.grad).all() for v in t.values())
    assert all(p.grad is None and not p.requires_grad for layer in core.span.layers for p in layer.parameters())
    assert core.ref!=InnerSpan(source,2,4).ref
