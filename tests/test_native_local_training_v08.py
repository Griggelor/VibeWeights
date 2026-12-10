"""Bounded model-free contract tests, not Phi or semantic evidence."""
from types import SimpleNamespace
import pytest
import torch
from torch import nn
from vibeweights.abi import ContractError
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.native_cached_language import CachedNativeGenerator,_native_residual
from vibeweights.native_local_training import NativeLocalTrainingBoundary,_NativeCastResidual


class Cache:
    def __init__(self,n):self.n=n
    def get_seq_length(self):return self.n


class TinyDecoder(nn.Module):
    def __init__(self,dtype):
        super().__init__()
        self.model=nn.Module()
        self.model.layers=nn.ModuleList([nn.Linear(8,8),nn.Tanh(),nn.Linear(8,8)])
        self.embed=nn.Embedding(13,8);self.head=nn.Linear(8,13)
        self.calls=0;self.fail_at=None;self.observe=None;self.last_logits=None
        self.to(dtype).eval().requires_grad_(False)
    def forward(self,input_ids,attention_mask,use_cache,past_key_values=None):
        self.calls+=1
        if self.fail_at==self.calls:raise RuntimeError('fixture failure')
        if self.observe is not None:self.observe()
        x=self.embed(input_ids)
        for layer in self.model.layers:x=layer(x)
        n=(0 if past_key_values is None else past_key_values.n)+input_ids.shape[1]
        assert attention_mask.shape==(1,n)
        logits=self.head(x)
        self.last_logits=logits.detach().clone()
        return SimpleNamespace(logits=logits,past_key_values=Cache(n) if use_cache else None)


def make(dtype=torch.bfloat16):
    torch.manual_seed(335)
    m=TinyDecoder(dtype);a=CausalInstructionAdapter(8,width=4,max_fraction=.25)
    kw=dict(source_layer=0,target_layer=1,vocab_size=13,prefix_limit=16,
            native_dtype=dtype,logits_dtype=dtype)
    return m,a,NativeLocalTrainingBoundary(m,a,**kw),kw


@pytest.mark.parametrize('dtype',[torch.float32,torch.bfloat16])
def test_zero_forward_and_local_gradient(dtype):
    m,a,t,kw=make(dtype)
    prompt=(1,2,3);target=(4,12)
    x=torch.tensor([prompt+target[:-1]])
    baseline=m(x,torch.ones_like(x),use_cache=False).logits.detach()
    a0={k:v.clone() for k,v in a.state_dict().items()}
    m0={k:v.clone() for k,v in m.state_dict().items()}
    x,y=t._sequence(prompt,target)
    before,_=t._loss(x,y,len(prompt),gradient=True)
    assert torch.equal(m.last_logits,baseline)
    grads=torch.autograd.grad(before,tuple(a.parameters()))
    assert any(g.abs().max()>0 for g in grads)
    result=t.step(prompt,target,learning_rate=.01)
    assert result['steps']==1 and result['target_tokens']==2
    assert result['gradient_norm']>0 and result['source_parameters_updated']==0
    assert result['loss_before']==float(before.detach())
    assert result['residual_before']==0
    assert any(not torch.equal(v,a0[k]) for k,v in a.state_dict().items())
    assert all(torch.equal(v,m0[k]) for k,v in m.state_dict().items())
    assert all(p.grad is None for p in (*m.parameters(),*a.parameters()))
    assert all(not l._forward_hooks for l in m.model.layers)
    a.eval().requires_grad_(False)
    g=CachedNativeGenerator(m,adapter=a,eos_ids=(12,),**kw)
    assert 1<=len(g(prompt,2))<=2


def test_bf16_cast_zero_coordinates_exact_and_gradient_explicit():
    h=torch.tensor([[[-0.,1.,-2.,3.]]],dtype=torch.bfloat16)
    d=torch.zeros_like(h,dtype=torch.float32,requires_grad=True)
    y=_NativeCastResidual.apply(h,d,.25)
    assert torch.equal(y.view(torch.int16),h.view(torch.int16))
    assert torch.equal(y,_native_residual(h,d.detach(),.25))
    assert torch.equal(torch.autograd.grad(y.float().sum(),d)[0],torch.ones_like(d))


def test_post_update_failure_rolls_back_and_releases_shared_lease():
    m,a,t,kw=make()
    a0={k:v.clone() for k,v in a.state_dict().items()}
    g=CachedNativeGenerator(m,eos_ids=(12,),**kw)
    m.fail_at=m.calls+2
    with pytest.raises(RuntimeError,match='fixture failure'):
        t.step((1,2),(4,12))
    assert all(torch.equal(v,a0[k]) for k,v in a.state_dict().items())
    assert all(not l._forward_hooks for l in m.model.layers)
    m.fail_at=None
    def observe():
        with pytest.raises(ContractError,match='busy'):
            g((1,),1)
    m.observe=observe
    assert t.step((1,2),(4,12))['steps']==1
    m.observe=None
    assert g((1,),1)


def test_refuses_bad_bindings_and_unbounded_input():
    m,a,t,kw=make()
    for prompt,target in [((True,),(4,)),((1,),()),((1,)*16,(4,12)),((1,),(13,))]:
        with pytest.raises(ContractError):t.step(prompt,target)
    with pytest.raises(ContractError):t.step((1,),(4,),learning_rate=float('nan'))
    with torch.inference_mode():
        with pytest.raises(ContractError):t.step((1,),(4,))
    with torch.no_grad():
        next(m.parameters()).add_(1.)
    with pytest.raises(ContractError,match='binding'):
        t.step((1,),(4,))
    assert all(not l._forward_hooks for l in m.model.layers)


@pytest.mark.parametrize('dtype',[torch.float32,torch.bfloat16])
def test_read_only_native_gradient_probe(dtype):
    m,a,t,kw=make(dtype)
    a0={k:v.clone() for k,v in a.state_dict().items()}
    m0={k:v.clone() for k,v in m.state_dict().items()}
    g=CachedNativeGenerator(m,eos_ids=(12,),**kw)
    def observe():
        with pytest.raises(ContractError,match='busy'):
            g((1,),1)
    m.observe=observe
    result=t.inspect_gradient((1,2,3),(4,12))
    assert result['steps']==result['local_parameters_updated']==result['source_parameters_updated']==0
    assert result['target_tokens']==2 and result['gradient_norm']>0
    assert result['residual']==0 and result['parameter_gradient_norms']['output.weight']>0
    assert all(torch.equal(v,a0[k]) for k,v in a.state_dict().items())
    assert all(torch.equal(v,m0[k]) for k,v in m.state_dict().items())
    assert all(p.grad is None for p in (*m.parameters(),*a.parameters()))
    assert all(not l._forward_hooks for l in m.model.layers)
    m.observe=None
    assert g((1,),1)
    with torch.inference_mode():
        with pytest.raises(ContractError):t.inspect_gradient((1,),(4,))
    m.fail_at=m.calls+1
    with pytest.raises(RuntimeError,match='fixture failure'):
        t.inspect_gradient((1,),(4,))
    assert all(not l._forward_hooks for l in m.model.layers)
    m.fail_at=None
    assert t.inspect_gradient((1,),(4,))['steps']==0



@pytest.mark.parametrize('dtype',[torch.float32,torch.bfloat16])
def test_serial_contrastive_gradient_matches_full_objective(dtype):
    from torch.nn import functional as F
    m,a,t,kw=make(dtype)
    prompt=(1,2,3);positive=(4,12);negative=(5,12)
    params=tuple(a.parameters());old=tuple(p.detach().clone() for p in params)
    m0={k:v.clone() for k,v in m.state_dict().items()}
    xp,yp=t._sequence(prompt,positive);xn,yn=t._sequence(prompt,negative)
    lp,_=t._loss(xp,yp,len(prompt),gradient=True)
    ln,_=t._loss(xn,yn,len(prompt),gradient=True)
    joint=lp+1.25*F.softplus(.5+lp-ln)
    full=torch.autograd.grad(joint,params)
    norm=sum(float(g.double().square().sum()) for g in full)**.5
    scale=min(1.,1./norm)
    expected=tuple(v.add(g,alpha=-.01*scale) for v,g in zip(old,full))
    result=t.contrastive_step(prompt,positive,negative,contrast_weight=1.25)
    assert result['loss_before']==float(joint.detach())
    assert result['gradient_norm']==pytest.approx(norm,rel=1e-5)
    assert result['serial_gradient_passes']==2 and result['source_parameters_updated']==0
    assert result['native_forward_passes']==5
    assert result['gradient_weighting']=='native-output-before-backward'
    assert result['steps']==1 and result['target_tokens']==result['negative_target_tokens']==2
    for actual,wanted in zip(params,expected):
        torch.testing.assert_close(actual,wanted,rtol=1e-5,atol=1e-7)
    assert all(torch.equal(v,m0[k]) for k,v in m.state_dict().items())
    assert all(p.grad is None for p in (*m.parameters(),*a.parameters()))
    assert all(not l._forward_hooks for l in m.model.layers)


def test_contrastive_rollback_and_shared_lease():
    m,a,t,kw=make()
    initial={k:v.clone() for k,v in a.state_dict().items()}
    # Fail during the second post-update evaluation after two serial gradients
    # and one read-only wrong-target scalar pass.
    m.fail_at=m.calls+5
    with pytest.raises(RuntimeError,match='fixture failure'):
        t.contrastive_step((1,2),(4,12),(5,12))
    assert all(torch.equal(v,initial[k]) for k,v in a.state_dict().items())
    assert all(not l._forward_hooks for l in m.model.layers)
    m.fail_at=None
    g=CachedNativeGenerator(m,eos_ids=(12,),**kw)
    def observe():
        with pytest.raises(ContractError,match='busy'):
            g((1,),1)
    m.observe=observe
    assert t.contrastive_step((1,2),(4,12),(5,12))['steps']==1
    m.observe=None
    assert g((1,),1)


def test_contrastive_rejects_bad_target_and_budget():
    m,a,t,kw=make()
    for pos,neg in (((4,12),(4,12)),((4,),(5,12)),((4,12),(13,12))):
        with pytest.raises(ContractError):t.contrastive_step((1,2),pos,neg)
    for kwargs in (dict(contrast_weight=0.),dict(margin=float('nan')),dict(learning_rate=2.)):
        with pytest.raises(ContractError):t.contrastive_step((1,2),(4,12),(5,12),**kwargs)
    with torch.inference_mode():
        with pytest.raises(ContractError):t.contrastive_step((1,2),(4,12),(5,12))
    assert all(not l._forward_hooks for l in m.model.layers)
