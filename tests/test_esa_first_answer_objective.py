import pytest
import torch
import torch.nn.functional as F
from vibeweights.esa_first_answer_objective import objective,candidate_specs,objective_specs,CONTRAST_WEIGHT
from vibeweights.esa_matched_scope_cohort import manifest,SPECS

def test_full_ce_retained_and_first_token_discrimination():
    v=torch.tensor([[3.,2.,1.,0.],[0.,0.,0.,2.]],requires_grad=True)
    t=torch.tensor([0,3])
    a=torch.tensor([[.2,.3,.1,1.]],requires_grad=True);b=torch.tensor([3])
    loss,ce,contrast=objective([v,a],[t,b],[([0,1,2],0),None])
    ref=(F.cross_entropy(v,t,reduction="sum")+F.cross_entropy(a,b,reduction="sum"))/3
    assert torch.equal(ce,ref)
    assert torch.equal(contrast,F.cross_entropy(v[:1,:3],torch.tensor([0])))
    assert torch.equal(loss,ce+CONTRAST_WEIGHT*contrast)
    g=torch.autograd.grad(loss,(v,a),retain_graph=True)
    base=torch.autograd.grad(ce,(v,a))
    assert g[0][0,0]<base[0][0,0] and g[0][0,1]>base[0][0,1] and g[0][0,2]>base[0][0,2]
    assert torch.equal(g[0][1],base[0][1]) and torch.equal(g[1],base[1])

def test_native_candidate_identity_contract():
    class Tokenizer:
        def encode(self,v,**kw):return [{"Dotted.":7,"Ribbed.":8,"Unknown.":9}[v],10]
    p=manifest("capsule")["payload"];s=SPECS["capsule"]
    m=candidate_specs(Tokenizer(),p["practice"],[s["value"],s["opposite"],"unknown"])
    assert len(m)==13 and m[-4:]==[None]*4
    assert [x["lesson_id"] for x in m[:9]]==[r["id"] for r in p["practice"]]
    assert [x[1] for x in objective_specs(m)[:9]].count(2)==2
    with pytest.raises(ValueError):objective([torch.zeros(2,4)],[torch.tensor([3,0])],[([0,1,2],0)])
    class Collision:
        def encode(self,v,**kw):return [1,2]
    with pytest.raises(ValueError):candidate_specs(Collision(),p["practice"],[s["value"],s["opposite"],"unknown"])
