"""Synthetic contract fixtures, not actual population evidence."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.graph_full_reproduction import DIRECT
from vibeweights.reachability_protocol import encode
from vibeweights.reachability_weights import compile_weights,N,STEPS,encode_input,ReachabilityWeights
from vibeweights.serial_variation_acquisition import _pin
from vibeweights.serial_graph_latent_trace import trace

def test_full_trace_retains_native_final_state_and_raw_query():
    tensors=compile_weights("direct");pin=_pin(tensors)
    p=[list(encode(6,[(0,1),(1,2),(2,3)],0,t)) for t in (2,3)]
    result=trace(tensors,DIRECT,p,expected_tensors_sha256=pin,horizons=list(range(1,STEPS+1)),
                 forward_limit=STEPS,state_byte_limit=4*len(p)*N*(STEPS+2))
    class View:pass
    v=View();v.t=tensors
    final=ReachabilityWeights.forward(v,torch.stack([encode_input(q) for q in p]),return_state=True)
    assert torch.equal(torch.tensor(result["states"])[:,-1],final)
    assert result["states"][0]==result["states"][1]
    assert result["query"][0]!=result["query"][1]
    assert _pin(tensors)==pin and not result["training_authorized"]

def test_budget_pin_and_horizon_guards():
    t=compile_weights("direct");pin=_pin(t);p=[list(encode(2,[(0,1)],0,1))]
    kw=dict(expected_tensors_sha256=pin,horizons=[1,STEPS],forward_limit=2,state_byte_limit=4*N*4)
    for bad in ({"expected_tensors_sha256":"0"*64},{"forward_limit":1},{"state_byte_limit":1},
                {"horizons":[1,1,STEPS]},{"horizons":[1]}):
        with pytest.raises(ContractError):trace(t,DIRECT,p,**{**kw,**bad})
