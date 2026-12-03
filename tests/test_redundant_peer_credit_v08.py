import pytest
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.abi import ContractError

@pytest.mark.parametrize("policy,reward",[("legacy-v1",None),("verified-redundant-neutral-v1",0.),("verified-redundant-cost-v1",-1.)])
def test_exact_redundancy_is_invitation_not_self_credit(tmp_path,policy,reward):
    db=Cooperation(tmp_path/"p.db")
    try:
        # x=0: both necessary; x=1: b contributes zero.
        a=AffineSocialCore("a",[[0.],[0.]],[1.,0.])
        b=AffineSocialCore("b",[[0.],[-1.]],[0.,1.])
        pop=SocialPopulation(db,[a,b],width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1")
        def run(ep,x,learn=True):
            target=(1.,1.-x)
            return pop.run("s",ep,[1.],[x],lambda v:(v==target,sum(t==z and t!=0 for t,z in zip(target,v))/2),
                           oracle_id="test",all_active=True,recall=False,learn=learn,peer_credit_policy=policy)
        first=run("needed",0.)
        assert {u["reward"] for u in first["updates"] if u["peer"]}=={1.}
        r=run("redundant",1.)
        assert r["verified"] and r["without"]["b"]["verified"] and r["marginal"]["b"]==0.
        assert {u["owner"]:u["reward"] for u in r["updates"] if not u["peer"]}=={"a":1.,"b":0.}
        assert [(u["owner"],u["peer"],u["reward"]) for u in r["updates"] if u["peer"]]==([] if reward is None else [("a","b",reward)])
        assert run("redundant",1.)["historical"]
        with pytest.raises(ContractError):pop.run("s","redundant",[1.],[1.],lambda v:(True,1.),oracle_id="test",all_active=True,recall=False,peer_credit_policy="counterfactual-shot-v1")
    finally:db.close()

def test_no_neutral_credit_for_different_verified_output(tmp_path):
    db=Cooperation(tmp_path/"p.db")
    try:
        a=AffineSocialCore("a",[[0.]],[1.]);b=AffineSocialCore("b",[[0.]],[1.])
        pop=SocialPopulation(db,[a,b],width=1,credit_policy="isolated-activation-v2")
        r=pop.run("s","e",[1.],[0.],lambda v:(v[0]>=1.,1. if v[0]>=1. else 0.),oracle_id="test",
                  all_active=True,recall=False,peer_credit_policy="verified-redundant-cost-v1")
        assert r["verified"] and not any(u["peer"] for u in r["updates"])
    finally:db.close()
