"""No reproduction based on central scores, stale state, or insufficient experience."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.local_reproduction import plan_generation,stage_request

def test_local_plan_empty_and_stale(tmp_path):
    db=Cooperation(tmp_path/"local.sqlite")
    try:
        a=AffineSocialCore("a",[[0.]*6]*3,[1.,0.,0.])
        p=SocialPopulation(db,[a],width=1,credit_policy="isolated-activation-v2",
            impulse_source_sha256="1"*64,reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        oracle=lambda v:(v==(1.,0.,0.),1. if v==(1.,0.,0.) else 0.)
        p.run("s","boundary",[1.],pack_ports([[1],[2],[3]]),oracle,oracle_id="test",all_active=True)
        args=dict(after_episode="boundary",oracle_id="test",seed=9)
        plan=plan_generation(p,"s",**args)
        assert plan["requests"]==plan["chosen"]==[]
        assert plan==plan_generation(p,"s",**args)
        with pytest.raises(ContractError,match="not chosen"):
            stage_request(p,plan,"g-forged",tmp_path/"forged")
        assert not (tmp_path/"forged").exists()
        with pytest.raises(ContractError,match="contract"):
            plan_generation(p,"s",**args,max_births=4)
        p.run("s","next",[1.],pack_ports([[4],[2],[3]]),oracle,oracle_id="test",all_active=True)
        assert plan_generation(p,"s",**args)["source"]!=plan["source"]
        with pytest.raises(ContractError,match="stale"):
            stage_request(p,plan,"g-forged",tmp_path/"stale")
        assert not (tmp_path/"stale").exists()
    finally:db.close()
