import torch,pytest
from vibeweights.esa_step_stability import trajectory_summary,first_step,stratum_losses,LRS

def test_full_trace_not_checkpoint_selection():
    r=trajectory_summary(dict(trajectory_objective=[1.,4.,.5],steps=3,baseline_objective=1.,zero_objective=1.,hook_final_objective=2.))
    assert r["first_ratio"]==4 and r["final_ratio"]==2 and r["increases"]==2 and r["decreases"]==1
    assert r["objective_values"]==[1.,4.,.5,2.]

def test_first_adam_step_and_cap():
    g=torch.tensor([1.,-2.,0.]);a,r=first_step(g,LRS[0],1.)
    torch.testing.assert_close(a,torch.tensor([-.02,.02,0.]))
    b,r=first_step(g,LRS[0],.001)
    assert r["cap_clipped"] and float(b.norm())<=.001000001
    with pytest.raises(ValueError):first_step(g,.1,1.)

def test_strata_last_target():
    r=stratum_losses([torch.zeros(2,3),torch.zeros(3,3)],[torch.zeros(2,dtype=torch.long),torch.ones(3,dtype=torch.long)],["known","unknown"])
    assert r["known"]["tokens"]==2 and r["unknown"]["tokens"]==3
    assert r["known"]["mean_last_target_ce"]==pytest.approx(1.0986123)
