from pathlib import Path
import sys
import pytest
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_trained_reference_retention as p


def test_native_schema_and_cohorts():
    m=p.make_model()
    assert {k:tuple(v.shape) for k,v in m.state_dict().items()}==p.SCHEMA
    ids=[]
    for s in p.SEEDS:
        x,y=p.data(s)
        assert tuple(x.shape)==(p.PER_CLASS[s]*10,3,16,16)
        assert torch.bincount(y).tolist()==[p.PER_CLASS[s]]*10
        assert torch.equal(x,p.data(s)[0])
        ids.append(p.ref.vector_digest(x))
    assert len(set(ids))==3


def test_gate_is_held_and_validation_and_absolute():
    def row(a,b):return {'original':{'accuracy':a},'reconstructed':{'accuracy':b}}
    r={'validation':row(.98,.94),'held':row(.97,.92)}
    assert p.result_gate(r)['bounded_retention_gate']
    r['held']=row(.99,.93)
    assert not p.result_gate(r)['bounded_retention_gate']
    r['held']=row(.94,.94)
    assert not p.result_gate(r)['original_gate']


def test_load_fail_closed():
    m=p.make_model()
    s=m.state_dict()
    assert p.ref.state_digest(p.load_material(s).state_dict())==p.ref.state_digest(s)
    s['fc.0.weight']=s['fc.0.weight'].half()
    with pytest.raises(ValueError):p.load_material(s)
