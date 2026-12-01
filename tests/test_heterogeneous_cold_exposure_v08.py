"""Production scheduler integration with small stand-ins for native providers.

Actual native numerical parity is covered by the separate native workflows.
These tests exercise the real episode/revision/credit/shot path without downloading weights.
"""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation, AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.cold_exposure import HETEROGENEOUS_POLICY, POLICY
from vibeweights import blind_fragment, looped_wsp_social, olmicro_social


@pytest.fixture
def population(tmp_path, monkeypatch):
    class NativeStandIn(AffineSocialCore):
        def assert_admission(self, cooperation, session, count):
            # Test double implements the same admission boundary, without
            # pretending to verify real native material.
            assert isinstance(cooperation, Cooperation)
            assert session == "s" and count == self.output_width == 3
    class Blind(NativeStandIn): pass
    class WSP(NativeStandIn): pass
    class Olmicro(NativeStandIn): pass
    monkeypatch.setattr(blind_fragment, "BlindFragmentCore", Blind)
    monkeypatch.setattr(looped_wsp_social, "LoopedPortCore", WSP)
    monkeypatch.setattr(olmicro_social, "OlmicroPortCore", Olmicro)
    def core(cls, name):
        return cls(name, [[0.]*6]*3, [0.,0.,0.])
    db=Cooperation(tmp_path/"social.sqlite")
    p=SocialPopulation(db,[core(Blind,"q"),core(WSP,"w"),core(Olmicro,"o"),
                           core(AffineSocialCore,"anchor")],
        width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1",
        impulse_source_sha256="1"*64,reference_abi="signed-binary-multiport-v1",
        experimental_policy="blind-fragment-v1")
    try:
        yield p
    finally:
        db.close()


def run(p, episode, token, **kw):
    return p.run("s",episode,[1.],pack_ports([[token],[2],[3]]),
        lambda v:(False,0.),oracle_id="test",seed=7,**kw)


def test_policy_is_versioned_and_native_families_share_existing_slot(population):
    p=population
    legacy=run(p,"legacy",1,shots=1,cold_shots=True,member_budget=1)
    assert legacy["cold_shots"]["policy"]==POLICY
    assert [r["owner"] for r in legacy["cold_shots"]["requests"]]==["q"]
    assert legacy["shot_ids"]==["q"]
    new=run(p,"new",2,shots=1,cold_shots=HETEROGENEOUS_POLICY,member_budget=1)
    rec=new["cold_shots"]
    assert rec["policy"]==HETEROGENEOUS_POLICY
    assert rec["requests"]==[{"owner":"o","distinct_evaluations":0},
        {"owner":"q","distinct_evaluations":1},{"owner":"w","distinct_evaluations":0}]
    assert new["shot_ids"]==[rec["selected"]]
    assert new["core_calls"]==1 and new["self_activated"]==[]
    assert run(p,"legacy",1,shots=1,cold_shots=True,member_budget=1)["historical"]
    assert run(p,"new",2,shots=1,cold_shots=HETEROGENEOUS_POLICY,member_budget=1)["historical"]
    with pytest.raises(ContractError,match="episode identity"):
        run(p,"new",2,shots=1,cold_shots=True,member_budget=1)
    with pytest.raises(ContractError,match="cold shot policy"):
        run(p,"bad",3,shots=1,cold_shots="unknown")
    with pytest.raises(ContractError,match="cold shot policy"):
        run(p,"frozen",3,shots=1,cold_shots=HETEROGENEOUS_POLICY,learn=False)
    with pytest.raises(ContractError,match="cold shot policy"):
        run(p,"all",3,all_active=True,cold_shots=HETEROGENEOUS_POLICY)
    no=run(p,"none",3,cold_shots=HETEROGENEOUS_POLICY)
    assert no["core_calls"]==0 and no["cold_shots"]["slots"]==0


def test_distinct_exposure_saturates_for_all_three_families(population):
    p=population
    counts={k:0 for k in ("o","q","w")}
    first=run(p,"first",100,shots=1,cold_shots=HETEROGENEOUS_POLICY,member_budget=1)
    owner=first["cold_shots"]["selected"]
    counts[owner]+=1
    duplicate=run(p,"duplicate",100,shots=1,cold_shots=HETEROGENEOUS_POLICY,member_budget=1)
    assert owner not in {r["owner"] for r in duplicate["cold_shots"]["requests"]}
    counts[duplicate["cold_shots"]["selected"]]+=1
    for i in range(94):
        r=run(p,f"new-{i}",101+i,shots=1,cold_shots=HETEROGENEOUS_POLICY,member_budget=1)
        selected=r["cold_shots"]["selected"]
        assert selected in counts and counts[selected]<32
        counts[selected]+=1
        assert r["core_calls"]==1
    assert counts=={"o":32,"q":32,"w":32}
    final=run(p,"mature",300,shots=1,cold_shots=HETEROGENEOUS_POLICY,member_budget=1)
    assert final["cold_shots"]["requests"]==[] and final["cold_shots"]["selected"] is None
    assert final["core_calls"]==1
