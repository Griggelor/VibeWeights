"""Offline data integrity and cache bounds; not a substitute for real model parity."""
import hashlib
import json
from types import SimpleNamespace
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights import olmicro_reference as m

def entry(p):
    data=p.read_bytes()
    return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}

def source(tmp_path):
    cfg={"model_type":"olmicro"}
    (tmp_path/"config.json").write_text(json.dumps(cfg))
    (tmp_path/"model.safetensors").write_bytes(b"synthetic weight bytes")
    r={"status":"PINNED_DATA","model":m.MODEL,"license":"apache-2.0",
       "revision":"1"*40,"config":cfg,
       "files":{p.name:entry(p) for p in tmp_path.iterdir()}}
    return r

def test_data_receipt_exact_set_and_hash(tmp_path):
    r=source(tmp_path);m.verify_data(tmp_path,r)
    p=tmp_path/"foreign.py";p.write_text("raise RuntimeError('must never import')")
    with pytest.raises(ContractError,match="exact data file set"):m.verify_data(tmp_path,r)
    with pytest.raises(ContractError,match="data only"):m.verify_data(tmp_path,{**r,"files":{**r["files"],p.name:entry(p)}})
    p.unlink()
    with pytest.raises(ContractError,match="source revision"):m.verify_data(tmp_path,{**r,"revision":"main"})
    with pytest.raises(ContractError,match="source bounds"):m.verify_data(tmp_path,{**r,"files":{}})
    (tmp_path/"model.safetensors").write_bytes(b"changed")
    with pytest.raises(ContractError,match="file integrity"):m.verify_data(tmp_path,r)

def test_sharded_map(tmp_path):
    r=source(tmp_path)
    p=tmp_path/"model.safetensors";q=tmp_path/"model-00001-of-00001.safetensors";p.rename(q)
    index=tmp_path/"model.safetensors.index.json"
    index.write_text(json.dumps({"weight_map":{"a":q.name}}))
    r["files"]={p.name:entry(p) for p in tmp_path.iterdir()};m.verify_data(tmp_path,r)
    index.write_text(json.dumps({"weight_map":{"a":"../other.safetensors"}}))
    r["files"][index.name]=entry(index)
    with pytest.raises(ContractError,match="shard map"):m.verify_data(tmp_path,r)

def test_cache_budget_and_types(monkeypatch):
    cache=SimpleNamespace(**{k:[None]*m.DEPTH for k in m.STATE_NAMES})
    assert m.state_bytes(cache)==0
    cache.recurrent_states[0]=torch.ones((1,2,3))
    assert m.state_bytes(cache)==24
    cache.conv_states_q[0]=torch.tensor([float("nan")])
    with pytest.raises(ContractError,match="nonfinite"):m.state_bytes(cache)
    cache.conv_states_q[0]=torch.ones(1,dtype=torch.float64)
    with pytest.raises(ContractError,match="tensor type"):m.state_bytes(cache)
    cache.conv_states_q[0]=None
    monkeypatch.setattr(m,"MAX_STATE_BYTES",23)
    with pytest.raises(ContractError,match="state budget"):m.state_bytes(cache)
    cache.recurrent_states=[None]
    with pytest.raises(ContractError,match="structure"):m.state_bytes(cache)

def test_reference_does_not_import_unpinned_code(tmp_path):
    p=tmp_path/"pinned_olmicro";p.mkdir()
    (p/"__init__.py").write_bytes(b"")
    (p/"configuration_olmicro.py").write_text("raise RuntimeError('must never import')")
    with pytest.raises(ContractError,match="code size"):m.verified_reference(p)
