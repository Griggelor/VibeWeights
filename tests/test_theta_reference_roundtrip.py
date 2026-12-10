from pathlib import Path
import sys
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_reference_roundtrip as p


def test_reference_deterministic_and_exact_control():
    a=p.reference().state_dict();b=p.reference().state_dict()
    p.validate(a,b)
    assert p.state_digest(a)==p.state_digest(b)
    assert p.metrics(a[p.KEY],b[p.KEY])['relative_l2']==0.
    r=p.behavior(a,b)
    assert r['reconstructed']['relative_l2']==0.
    assert r['zero_control']['relative_l2']==1.


def test_reject_bad_schema_dtype_and_nan():
    a=p.reference().state_dict()
    for b in ({'other':a[p.KEY]}, {p.KEY:a[p.KEY].half()}, {p.KEY:a[p.KEY][:1]},
              {p.KEY:torch.full_like(a[p.KEY],float('nan'))}):
        with pytest.raises(ValueError):p.validate(a,b)


def test_metrics_detect_changed_function():
    a=p.reference().state_dict();b={p.KEY:-a[p.KEY]}
    r=p.behavior(a,b)
    assert r['reconstructed']['relative_l2']==pytest.approx(2.)
    assert r['reconstructed']['cosine']==pytest.approx(-1.)
    assert p.state_digest(a)!=p.state_digest(b)
