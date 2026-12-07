import torch
from vibeweights.serial_second_readout import fit,logits,HEAD,SEEDS,STEPS,ADDED_BYTES

def test_generic_multiplicative_fit_and_wrong_teacher_control_are_distinct():
    # Synthetic XOR-free coefficient/ownership test; actual competence tested
    # only in the independently pinned real native cohort.
    x=torch.zeros((48,180),dtype=torch.float32);x[:,-12:]=1.
    z=torch.zeros((48,12),dtype=torch.float32);z[24:,0]=1.
    y=[0]*24+[1]*24
    initial,ri=fit(z,x,y,seed=SEEDS[0],mode="initial")
    trained,rt=fit(z,x,y,seed=SEEDS[0],mode="trained")
    reverse,rr=fit(z,x,y,seed=SEEDS[0],mode="reversed")
    assert set(trained)==set(HEAD) and ADDED_BYTES==sum(v.numel()*4 for v in trained.values())
    assert ri["steps"]==0 and rt["steps"]==rr["steps"]==STEPS
    assert ri["initial_sha256"]==rt["initial_sha256"]==rr["initial_sha256"]
    assert rt["final_sha256"]!=ri["final_sha256"] and rt["final_sha256"]!=rr["final_sha256"]
    assert torch.isfinite(logits(z,x,trained)).all()
    assert torch.allclose(logits(z,x,trained),logits(z.flip(1),x,trained),atol=1e-5,rtol=1e-5)
