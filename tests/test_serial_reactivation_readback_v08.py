import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.serial_reactivation_readback import _prefix,_actual_record,read_reactivation_evidence
from vibeweights.coalition import Cooperation
from vibeweights.social_serial import FOUR_POLICY,METRICS,BUDGET
from vibeweights.social_serial_context import impulse


def test_audit_prefix_requires_exact_order_and_count():
    a,b=sqlite3.connect(":memory:"),sqlite3.connect(":memory:")
    for db in (a,b):
        db.execute("CREATE TABLE social_episodes_v1(session,episode,spec_sha,receipt_sha)")
        db.execute("INSERT INTO social_episodes_v1 VALUES('s','p','x','y')")
    b.execute("INSERT INTO social_episodes_v1 VALUES('s','n','x','z')")
    assert _prefix(a,b,"s",1)==[("n","x","z")]
    with pytest.raises(ContractError,match="audit prefix"):_prefix(a,b,"s",2)
    b.execute("UPDATE social_episodes_v1 SET receipt_sha='changed' WHERE episode='p'")
    with pytest.raises(ContractError,match="audit prefix"):_prefix(a,b,"s",1)
    a.close();b.close()


def test_archived_receipt_rechecks_actual_eligibility_and_oracle():
    p=[98,191000];usage=dict.fromkeys(METRICS,0);usage.update(subsets=1,oracle_calls=1)
    per={"contract":BUDGET,**usage};state={"revision":1,"archived":["a"]}
    attempt={"members":[],"contributions":{},"candidate":[0.],"assessment":{"verified":False,"utility":0.},"usage":usage}
    r={"episode":"e","payload":p,"impulse":impulse(p,"histogram"),"oracle_id":"archive189",
        "members":[],"updates":[],"shot_ids":[],"residency":state,"verified":False,"released":None,
        "utility":0.,"core_calls":0,"oracle_calls":1,
        "serial_causal":{"contract":FOUR_POLICY,"budget":per,"planned":usage,"actual":usage,
            "initial_heads_sha256":"pin","attempts":[attempt]}}
    case={"payload":p,"oracle":lambda _: (False,0.)}
    opts={"excluded":["a"],"owner":"a","graph":"g","state":state,"oracle_id":"archive189","per":per,"head_pin":"pin"}
    assert _actual_record(r,"sha",case,"archived",**opts)[0]["correct"]
    with pytest.raises(ContractError,match="independent assessment"):
        _actual_record(r,"sha",{**case,"oracle":lambda _: (False,-1.)},"archived",**opts)
    with pytest.raises(ContractError,match="frozen receipt"):
        _actual_record(r,"sha",case,"archived",**{**opts,"head_pin":"other"})
    with pytest.raises(ContractError,match="archived arm"):
        _actual_record({**r,"selection_exclusions":["a"]},"sha",case,"archived",**opts)
    with pytest.raises(ContractError,match="frozen receipt"):
        _actual_record({**r,"members":["a"]},"sha",case,"archived",**opts)


def test_same_store_is_not_independent():
    h=Cooperation()
    try:
        with pytest.raises(ContractError,match="distinct hosts"):
            read_reactivation_evidence(h,h,h,h,h,"s","a"*64,[],checkpoint_sha256="b"*64,
                dataset_sha256="c"*64,selection_cases=[],evidence_oracle_id="selection187",
                oracle_id="reactivation191",verifier_sha256="d"*64)
    finally:h.close()
