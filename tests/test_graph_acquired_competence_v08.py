import torch
from vibeweights.graph_acquired_competence import fit,features
from vibeweights.reachability_weights import N

def test_learned_affine_readout_not_fixed_answer():
    x=torch.tensor([[n//2+d,n] for n in (8,9) for d in (0,1) for _ in range(12)],dtype=torch.float32)/N
    y=[d for n in (8,9) for d in (0,1) for _ in range(12)]
    good,_=fit(x,y,seed=159001,mode="trained")
    wrong,_=fit(x,y,seed=159001,mode="shuffled")
    assert torch.equal((torch.nn.functional.linear(x,good["majority.w"],good["majority.b"]).flatten()>0).long(),torch.tensor(y))
    assert not torch.equal(good["majority.w"],wrong["majority.w"])
