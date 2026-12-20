"""PT02 controls, analytic objective checks and a tiny frozen native-style CPU test."""
from pathlib import Path
from types import SimpleNamespace
import sys
import pytest
import torch
from torch import nn
import torch.nn.functional as F

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pt02_data import build, encode, FAMILIES, SPLITS
from pt02_score import tally
from trial_pt02 import compare, select, parent_gate
from learn_pt02 import payload, dual, objective, Sites, fit, ARMS, CAP, STEPS


def test_training_boundary(tmp_path):
    files=build()
    for k,data in files.items():
        (tmp_path/(k+".json")).write_bytes(encode(data))
    rows=payload(tmp_path)
    assert len({r["question"] for r in rows})==22
    forbidden={q["question"] for f in FAMILIES for stage in SPLITS
               for q in files[f+"-"+stage+"-questions"] if stage!="practice" or not q["pair"]}
    assert not forbidden.intersection(r["question"] for r in rows)
    for i in range(0,16,2):
        a,b=rows[i:i+2]
        assert a["answer"]==b["other"]!=a["other"]==b["answer"]
        assert a["key"].split("-")[0]==b["key"].split("-")[0]
    assert all(r["answer"]=="Unknown" for r in rows[16:])


def test_dual_and_nullspace():
    x=torch.eye(4,7)
    x[:,4]=10
    a,report=dual(x)
    torch.testing.assert_close(x@a,torch.eye(4))
    assert report["sites"]==4
    torch.testing.assert_close(torch.ones(1,7)[:,5:]@a[5:],torch.zeros(1,4))
    with pytest.raises(ValueError,match="rank"):
        dual(torch.ones(4,7))


def test_sequence_contrast_gradient():
    s=torch.linspace(-6,-1,38,dtype=torch.double,requires_grad=True)
    ref,_=objective(s,44,False)
    loss,_=objective(s,44,True)
    torch.testing.assert_close(ref,-s[:22].sum()/44)
    odds=s[:16]-s[22:]
    expected=ref-F.logsigmoid(odds).mean()/2-F.logsigmoid(odds[::2]+odds[1::2]).mean()/2
    torch.testing.assert_close(loss,expected)
    assert torch.autograd.gradcheck(lambda z:objective(z,44,True)[0],(s,))
    grad,=torch.autograd.grad(loss,s)
    assert (grad[:22]<0).all() and (grad[22:]>0).all()
    assert (torch.autograd.grad(ref,s)[0][22:]==0).all()


def test_transfer_and_tie():
    data=build()
    qs=data["kite-development-questions"]
    goals=data["kite-development-targets"]
    ans={k:dict(text=y["initial"],terminated=True) for k,y in goals.items()}
    for q in qs:
        if q["pair"]:
            ans[q["key"]]["text"]="Unknown"
    parent=tally(qs,goals,ans,"initial")
    blind=tally(qs,goals,ans,"blind")
    assert parent_gate(dict.fromkeys(FAMILIES,blind))
    assert not parent_gate(dict.fromkeys(FAMILIES,parent))
    for k in ans:
        ans[k]["text"]=goals[k]["initial"]
    key=next(q["key"] for q in qs if q["pair"])
    ans[key]["text"]="Unknown"
    end=tally(qs,goals,ans,"initial")
    gate=compare("development",qs,parent,end)
    assert len(gate["new_pairs"])==3 and gate["passed"]
    assert not compare("practice",qs,parent,end)["passed"]
    ans["capital"]["text"]="wrong"
    bad=compare("development",qs,parent,tally(qs,goals,ans,"initial"))
    assert not bad["passed"] and bad["losses"]==["capital"]
    report={a:{f:dict(pairs=3,gate=gate) for f in FAMILIES} for a in ARMS}
    assert select(ARMS,report)==["ce"]
    report["contrast"]["kite"]["pairs"]=4
    assert select(ARMS,report)==["contrast"]
    report["contrast"]["chest"]["gate"]=bad
    assert select(ARMS,report)==["ce"]


class Tiny(nn.Module):
    """Fixed lookup activations allow an independent check against a full forward."""
    def __init__(self):
        super().__init__()
        self.model=nn.Module()
        block=nn.Module()
        block.post_attention_layernorm=nn.Identity()
        block.mlp=nn.Module()
        block.mlp.down_proj=nn.Linear(64,16,bias=False)
        self.model.layers=nn.ModuleList([block])
        self.model.norm=nn.Identity()
        self.lm_head=nn.Linear(16,64,bias=False)
        self.x=nn.Embedding.from_pretrained(torch.eye(64))
        self.base=nn.Embedding(64,16)

    def forward(self,input_ids,**kwargs):
        block=self.model.layers[0]
        h=block.post_attention_layernorm(self.base(input_ids))
        y=block.mlp.down_proj(self.x(input_ids))
        return SimpleNamespace(logits=self.lm_head(self.model.norm(h+y)))


def test_tiny_frozen_replay_and_updates():
    with torch.random.fork_rng():
        torch.manual_seed(7)
        m=Tiny().to(torch.bfloat16).eval().requires_grad_(False)
        items=[dict(input_ids=torch.tensor([[i,i+22]]),target_ids=torch.tensor([i+22,63]))
               for i in range(22)]
        items+=[dict(input_ids=torch.tensor([[i,i+44]]),target_ids=torch.tensor([i+44,63]))
                for i in range(16)]
        original=m.model.layers[0].mlp.down_proj.weight.clone()
        sites=Sites(m,items)
        assert len(sites.verify())==4
        _,stats,_=sites.evaluate(torch.zeros(44,16),False)
        expected=torch.cat([m(input_ids=q["input_ids"]).logits[0] for q in items[:22]])
        labels=torch.cat([q["target_ids"] for q in items[:22]])
        assert abs(stats["ce"]-float(F.cross_entropy(expected.float(),labels)))<1e-5
        for arm in ARMS:
            weight,receipt=fit(sites,arm)
            assert receipt["steps"]==len(receipt["trajectory"])==STEPS
            assert 0<receipt["relative_change"]<=CAP
            assert torch.equal(m.model.layers[0].mlp.down_proj.weight,original)
            assert weight.dtype==original.dtype and not torch.equal(weight,original)
