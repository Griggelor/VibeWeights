import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.serial_opportunity import observe,plan_opportunities


def row(tag,i,verified=False,work=0,episode=None):
    return {"payload":[tag,i],"episode":episode or f"e-{tag}-{i}","verified":verified,
        "released":[1.] if verified else None,"members":["g"] if work else [],
        "serial_causal":{"actual":{"native_forwards":work},"attempts":[{"workspace_sha256":"w"}]}},f"pin-{tag}-{i}"


def test_distinct_unresolved_only_and_no_work_distinction():
    rows=[row(23,i) for i in range(8)]+[row(24,i,work=2) for i in range(8)]
    rows += [row(25,i,verified=True,work=1) for i in range(8)]+[row(26,1)]*20
    a,b,c,d=observe(rows)
    assert a["candidate_for_exploration"] and a["no_native_work_unresolved"]==8
    assert b["candidate_for_exploration"] and b["attempted_unresolved"]==8
    assert not c["candidate_for_exploration"] and c["resolved"]==8
    assert not d["candidate_for_exploration"] and d["distinct_payloads"]==1


def test_success_dominates_duplicate_failure_without_inflating_evidence():
    rows=[row(23,i) for i in range(9)]+[row(23,0,verified=True,work=1),row(23,0)]
    x=observe(rows)[0]
    assert x["distinct_payloads"]==9 and x["resolved"]==1 and x["unresolved"]==8
    assert not x["candidate_for_exploration"]


def test_capacity_refused_before_journal_read():
    h=Cooperation()
    try:
        with pytest.raises(ContractError,match="host request bound"):
            plan_opportunities(h,"s","a"*64,authorization_sha256="b"*64,seed=1,max_requests=3)
    finally:h.close()
