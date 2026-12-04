import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial import subsets,credit,normalize_budget,BUDGET,METRICS,SerialPeer
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.coalition import Cooperation


def test_serial_subsets_deduplicate_membership_not_output():
    assert subsets({"b","a"})==((),("a",),("b",),("a","b"))
    assert subsets({"a"})==((),("a",))
    assert subsets(set())==((),)
    with pytest.raises(ContractError):subsets(("a","a"))


def test_serial_causal_credit_distinguishes_independent_competence():
    yes={"verified":True,"utility":1.}
    no={"verified":False,"utility":0.}
    m,p,i=credit(yes,{"a":no,"b":no},no,{"a":no,"b":no})
    assert m==p=={"a":1.,"b":1.} and i=={"a":False,"b":False}
    assert credit(no,{"a":yes,"b":no},no,{"a":no,"b":yes})[1]=={"a":-1.,"b":0.}
    assert credit(yes,{"a":yes},no,{"a":yes})[1]=={"a":0.}


def test_serial_budget_and_opt_in_boundary():
    cap={"contract":BUDGET,**dict.fromkeys(METRICS,0)}
    assert normalize_budget(cap)==cap
    with pytest.raises(ContractError):normalize_budget({**cap,"events":True})
    with pytest.raises(ContractError):normalize_budget(None)
    db=Cooperation()
    try:
        core=AffineSocialCore("a",[[1.]],[0.])
        pop=SocialPopulation(db,[core],width=1)
        with pytest.raises(ContractError):pop.run("s","e",[1.],[1.],lambda _: (True,1.),oracle_id="o",serial_budget=cap)
        with pytest.raises(ContractError):SocialPopulation(db,[core],width=1,credit_policy="serial-causal-v1")
        r=pop.run("s","e",[1.],[1.],lambda v:(v==(1.,),float(v==(1.,))),oracle_id="o",all_active=True)
        assert r["verified"] and "serial_causal" not in r and "serial_budget" not in pop.spec
    finally:db.close()
