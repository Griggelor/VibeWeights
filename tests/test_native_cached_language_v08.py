from types import SimpleNamespace
import pytest
import torch
from torch import nn
from vibeweights.abi import ContractError
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.native_cached_language import CachedNativeGenerator
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.environment import Signal

class Cache:
    def __init__(self,n):self.n=n
    def get_seq_length(self):return self.n

class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.model=nn.Module()
        self.model.layers=nn.ModuleList([nn.Identity(),nn.Identity()])
        self.embed=nn.Embedding(11,8)
        self.head=nn.Linear(8,11)
        self.fail=False
    def forward(self,input_ids,attention_mask,past_key_values,use_cache):
        x=self.embed(input_ids)
        for layer in self.model.layers:x=layer(x)
        if self.fail:raise RuntimeError('fixture fault')
        n=(0 if past_key_values is None else past_key_values.n)+input_ids.shape[1]
        assert attention_mask.shape==(1,n) and use_cache
        return SimpleNamespace(logits=self.head(x),past_key_values=Cache(n))

def make():
    torch.manual_seed(312)
    m=Model().eval().requires_grad_(False)
    a=CausalInstructionAdapter(8,width=4).eval().requires_grad_(False)
    return m,a,CachedNativeGenerator(m,source_layer=0,target_layer=1,vocab_size=11,eos_ids=(10,),adapter=a,prefix_limit=12)

def test_session_and_existing_language_expert():
    m,a,g=make()
    result,n=g.generate((1,2,3),4)
    assert 1<=len(result)<=4 and n==3+len(result)-1
    assert g((1,2,3),4)==result
    e=NativeLanguageExpert('native',g,vocab_size=11,input_limit=8,output_limit=4)
    proposal=e.forward((Signal('global','language:tokens',(1,2,3)),))
    assert proposal[0].values==result
    assert all(not l._forward_hooks for l in m.model.layers)
    with pytest.raises(ContractError):g((1,)*10,4)
    with pytest.raises(ContractError):g((True,),1)

def test_error_cleanup_and_no_reentrant_session():
    m,a,g=make();m.fail=True
    with pytest.raises(RuntimeError):g((1,),3)
    assert all(not l._forward_hooks for l in m.model.layers)
    m.fail=False
    def observer(_):
        with pytest.raises(ContractError):g((1,),1)
    g.generate((1,),2,observe=observer)
    with pytest.raises(RuntimeError):
        g.generate((1,),2,observe=lambda _: (_ for _ in ()).throw(RuntimeError('observer fault')))
    assert all(not l._forward_hooks for l in m.model.layers)
    assert g((1,),2)
