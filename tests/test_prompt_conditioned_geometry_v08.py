import sys
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_prompt_conditioned_geometry as m

def test_fixed_cohort_and_synthetic_geometric_control():
    c=m.cohort();assert len(c['train'])==len(c['negative'])==len(c['held'])==6
    torch.manual_seed(533)
    p=torch.randn(6,32,dtype=torch.float64);n=torch.randn(6,32,dtype=torch.float64)
    targets=torch.cat([p,torch.randn(24,32,dtype=torch.float64)])
    a,r=m.directions(targets,p,n)
    assert r['negative_training_leakage']<=1e-6
    for v in a.values():
        assert torch.allclose(v@v.T,torch.eye(4,dtype=torch.float64),atol=1e-8,rtol=0)
    # This is deliberately a synthetic geometric check, not native held proof.
    assert m.evaluate(a,p,n)['contrastive']['pair_preference']==6
