from types import SimpleNamespace
import pytest
import torch
from torch import nn
from vibeweights.abi import ContractError
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.native_cached_language import CachedNativeGenerator,_residual_observation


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
    def forward(self,input_ids,attention_mask,past_key_values,use_cache):
        x=self.embed(input_ids)
        for layer in self.model.layers:x=layer(x)
        n=(0 if past_key_values is None else past_key_values.n)+input_ids.shape[1]
        return SimpleNamespace(logits=self.head(x),past_key_values=Cache(n) if use_cache else None)


def test_physical_observation_components_and_rounding():
    h=torch.tensor([[[1.,2.,0.]]],dtype=torch.bfloat16)
    d=torch.tensor([[[.001,.25,0.]]],dtype=torch.float32)
    y=(h.float()+d).to(h.dtype)
    r=_residual_observation(h,d,y,.25,0)
    assert r['shape']==[1,1,3]
    assert r['changed_components']==[[1]]
    assert r['suppressed_components']==[[1]]
    assert r['requested_nonzero_components']==[[2]]
    assert r['realized_norm']==[[.25]]
    assert r['rounding_error_norm'][0][0]>0
    assert r['target_norm'][0][0]==pytest.approx(5**.5)


@pytest.mark.parametrize('execution',['cached','full-prefix'])
def test_observation_parity_and_cleanup(execution):
    torch.manual_seed(345)
    m=Model().to(torch.bfloat16).eval().requires_grad_(False)
    a=CausalInstructionAdapter(8,width=4,max_fraction=.125).eval().requires_grad_(False)
    kw=dict(source_layer=0,target_layer=1,vocab_size=11,eos_ids=(10,),prefix_limit=16,
        native_dtype=torch.bfloat16,logits_dtype=torch.bfloat16,execution=execution)
    g=CachedNativeGenerator(m,adapter=a,**kw)
    rec=[]
    expected=g.generate((1,2,3),4)
    assert g.generate((1,2,3),4,observe_residual=rec.append)==expected
    assert len(rec)==len(expected[0])
    for i,r in enumerate(rec):
        assert r['offset']==(0 if execution=='full-prefix' or i==0 else i+2)
        assert r['shape'][1]==(3+i if execution=='full-prefix' else 3 if i==0 else 1)
        assert all(v==0 for v in r['realized_norm'][0])
    with torch.no_grad():a.output.weight.normal_(std=.002)
    rec=[]
    expected=g.generate((1,2,3),4)
    assert g.generate((1,2,3),4,observe_residual=rec.append)==expected
    assert any(v>0 for r in rec for v in r['requested_norm'][0])
    def fail(_):raise RuntimeError('observer fault')
    with pytest.raises(RuntimeError,match='observer fault'):
        g.generate((1,),1,observe_residual=fail)
    assert all(not l._forward_hooks for l in m.model.layers)
    assert g.generate((1,),1)
    base=CachedNativeGenerator(m,**kw)
    with pytest.raises(ContractError):
        base.generate((1,),1,observe_residual=rec.append)
