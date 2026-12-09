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


def test_explicit_bf16_transport_retains_fp32_adapter_and_zero_parity():
    m,a,_=make();m.to(torch.bfloat16)
    kw=dict(source_layer=0,target_layer=1,vocab_size=11,eos_ids=(10,),prefix_limit=12)
    with pytest.raises(ContractError):
        CachedNativeGenerator(m,**kw)
    kw.update(native_dtype=torch.bfloat16,logits_dtype=torch.bfloat16)
    base=CachedNativeGenerator(m,**kw)
    zero=CachedNativeGenerator(m,adapter=a,**kw)
    xb=[];xz=[]
    assert base.generate((1,2,3),4,observe=xb.append)==zero.generate((1,2,3),4,observe=xz.append)
    assert len(xb)==len(xz) and all(x.dtype==torch.float32 and torch.equal(x,z) for x,z in zip(xb,xz))
    assert all(p.dtype==torch.float32 for p in a.parameters())
    assert all(p.dtype==torch.bfloat16 for p in m.parameters())
    with torch.no_grad():a.output.weight.normal_(std=.03)
    changed=[]
    zero.generate((1,2,3),4,observe=changed.append)
    assert not torch.equal(changed[0],xb[0])
    assert all(not l._forward_hooks for l in m.model.layers)
    wrong=CachedNativeGenerator(m,**{**kw,'logits_dtype':torch.float32})
    with pytest.raises(ContractError):wrong((1,),1)
    assert base((1,),1)


def test_bf16_realized_residual_is_bounded_and_exact_zero():
    from vibeweights.native_cached_language import _native_residual
    h=torch.tensor([[[-0.,1.,-2.,3.]]],dtype=torch.bfloat16)
    y=_native_residual(h,torch.zeros_like(h,dtype=torch.float32),.25)
    assert torch.equal(h.view(torch.int16),y.view(torch.int16))
    with pytest.raises(ContractError):
        _native_residual(h,torch.ones_like(h,dtype=torch.float32)*10,.25)
    y=_native_residual(h,torch.full_like(h,.01,dtype=torch.float32),.25)
    assert (y.double()-h.double()).norm()<=h.double().norm()*.25


def test_explicit_full_prefix_strategy_same_native_lease_and_no_cache():
    class FullModel(Model):
        def forward(self,input_ids,attention_mask,past_key_values,use_cache):
            if use_cache:
                return super().forward(input_ids,attention_mask,past_key_values,use_cache)
            assert past_key_values is None
            assert attention_mask.shape==input_ids.shape
            x=self.embed(input_ids)
            for layer in self.model.layers:x=layer(x)
            return SimpleNamespace(logits=self.head(x),past_key_values=None)
    torch.manual_seed(336)
    m=FullModel().eval().requires_grad_(False)
    a=CausalInstructionAdapter(8,width=4).eval().requires_grad_(False)
    kw=dict(source_layer=0,target_layer=1,vocab_size=11,eos_ids=(10,),prefix_limit=16)
    base=CachedNativeGenerator(m,execution='full-prefix',**kw)
    zero=CachedNativeGenerator(m,execution='full-prefix',adapter=a,**kw)
    cached=CachedNativeGenerator(m,**kw)
    x=[];y=[]
    tokens,n=base.generate((1,2,3),4,observe=x.append)
    z,zn=zero.generate((1,2,3),4,observe=y.append)
    assert tokens==z and n==zn==sum(3+i for i in range(len(tokens)))
    assert len(x)==len(y) and all(torch.equal(p,q) for p,q in zip(x,y))
    def observer(_):
        with pytest.raises(ContractError,match='busy'):
            cached((1,),1)
    assert base.generate((1,2,3),4,observe=observer)[0]==tokens
    with torch.no_grad():a.output.weight.normal_(std=.03)
    changed=[]
    zero.generate((1,2,3),4,observe=changed.append)
    assert not torch.equal(changed[0],x[0])
    assert all(not l._forward_hooks for l in m.model.layers)
    with pytest.raises(ContractError):
        CachedNativeGenerator(m,execution='automatic',**kw)


def test_full_prefix_does_not_silently_switch_to_cache():
    class WrongCacheModel(Model):
        def forward(self,input_ids,attention_mask,past_key_values,use_cache):
            # Deliberately violates full-prefix contract.
            return super().forward(input_ids,attention_mask,past_key_values,True)
    m=WrongCacheModel().eval().requires_grad_(False)
    g=CachedNativeGenerator(m,source_layer=0,target_layer=1,vocab_size=11,
        eos_ids=(10,),execution='full-prefix')
    with pytest.raises(ContractError,match='unexpected cache'):
        g((1,),1)
    assert all(not l._forward_hooks for l in m.model.layers)
