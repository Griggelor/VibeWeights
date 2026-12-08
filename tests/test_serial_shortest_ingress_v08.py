"""Contract checks only: no synthetic report is actual experiment evidence."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.reachability_protocol import encode
from vibeweights.serial_shortest_ingress import (inspect_shortest_ingress,pinned_teacher_payloads,
                                                  checked_continuation,plan_shortest_ingress)

def rows():
    edges=[(i,j) for i in range(10) for j in range(i+1,10)]
    return [[26,*encode(10,edges[:n],0,t)] for n in range(3,27) for t in (8,9)]

def heads(weights=None):
    names=["a","b","c","d","e","f"]
    return {(a,b):(tuple(weights or [0.]*32),0,"0"*64,"neutral")
            for a in names for b in [""]+[x for x in names if x!=a]}

def test_new_symbol_neutral_read_only_and_no_grants():
    p=rows();h=heads();reg={"21":0,"22":1,"23":2,"24":16}
    old=dict(h);result=inspect_shortest_ingress(reg,h,p,expected_inputs_sha256=_hash(p))
    assert h==old and reg=={"21":0,"22":1,"23":2,"24":16}
    assert result["outcome"]=="PROPOSED_ONLY" and result["proposals"][0]["context"]==26
    slot=result["proposals"][0]["slot"]
    assert slot not in reg.values() and result["proposed_registry"]=={**reg,"26":slot}
    assert result["native_episodes"]==result["native_allocations"]==0
    for k in ("learning_authorized","admission_authorized","native_execution_authorized",
              "perception_revision_authorized","runtime_changed","competence_deficit_established","new_skill_claimed"):
        assert result[k] is False

def test_no_neutral_capacity_never_repurposes_nonzero_head():
    p=rows();reg={"21":0,"22":1}
    r=inspect_shortest_ingress(reg,heads([1.]*32),p,expected_inputs_sha256=_hash(p))
    assert r["outcome"]=="NO_NEUTRAL_SLOT" and r["proposed_registry"]==reg and not r["proposals"]

def test_wrong_symbol_duplicate_known_and_unpinned_inputs_refused():
    p=rows()
    for bad in (p[:-1],p[:2]*24,[[25,*p[0][1:]],*p[1:]]):
        with pytest.raises(ContractError):
            inspect_shortest_ingress({"21":0},heads(),bad,expected_inputs_sha256=_hash(bad))
    with pytest.raises(ContractError,match="symbol must be unused"):
        inspect_shortest_ingress({"26":0},heads(),p,expected_inputs_sha256=_hash(p))
    with pytest.raises(ContractError,match="input pin"):
        inspect_shortest_ingress({"21":0},heads(),p,expected_inputs_sha256="0"*64)
    with pytest.raises(ContractError,match="teacher cohort"):
        pinned_teacher_payloads([{"payload":q} for q in p])
    with pytest.raises(ContractError,match="actual positive continuation"):
        checked_continuation({},_hash({}))
    with pytest.raises(ContractError):
        plan_shortest_ingress(None,{},[],expected_report_sha256=_hash({}),expected_checkpoint_sha256="0"*64)
