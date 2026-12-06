"""Isolated ingress contracts, no fabricated actual receipt evidence."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.reachability_protocol import encode
from vibeweights.serial_persistent_ingress import inspect_ingress

def samples():
    # Eight distinct graph structures, each with a distinct edge count.
    return [[24,*encode(8,[(i,i+1) for i in range(n)],0,7)] for n in range(8)]

def heads(weights=None):
    return {("a",""):(tuple(weights or [0.]*32),0,"","neutral")}

def test_known_unknown_opaque_and_duplicate_are_separate():
    p=samples()
    r=inspect_ingress({"21":0,"98":1},heads(),p+p[:1]+[[25,i] for i in range(8)]+[[98,1]],
                      seed=211101)
    assert r["known_observations"]==1 and len(r["proposals"])==1
    assert r["proposals"][0]["context"]==24
    assert r["proposed_registry"]["21"]==0 and r["proposed_registry"]["98"]==1
    assert r["proposed_registry"]["24"] not in (0,1)
    by={c["context"]:c for c in r["contexts"]}
    assert by[24]["distinct_compatible_structures"]==8 and by[24]["distinct_payloads"]==8
    assert by[25]["opaque_observations"]==8 and not by[25]["candidate_for_perception_proposal"]
    assert r["native_episodes"]==r["native_allocations"]==0 and not r["runtime_changed"]
    assert not r["learning_authorized"] and not r["admission_authorized"]

def test_no_neutral_free_slot_or_host_capacity_means_no_proposal():
    p=samples()
    assert not inspect_ingress({"21":0},heads([1.]*32),p,seed=1)["proposals"]
    assert not inspect_ingress({"21":0},heads(),p,seed=1,max_new_symbols=0)["proposals"]
    assert not inspect_ingress({str(100+i):i for i in range(32)},heads(),p,seed=1)["proposals"]
    with pytest.raises(ContractError,match="registry integrity"):
        inspect_ingress({"21":0,"22":0},heads(),p,seed=1)
