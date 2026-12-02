import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import DecoderSpan
from vibeweights.native_buffer_budget import require_bytes

def test_mask_preflight_before_layer_access():
    from types import SimpleNamespace
    span=object.__new__(DecoderSpan)
    span.config=SimpleNamespace(hidden_size=2,max_position_embeddings=128)
    span.device=torch.device("cpu");span.max_tokens=128
    assert span.mask_payload_bytes(3)==54
    # No layers/rotary: refusal must precede attention mask and layer execution.
    for cap in (53,True,-1):
        with pytest.raises(ContractError,match="mask buffers budget"):
            span.forward(torch.zeros((1,3,2)),mask_budget_bytes=cap)
    with pytest.raises(ContractError):span.mask_payload_bytes(129)

def test_explicit_exact_boundary():
    require_bytes("test",8,8)
    require_bytes("test",0,0)
    require_bytes("test",8,None)
    with pytest.raises(ContractError,match="exceeded"):require_bytes("test",8,7)
    with pytest.raises(ContractError,match="contract"):require_bytes("test",8,8.)
