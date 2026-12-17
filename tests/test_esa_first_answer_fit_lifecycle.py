"""Small differentiable local fixture exercising the real complete fit function.
No native qualification claimed: source/basis/probe are explicit fixture substitutes.
"""
import sys
from pathlib import Path
import math
import torch
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from esa_fit_lifecycle import components,fit_after_probe
import hashlib
from vibeweights.esa_first_answer_objective import objective,objective_specs,CONTRACT
from vibeweights.esa_first_answer_objective import CONTRAST_WEIGHT

class TinyCache:
    def __init__(self):
        g=torch.Generator().manual_seed(7)
        self.module=torch.nn.Linear(8,6,bias=False)
        with torch.no_grad():self.module.weight.copy_(torch.randn(6,8,generator=g))
        self.module.requires_grad_(False)
        self.rows=[dict(x=torch.randn(2,8,generator=g),targets=torch.tensor([0,5])),
                   dict(x=torch.randn(2,8,generator=g),targets=torch.tensor([2,5]))]
        self.examples=[dict(lesson_id=str(i),target_ids=r["targets"],input_ids=torch.ones((1,3),dtype=torch.long)) for i,r in enumerate(self.rows)]
        self.parent_sha="fixture-parent";self.cache_sha="fixture-cache"
    def target_logits(self,r,mode):
        assert mode=="target-fp32-backward"
        return (self.module(r["x"]),)

def material():
    return [dict(lesson_id="0",ids=[0,1,2],correct=0),dict(lesson_id="1",ids=[0,1,2],correct=2)]

def evaluate(cache,m):
    return components(cache,m,objective,objective_specs)

def construct(cache,passed):
    return fit_after_probe(cache,material(),torch.eye(4,8)/2,dict(passed=passed),
        evaluate=evaluate,source_check=lambda c:None,frob=lambda t:float(t.float().norm()),
        tensor_sha=lambda t:hashlib.sha256(t.detach().contiguous().view(torch.uint8).numpy().tobytes()).hexdigest(),
        contract=CONTRACT,weight_key="contrast_weight",weight=CONTRAST_WEIGHT,component_key="first_contrast",
        rank=4,steps=3,cap=.03,lr=.02,seed=524)

def test_entire_fit_receipt_and_factor_export():
    cache=TinyCache();base=cache.module.weight.detach().clone()
    with torch.no_grad(): expected=tuple(float(v) for v in evaluate(cache,material())[0])
    w,f,r=construct(cache,True)
    assert r["status"]=="CONSTRUCTED" and r["steps"]==3
    assert (r["baseline_objective"],r["baseline_ce"],r["baseline_first_contrast"])==expected
    assert math.isclose(r["hook_final_objective"],r["hook_final_ce"]+CONTRAST_WEIGHT*r["hook_final_first_contrast"],rel_tol=1e-6)
    assert len(r["trajectory_objective"])==3
    assert r["zero_objective"]==r["baseline_objective"]
    assert torch.equal(w,(base.float()+f["left"]@f["right"].T).to(base.dtype))
    assert torch.equal(cache.module.weight,base) and not cache.module._forward_hooks
    assert 0<r["realized_relative_change"]<=r["relative_cap"]
    assert r["admission"] is False

def test_refusal_produces_no_material():
    cache=TinyCache()
    w,f,r=construct(cache,False)
    assert w is None and f is None and r["status"]=="PROBE_REFUSED" and r["steps"]==0
    assert not cache.module._forward_hooks
