import torch
import torch.nn.functional as F
import pytest
from vibeweights.esa_balanced_sequence_objective import objective,candidate_specs,objective_specs
from vibeweights.esa_matched_scope_cohort import manifest,SPECS

def test_full_sequence_weight_and_gradient():
    g=torch.Generator().manual_seed(7)
    v=[torch.randn(i,7,generator=g).requires_grad_() for i in [3,2,4,2,5]]
    t=[torch.arange(len(x)) for x in v]
    groups=["known","known","opposite","unknown","rehearsal"]
    l,ce,b=objective(v,t,groups)
    sums=[F.cross_entropy(x,y,reduction="sum") for x,y in zip(v,t)]
    assert torch.equal(ce,sum(sums)/16)
    expected=((sums[0]/3+sums[1]/2)/2+sums[2]/4+sums[3]/2+sums[4]/5)/4
    torch.testing.assert_close(b,expected)
    torch.testing.assert_close(l,(ce+b)/2)
    a=torch.autograd.grad(l,v,retain_graph=True)
    ref=torch.autograd.grad(ce,v)
    for i,(x,y) in enumerate(zip(a,ref)):
        # Includes the last token (EOS in actual practice).
        scale=.5+.5*16/(4*groups.count(groups[i])*len(t[i]))
        torch.testing.assert_close(x,y*scale,rtol=1e-5,atol=1e-7)
    with pytest.raises(ValueError):objective(v[:-1],t[:-1],groups[:-1])

def test_frozen_original_class_coverage():
    for task in ("capsule","lantern"):
        p=manifest(task)["payload"];s=SPECS[task]
        m=candidate_specs(p["practice"],[s["value"],s["opposite"],"unknown"])
        g=objective_specs(m)
        assert [g.count(k) for k in ("known","opposite","unknown","rehearsal")]==[6,1,2,4]
