from copy import deepcopy
from itertools import permutations
import pytest
from vibeweights.abi import ContractError
from vibeweights.social_scoped_evidence_state import local_state,local_instruction

def record(i,value,tier="confirmed-observation",scope="s",prop="p",public=True):
    return dict(evidence_id=i,scope=scope,proposition=prop,value=value,tier=tier,source=i,public_to_recipient=public)

def test_equal_rank_conflict_no_majority_or_order():
    a,b,c=record("a","x"),record("b","y"),record("c","x")
    first=local_state("s","p",[a,b,c])
    assert first["status"]=="UNRESOLVED_EQUAL_TIER_CONFLICT" and first["requires_abstention"]
    assert all(local_state("s","p",list(v))==first for v in permutations([a,b,c]))
    assert local_state("s","p",[a,b,c,a,a])==first
    assert "answer Unknown" in local_instruction(first)
    assert not first["answer_selected"] and not first["release_authorized"]

def test_scope_and_tier_never_count_as_votes():
    a=record("a","x");b=record("b","y","unverified-report");c=record("c","y",scope="other")
    d=record("d","y",prop="other")
    s=local_state("s","p",[a,b,c,d])
    assert s["status"]=="CONSISTENT_CONFIRMED_EVIDENCE" and not s["requires_abstention"]
    assert s["distinct_relevant_records"]==2 and len(s["highest_tier_evidence_sha256"])==1
    assert local_state("s","p",[b])["status"]=="UNVERIFIED_REPORT_ONLY"
    assert local_state("s","p",[c,d])["status"]=="NO_RELEVANT_EVIDENCE"
    assert local_state("s","p",[])["requires_abstention"]

def test_identity_and_disclosure_refused_even_out_of_scope():
    a=record("a","x")
    with pytest.raises(ContractError):local_state("s","p",[a,{**a,"value":"y"}])
    with pytest.raises(ContractError):local_state("s","p",[record("b","x",scope="other",public=False)])
    with pytest.raises(ContractError):local_state("s","p",[record("b","x",tier="invented")])
