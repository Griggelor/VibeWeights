import pytest
import torch
from vibeweights import scoped_memory as m
from vibeweights.abi import ContractError

def test_cpu_scope_no_invented_gpu_numbers():
    s=m.ScopedMemory("cpu")
    assert s.measure("first",lambda:42)==42
    r=s.report()["phases"][0]
    assert r["allocator_before"] is None and r["allocator_after"] is None
    assert "peak_additional_allocated_bytes" not in r and r["elapsed_seconds"]>=0
    if r["host_after"]["source"]!="unsupported":
        assert r["host_after"]["process_resident_bytes"]>0
        assert r["host_after"]["system_total_bytes"]>=r["host_after"]["system_available_bytes"]>=0
    with pytest.raises(ContractError):s.measure("first",lambda:None)
    with pytest.raises(ValueError):s.measure("fail",lambda:(_ for _ in ()).throw(ValueError()))
    assert s.measure("retry",lambda:True)

def test_gpu_scope_peak_contract_without_gpu(monkeypatch):
    monkeypatch.setattr(m,"resolve_device",lambda _:torch.device("cuda:0"))
    monkeypatch.setattr(torch.cuda,"synchronize",lambda d:None)
    resets=[];monkeypatch.setattr(torch.cuda,"reset_peak_memory_stats",lambda d:resets.append(str(d)))
    monkeypatch.setattr(m,"host_memory",lambda:{})
    rows=iter([dict(allocated_bytes=100,reserved_bytes=120,peak_allocated_bytes=100,peak_reserved_bytes=120,backend_reported_free_bytes=800),
               dict(allocated_bytes=110,reserved_bytes=140,peak_allocated_bytes=150,peak_reserved_bytes=180,backend_reported_free_bytes=760)])
    monkeypatch.setattr(m,"allocator_memory",lambda d:next(rows))
    s=m.ScopedMemory("cuda:0");s.measure("warm",lambda:None)
    r=s.report()["phases"][0]
    assert resets==["cuda:0"]
    assert r["peak_additional_allocated_bytes"]==50 and r["peak_additional_reserved_bytes"]==60
    assert r["min_boundary_backend_free_bytes"]==760
