"""Strict device resolution and Olmicro native material/state boundary.

Small injected shape config only for device lifecycle checks. Actual model
numerical parity and social ABI smoke remain the separate pinned workflows.
"""
import pytest
import torch
from safetensors.torch import save_file
from vibeweights import olmicro_native as native
from vibeweights.abi import ContractError
from vibeweights.execution_device import resolve_device


def test_native_device_resolution_rejects_unavailable_gpu(monkeypatch,tmp_path):
    monkeypatch.setattr(torch.cuda,"is_available",lambda:False)
    with pytest.raises(RuntimeError,match="no CPU fallback"):
        native.NativeOlmicroPrefix({},tmp_path/"absent",expected_sha256="0"*64,device="cuda:0")
    with pytest.raises(ValueError):resolve_device("cpu:1")
    with pytest.raises(ValueError):resolve_device("meta")


def test_native_material_state_device_boundary(monkeypatch,tmp_path):
    class TinyConfig:
        def __init__(self,raw):
            self.vocab=2;self.vh=self.kh=self.kv=1;self.kd=self.vd=self.dim=2;self.conv=2
        def shapes(self):return {"test":(2,)}
    monkeypatch.setattr(native,"NativeConfig",TinyConfig)
    path=tmp_path/"tiny.safetensors"
    save_file({"test":torch.tensor([1.,2.])},str(path))
    sha=native._digest(path)
    p=native.NativeOlmicroPrefix({},path,expected_sha256=sha,device="cpu")
    assert p.device==torch.device("cpu") and p.parameter_bytes==8
    assert p._t["test"].device==p.device
    assert p.state_bytes(p.fresh_state())==0
    with pytest.raises(ContractError,match="numeric input"):
        p.forward(torch.empty((1,1),device="meta",dtype=torch.long))
    state=p.fresh_state()
    state.identity=(*state.identity[:-1],"cuda:0")
    with pytest.raises(ContractError,match="state identity"):p.state_bytes(state)
    p.device=torch.device("meta")
    with pytest.raises(ContractError,match="weights changed"):p.assert_live()


def test_native_rehydrate_requires_exact_original_material(monkeypatch,tmp_path):
    class TinyConfig:
        def __init__(self,raw):
            self.vocab=2;self.vh=self.kh=self.kv=1;self.kd=self.vd=self.dim=2;self.conv=2
        def shapes(self):return {"test":(2,)}
    monkeypatch.setattr(native,"NativeConfig",TinyConfig)
    path=tmp_path/"tiny.safetensors"
    save_file({"test":torch.tensor([1.,2.])},str(path))
    p=native.NativeOlmicroPrefix({},path,expected_sha256=native._digest(path))
    p.release_weights();p.release_weights()
    assert p.resident_weight_bytes()==0 and p.parameter_bytes==8
    with torch.inference_mode():p.assert_live()
    assert p.resident_weight_bytes()==8 and p._t["test"].tolist()==[1.,2.]
    p.release_weights()
    save_file({"test":torch.tensor([3.,4.])},str(path))
    with pytest.raises(ContractError,match="material integrity"):p.assert_live()
    assert p.resident_weight_bytes()==0


def test_state_transition_rejected_before_weights_reload(monkeypatch,tmp_path):
    class TinyConfig:
        def __init__(self,raw):
            self.vocab=2;self.vh=self.kh=self.kv=1;self.kd=self.vd=self.dim=2;self.conv=2
        def shapes(self):return {"test":(2,)}
    monkeypatch.setattr(native,"NativeConfig",TinyConfig)
    path=tmp_path/"tiny.safetensors"
    save_file({"test":torch.tensor([1.,2.])},str(path))
    p=native.NativeOlmicroPrefix({},path,expected_sha256=native._digest(path))
    p.release_weights()
    state=p.fresh_state()
    assert p.state_payload_bytes(0)==0
    assert p.state_payload_bytes(1)==176
    assert p.state_payload_bytes(2)==192
    for cap in (175,True,-1):
        with pytest.raises(ContractError,match="state transition budget"):
            p.forward(torch.tensor([[0]]),state,state_transition_budget_bytes=cap)
        assert state.tokens==0 and p.resident_weight_bytes()==0
    with pytest.raises(ContractError,match="token budget"):p.state_payload_bytes(65)
