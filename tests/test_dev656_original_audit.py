import sys
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_dev656_original import geometry

def test_scope_geometry_independent_oracle():
    a=torch.zeros(4,8192);a[range(4),range(4)]=.5
    b=a.clone();b[3,3]=0;b[3,4]=.5
    x=torch.zeros(8192,dtype=torch.float64);x[4]=1
    y=torch.zeros_like(x)
    r=geometry(a,b,x,y)
    assert r["scope_control_capture"]==0 and r["scope_candidate_capture"]==1
    assert r["scope_difference_norm"]==1
    assert r["control_orthogonality_error"]==r["candidate_orthogonality_error"]==0
