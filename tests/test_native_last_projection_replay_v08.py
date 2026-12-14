from types import SimpleNamespace
import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_last_projection_replay import LastProjectionReplay
from vibeweights.native_full_material import state_sha

class MLP(torch.nn.Module):
    def __init__(self):
        super().__init__();self.up=torch.nn.Linear(8,12);self.down_proj=torch.nn.Linear(12,8)
    def forward(self,x):return self.down_proj(torch.tanh(self.up(x)))
class Layer(torch.nn.Module):
    def __init__(self):
        super().__init__();self.post_attention_layernorm=torch.nn.LayerNorm(8);self.mlp=MLP()
    def forward(self,x):return x+self.mlp(self.post_attention_layernorm(x))
class Base(torch.nn.Module):
    def __init__(self):
        super().__init__();self.emb=torch.nn.Embedding(16,8);self.layers=torch.nn.ModuleList([Layer(),Layer()]);self.norm=torch.nn.LayerNorm(8)
    def forward(self,x):
        h=self.emb(x)
        for l in self.layers:h=l(h)
        return self.norm(h)
class Model(torch.nn.Module):
    def __init__(self):
        super().__init__();self.model=Base();self.lm_head=torch.nn.Linear(8,16)
    def forward(self,input_ids,attention_mask,use_cache):
        return SimpleNamespace(logits=self.lm_head(self.model(input_ids)))
def test_native_graph_exact_replay_and_fit():
    torch.manual_seed(518);m=Model().eval().requires_grad_(False)
    before=state_sha(m);e=[dict(input_ids=torch.tensor([[1,2,3,4]]),target_ids=torch.tensor([5,6]))]
    c=LastProjectionReplay(m,e)
    with pytest.raises(ContractError):c.fit(steps=1)
    receipt=c.verify_gradients()
    assert receipt['all_logits_exact'] and receipt['all_gradients_exact']
    assert all(v['gradient_norm']>0 for v in receipt['cases'])
    weight,fit=c.fit(steps=2)
    assert fit['steps']==2 and fit['realized_relative_frobenius']>0 and state_sha(m)==before
    assert weight.data_ptr()!=c.module.weight.data_ptr()
    with torch.no_grad():m.model.emb.weight[0].add_(.1)
    with pytest.raises(ContractError):c.fit(steps=1)
def test_wrong_final_residual_refused():
    m=Model().eval().requires_grad_(False)
    last=m.model.layers[-1]
    last.register_forward_hook(lambda _m,_a,y:y+1)
    e=[dict(input_ids=torch.tensor([[1,2,3]]),target_ids=torch.tensor([4]))]
    with pytest.raises(ContractError,match='residual identity'):LastProjectionReplay(m,e)
