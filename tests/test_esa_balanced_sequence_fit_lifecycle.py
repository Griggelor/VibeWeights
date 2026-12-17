"""Small differentiable local fixture exercising the real complete fit function.
No native qualification claimed: source/basis/probe are explicit fixture substitutes.
"""
import sys
from pathlib import Path
import math
import torch
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import esa_native_fit_balanced_sequence as fit
from vibeweights.esa_balanced_sequence_objective import BALANCE_WEIGHT

class TinyCache:
    def __init__(self):
        g=torch.Generator().manual_seed(7)
        self.module=torch.nn.Linear(8,6,bias=False)
        with torch.no_grad():self.module.weight.copy_(torch.randn(6,8,generator=g))
        self.module.requires_grad_(False)
        self.rows=[dict(x=torch.randn(2,8,generator=g),targets=torch.tensor([0,5])),
                   dict(x=torch.randn(2,8,generator=g),targets=torch.tensor([2,5])),
                   dict(x=torch.randn(2,8,generator=g),targets=torch.tensor([1,5])),
                   dict(x=torch.randn(2,8,generator=g),targets=torch.tensor([3,5]))]
        self.examples=[dict(lesson_id=str(i),target_ids=r["targets"],input_ids=torch.ones((1,3),dtype=torch.long)) for i,r in enumerate(self.rows)]
        self.parent_sha="fixture-parent";self.cache_sha="fixture-cache"
    def target_logits(self,r,mode):
        assert mode=="target-fp32-backward"
        return (self.module(r["x"]),)

def material():
    return [dict(lesson_id="0",group="known"),dict(lesson_id="1",group="unknown"),dict(lesson_id="2",group="opposite"),None]

def prepare(monkeypatch,passed):
    monkeypatch.setattr(fit,"assert_source",lambda c:None)
    monkeypatch.setattr(fit,"basis",lambda c,mode:torch.eye(4,8)/2)
    monkeypatch.setattr(fit,"probe_objective",lambda c,a,m:dict(passed=passed))
    monkeypatch.setattr(fit,"STEPS",3)
    return TinyCache()

def test_entire_fit_receipt_and_factor_export(monkeypatch):
    cache=prepare(monkeypatch,True);base=cache.module.weight.detach().clone()
    with torch.no_grad(): expected=tuple(float(v) for v in fit.components(cache,material())[0])
    w,f,r=fit.fit_source(cache,material())
    assert r["status"]=="CONSTRUCTED" and r["steps"]==3
    assert (r["baseline_objective"],r["baseline_ce"],r["baseline_balanced_ce"])==expected
    assert math.isclose(r["hook_final_objective"],(1-BALANCE_WEIGHT)*r["hook_final_ce"]+BALANCE_WEIGHT*r["hook_final_balanced_ce"],rel_tol=1e-6)
    assert len(r["trajectory_objective"])==3
    assert r["zero_objective"]==r["baseline_objective"]
    assert torch.equal(w,(base.float()+f["left"]@f["right"].T).to(base.dtype))
    assert torch.equal(cache.module.weight,base) and not cache.module._forward_hooks
    assert 0<r["realized_relative_change"]<=r["relative_cap"]
    assert r["admission"] is False

def test_refusal_produces_no_material(monkeypatch):
    cache=prepare(monkeypatch,False)
    w,f,r=fit.fit_source(cache,material())
    assert w is None and f is None and r["status"]=="PROBE_REFUSED" and r["steps"]==0
    assert not cache.module._forward_hooks
