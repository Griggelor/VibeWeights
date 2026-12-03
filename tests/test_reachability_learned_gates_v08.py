import shutil
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.reachability_protocol import encode
from vibeweights.reachability_weights import encode_input
from vibeweights.reachability_learned_gates import (teacher_examples,fit_rules,stage,LearnedReachability,
    SEEDS,MAX_EVAL,PARAMETERS,WEIGHT_BYTES)

def test_rule_fit_and_material(tmp_path):
    examples=teacher_examples();assert sum(map(len,examples.values()))==17
    for seed in SEEDS:
        r,m=fit_rules(examples,seed=seed)
        assert all(v["true_correct"]==v["examples"] and v["true_minimum_margin"]>.5 and 0<v["closure_calls"]<=MAX_EVAL for v in m.values())
        assert fit_rules(examples,seed=seed)==(r,m)
    pin=stage(tmp_path/"a",id="a",seed=SEEDS[0],mode="trained",examples=examples)
    clone=stage(tmp_path/"b",id="b",seed=SEEDS[0],mode="trained",examples=examples)
    a=LearnedReachability(tmp_path/"a",expected_sha256=pin);b=LearnedReachability(tmp_path/"b",expected_sha256=clone)
    assert a.m["weights_sha256"]==b.m["weights_sha256"]
    assert a.artifact_sha256!=b.artifact_sha256
    assert all(v.data_ptr()!=b.t[k].data_ptr() for k,v in a.t.items())
    assert sum(v.numel() for v in a.t.values())==PARAMETERS and a.workload(batch=1)["weight_bytes"]==WEIGHT_BYTES
    x=torch.stack([encode_input(encode(12,[(i,i+1) for i in range(11)],0,11)),
                   encode_input(encode(12,[(i,i+1) for i in range(11)],11,0))])
    assert a.predict(x)==b.predict(x)==[1,0] and a.predict(x,steps=10)==[0,0]
    a.assert_live();b.assert_live()
    shutil.copytree(tmp_path/"a",tmp_path/"bad")
    with (tmp_path/"bad"/"weights.safetensors").open("ab") as f:f.write(b"x")
    with pytest.raises(ContractError):LearnedReachability(tmp_path/"bad",expected_sha256=pin)
    with pytest.raises(ContractError):LearnedReachability(tmp_path/"a",expected_sha256=clone)
    a.t["read.b"][0]=1.
    with pytest.raises(ContractError):a.assert_live()

def test_bad_teacher_and_wrong_label_control():
    examples=teacher_examples()
    _,m=fit_rules(examples,seed=SEEDS[0],mode="shuffled")
    assert any(v["true_correct"]!=v["examples"] for v in m.values())
    examples["message"][0]["y"]=2
    with pytest.raises(ContractError):fit_rules(examples,seed=SEEDS[0])
