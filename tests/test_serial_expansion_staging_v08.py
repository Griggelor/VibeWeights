"""Prove constructor call order without allocating model weights."""
import pytest
from vibeweights.abi import ContractError
from vibeweights import serial_expansion_staging as s


def test_projected_cap_before_native_construction(monkeypatch):
    descriptor={"contract":"serial-four-cold-candidate-v1","parent_source":{"head":"old"},
        "parent_qualification":"a"*64,"required_bytes":600,
        "candidate":{"id":"b","kind":"receiver","root":"wsp","bridge_root":"bridge",
            "bridge_sha256":"b"*64,"receiver_provenance":{},"bytes":200,"artifact_sha256":"c"*64}}
    monkeypatch.setattr(s,"describe_expansion_candidate",lambda *a,**kw:descriptor)
    calls=[]
    def allocate(*args,**kw):
        calls.append("allocated")
        raise AssertionError("constructor should not run")
    monkeypatch.setattr(s,"LoopedParityCore",allocate)
    monkeypatch.setattr(s,"Stitch",allocate)
    with pytest.raises(ContractError,match="projected weight cap"):
        s.prepare_expansion_candidate(None,descriptor,weight_budget_bytes=599)
    with pytest.raises(ContractError,match="stale or changed descriptor"):
        s.prepare_expansion_candidate(None,{**descriptor,"required_bytes":599},weight_budget_bytes=600)
    assert not calls
    assert s._preflight(None,descriptor,600)==descriptor
