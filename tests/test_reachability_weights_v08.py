import itertools
import shutil
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.reachability_protocol import encode,bfs_oracle,closure_oracle
from vibeweights.reachability_weights import (stage,ReachabilityWeights,encode_input,STEPS,
    PARAMETERS,WEIGHT_BYTES,compile_weights)

def test_direct_exact_domain_and_material(tmp_path):
    sha=stage(tmp_path/"a",id="a");clone=stage(tmp_path/"b",id="b")
    a=ReachabilityWeights(tmp_path/"a",expected_sha256=sha);b=ReachabilityWeights(tmp_path/"b",expected_sha256=clone)
    assert a.m["weights_sha256"]==b.m["weights_sha256"]
    assert a.artifact_sha256!=b.artifact_sha256
    assert all(v.data_ptr()!=b.t[k].data_ptr() for k,v in a.t.items())
    assert sum(v.numel() for v in a.t.values())==PARAMETERS and a.workload(batch=1)["weight_bytes"]==WEIGHT_BYTES
    # Exhaustive directed simple graphs at n=3, all distinct ordered queries.
    es=list(itertools.permutations(range(3),2));payloads=[]
    for bits in range(1<<len(es)):
        e=[edge for i,edge in enumerate(es) if bits>>i&1]
        payloads.extend(encode(3,e,s,t) for s,t in es)
    for start in range(0,len(payloads),128):
        p=payloads[start:start+128];x=torch.stack([encode_input(v) for v in p])
        expected=[bfs_oracle(v) for v in p]
        assert expected==[closure_oracle(v) for v in p]
        assert a.predict(x)==b.predict(x)==expected
        assert torch.equal(a.forward(x),torch.tensor(expected,dtype=torch.float32))
    chain=encode(12,[(i,i+1) for i in range(11)],0,11);x=encode_input(chain).unsqueeze(0)
    assert a.predict(x,steps=10)==[0] and a.predict(x)==[1]
    a.assert_live();b.assert_live()
    with pytest.raises(ContractError):a.forward(x,steps=12)
    with pytest.raises(ContractError):a.forward(x.repeat(257,1))
    with pytest.raises(ContractError):ReachabilityWeights(tmp_path/"a",expected_sha256=clone)
    # Tamper independent copy, preserving original.
    shutil.copytree(tmp_path/"a",tmp_path/"bad")
    with (tmp_path/"bad"/"weights.safetensors").open("ab") as f:f.write(b"x")
    with pytest.raises(ContractError):ReachabilityWeights(tmp_path/"bad",expected_sha256=sha)
    assert a.predict(x)==[1]
    with pytest.raises(ContractError):stage(tmp_path/"a",id="a")

def test_controls(tmp_path):
    x=encode_input(encode(3,[(0,1),(1,2)],0,2)).unsqueeze(0)
    a=ReachabilityWeights(tmp_path/"zero",expected_sha256=stage(tmp_path/"zero",id="zero",variant="zero"))
    assert a.predict(x)==[0]
    t=compile_weights();r=compile_weights("random")
    for k in t:assert torch.isclose(t[k].double().square().mean(),r[k].double().square().mean(),atol=1e-8,rtol=1e-6)
    assert any(not torch.equal(t[k],r[k]) for k in t)
    a.t["read.b"][0]=1.
    with pytest.raises(ContractError):a.assert_live()
