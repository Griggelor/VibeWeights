from itertools import permutations
import pytest
from vibeweights.abi import ContractError
from vibeweights.social_scoped_evidence_revisions import revision_state,revision_instruction

def rec(k,v,n=0,prev=None,scope="s",source="a",tier="confirmed-observation",public=True):
    return dict(evidence_id=k,scope=scope,proposition="p",value=v,tier=tier,source=source,public_to_recipient=public,revision=n,supersedes=prev)

def test_correction_is_order_independent_and_no_answer_selected():
    a,b=rec("a","x"),rec("b","y",1,"a")
    c=rec("c","x",scope="other")
    r=revision_state("s","p",[a,b,c])
    assert r["status"]=="CONSISTENT_CONFIRMED_EVIDENCE" and r["record_disposition"]=={"a":"superseded","b":"active","c":"out-of-scope"}
    assert all(revision_state("s","p",list(v))==r for v in permutations([a,b,c]))
    assert revision_state("s","p",[a,b,c,a])==r
    assert not r["answer_selected"] and not r["release_authorized"]

def test_incomplete_and_fork_fail_closed_without_voting():
    a,b,c=rec("a","x"),rec("b","y",1,"a"),rec("c","x",1,"a")
    assert revision_state("s","p",[b])["status"]=="INCOMPLETE_REVISION_CHAIN"
    r=revision_state("s","p",[a,b,c])
    assert r["status"]=="UNRESOLVED_REVISION_FORK" and r["requires_abstention"]
    assert "answer Unknown" in revision_instruction(r)
    assert revision_state("s","p",[a,rec("d","y",1,"missing",scope="other")])["status"]=="CONSISTENT_CONFIRMED_EVIDENCE"

@pytest.mark.parametrize("bad",[rec("b","y",1,"a",source="b"),rec("b","y",1,"a",scope="other"),rec("b","y",1,"a",tier="unverified-report"),rec("b","y",2,"a"),rec("b","y",1,"a",public=False)])
def test_invalid_ancestry_and_disclosure(bad):
    with pytest.raises(ContractError):revision_state("s","p",[rec("a","x"),bad])
