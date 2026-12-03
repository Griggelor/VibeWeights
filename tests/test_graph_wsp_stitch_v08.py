import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.reachability_weights import stage,ReachabilityWeights,encode_input
from vibeweights.reachability_learned_gates import stage as train,LearnedReachability,teacher_examples
from vibeweights.reachability_protocol import encode
from vibeweights.graph_wsp_stitch import fit

def test_actual_graph_latent_state_and_bridge():
    # The test uses synthetic anchors, not substituted WSP material.
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        a=ReachabilityWeights(root/"a",expected_sha256=stage(root/"a",id="a"))
        b=LearnedReachability(root/"b",expected_sha256=train(root/"b",id="b",seed=144001,mode="trained",examples=teacher_examples()))
        x=encode_input(encode(4,[(0,1),(1,2)],0,2)).unsqueeze(0)
        for c in (a,b):
            r=c.forward(x,return_state=True)
            assert r.tolist()==[[1.,1.,1.]+[0.]*9]
            assert c.forward(x).tolist()==[1.]
            with pytest.raises(ContractError):c.forward(x,return_state=1)
    anchors=torch.arange(12,dtype=torch.float64).reshape(2,6)
    t=fit(anchors,"paired")
    assert torch.equal(torch.tensor([0.,1.],dtype=torch.float64)[:,None]*t["w"]+t["b"],anchors)
    t=fit(anchors,"swapped")
    assert torch.equal(torch.tensor([0.,1.],dtype=torch.float64)[:,None]*t["w"]+t["b"],anchors.flip(0))
    with pytest.raises(ContractError):fit(anchors.float(),"paired")
