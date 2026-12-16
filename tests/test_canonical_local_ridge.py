from fractions import Fraction as F
import math
import pytest
import torch
from vibeweights.social_canonical_ridge_reference import fit,score,round_binary32

def test_exact_binary32_ties_and_subnormals():
    assert round_binary32(1+F(1,2**24))==1.
    assert round_binary32(1+F(3,2**24))==1+2**-22
    assert round_binary32(F(1,2**150))==0.
    assert round_binary32(F(3,2**150))==2**-148
    assert round_binary32(-F(1,2**150))==0.
    assert math.copysign(1,round_binary32(-F(1,2**150)))==1
    assert round_binary32(F(2**24-1,2**150))==2**-126
    with pytest.raises(ValueError):round_binary32(F(2**128))

def test_exact_rational_primal_oracle():
    a=([1.,0.],1.);b=([0.,1.],-1.)
    w,r=fit(b,[a])
    assert w==[round_binary32(F(20,21)),round_binary32(F(-20,21))]
    assert score(w,[1.,0.])==w[0]
    assert score(w,[0.,1.])==w[1]
    assert r["observations"]==2
    assert fit(b,[b,a])==(w,r)
    assert fit(a,[b])[0]==w

def test_sign_balance_and_dense_reference():
    rows=[([.5,.5,0.],1.),([0.,.5,.5],1.),([.5,0.,.5],-1.)]
    w,r=fit(rows[-1],list(reversed(rows[:-1])))
    x=torch.tensor([v[0] for v in rows],dtype=torch.float64)
    y=torch.tensor([v[1] for v in rows],dtype=torch.float64)
    d=torch.tensor([.75,.75,1.5],dtype=torch.float64)
    ref=torch.linalg.solve(x.T@(d[:,None]*x)+.05*torch.eye(3,dtype=torch.float64),x.T@(d*y)).float()
    assert torch.equal(torch.tensor(w),ref)
    assert r["sign_counts"]=={"-1":1,"0":0,"1":2}
    with pytest.raises(ValueError):fit(([.1],1.),[])
    with pytest.raises(ValueError):fit(([0.],1.),[])
    with pytest.raises(ValueError):score([1.],[.1])

def test_maximum_selected_row_budget_and_determinism():
    # 48 sparse independent rows; exact arithmetic remains bounded by retained history.
    rows=[]
    for i in range(48):
        x=[0.]*64;x[i]=1.
        rows.append((x,(-1.,0.,1.)[i//16]))
    w,r=fit(rows[-1],list(reversed(rows[:-1])))
    assert r["observations"]==48
    assert r["sign_counts"]=={"-1":16,"0":16,"1":16}
    assert w[:16]==[round_binary32(F(-20,21))]*16
    assert w[16:32]==[0.]*16
    assert w[32:48]==[round_binary32(F(20,21))]*16
    assert fit(rows[0],rows[1:])[0]==w


def test_canonical_json_bytes_explicit_lf(tmp_path):
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
    from probe_canonical_publication_ridge import dump
    p=tmp_path/"test.json";dump(p,{"a":1})
    assert p.read_bytes()==b'{\n  "a": 1\n}\n'
