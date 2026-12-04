import sqlite3
import pytest
import torch

from vibeweights.abi import ContractError
from vibeweights.serial_workspace import SerialWorkspace,WorkspaceLimits,install_journal,persist,read_receipt

OWNERS={"a":"1"*64,"b":"2"*64,"c":"3"*64}


def make(*,episode="ep",eligible=("a","b","c"),limits=WorkspaceLimits()):
    return SerialWorkspace(session="s",episode=episode,attempt="full",population_sha256="4"*64,
        payload_sha256="5"*64,owners=OWNERS,eligible=eligible,limits=limits)


def offer(who,w,value,revision=1,validity="VALID",space="typed"):
    return w.publish(who,port="p",space=space,revision=revision,width=2,validity=validity,value=value)


def test_separate_owners_explicit_consent_choice_and_one_use():
    w=make()
    need=w.request("c",port="p",space="typed",revision=1,width=2)
    a=offer("a",w,torch.tensor([1.,0.]))
    original=torch.tensor([0.,1.])
    b=offer("b",w,original)
    original.zero_()
    assert w.compatible_requests("a",a)==w.compatible_requests("b",b)==(need,)
    assert w.granted_offer("c",need) is None
    with pytest.raises(ContractError):w.consume("c",b,need)
    with pytest.raises(ContractError):w.grant("a",b,need)
    # The caller selects b; the workspace does not choose a by owner ordering.
    w.grant("b",b,need)
    assert w.granted_offer("c",need)==b
    with pytest.raises(ContractError):w.grant("a",a,need)
    with pytest.raises(ContractError):w.consume("a",b,need)
    assert w.consume("c",b,need).tolist()==[0.,1.]
    with pytest.raises(ContractError):w.consume("c",b,need)
    receipt=w.finish()
    assert receipt["consumed"]==[b] and receipt["unconsumed"]==[a]
    assert receipt["unfulfilled"]==[] and receipt["published_bytes"]==receipt["peak_resident_bytes"]==16
    assert receipt["resident_bytes"]==0 and len(receipt["events"])==5
    receipt["events"].clear()
    assert len(w.finish()["events"])==5
    with pytest.raises(ContractError):w.requests("a")


def test_revision_validity_caps_and_cross_scope_are_fail_closed():
    w=make(limits=WorkspaceLimits(offers=3,requests=3,events=8,width=2,published_bytes=8))
    need=w.request("c",port="p",space="typed",revision=2,width=2)
    invalid=offer("a",w,None,revision=1,validity="UNKNOWN")
    assert w.compatible_requests("a",invalid)==()
    with pytest.raises(ContractError):offer("a",w,torch.ones(2),revision=1)
    with pytest.raises(ContractError):offer("a",w,torch.ones(2,dtype=torch.float64),revision=2)
    good=offer("a",w,torch.ones(2),revision=2)
    with pytest.raises(ContractError,match="byte budget"):offer("b",w,torch.ones(2))
    other=make(episode="other")
    foreign=other.request("c",port="p",space="typed",revision=2,width=2)
    with pytest.raises(ContractError):w.grant("a",good,foreign)
    with pytest.raises(ContractError):w.grant("a",invalid,need)
    w.grant("a",good,need)
    assert w.consume("c",good,need).tolist()==[1.,1.]
    receipt=w.finish()
    assert receipt["published_bytes"]==8 and len(receipt["events"])==5
    excluded=make(eligible=("a",))
    with pytest.raises(ContractError):excluded.request("c",port="p",space="typed",revision=1,width=2)
    assert excluded.finish()["events"]==[]


def test_receipt_requires_caller_transaction_and_durable_pin(tmp_path):
    p=tmp_path/"db.sqlite"
    db=sqlite3.connect(p);install_journal(db)
    w=make(eligible=("a",))
    offer("a",w,torch.zeros(2));w.finish()
    with pytest.raises(ContractError):persist(db,w)
    db.execute("BEGIN IMMEDIATE");sha=persist(db,w);db.rollback()
    with pytest.raises(ContractError):read_receipt(db,w.scope,expected_sha256=sha)
    db.execute("BEGIN IMMEDIATE")
    assert persist(db,w)==persist(db,w)==sha
    db.commit();db.close()
    db=sqlite3.connect(p)
    assert read_receipt(db,w.scope,expected_sha256=sha)==w.finish()
    with pytest.raises(ContractError):read_receipt(db,w.scope,expected_sha256="9"*64)
    db.execute("UPDATE serial_workspace_receipts_v1 SET receipt='{}' WHERE scope=?",(w.scope,));db.commit()
    with pytest.raises(ContractError):read_receipt(db,w.scope,expected_sha256=sha)
    db.close()
