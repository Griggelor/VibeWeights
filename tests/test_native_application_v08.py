import pytest
from vibeweights import native_application as app
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.native_buffer_budget import NAMES,exact_test_budget as buffer_budget
from vibeweights.native_work_budget import exact_test_budget as work_budget
from vibeweights.fragment_multiport import pack_ports

class Core(AffineSocialCore):
    def __init__(self):
        super().__init__("a",[[0.]*6]*3,[1.,0.,0.]);self.calls=0
    def named_buffer_requirements(self,payload):return {"device":"cpu","boundaries":[]}
    def contribute(self,payload):self.calls+=1;return super().contribute(payload)

def test_application_no_candidate_release_and_explicit_preparation(monkeypatch):
    core=Core();db=Cooperation();resident=[0];parts=[[1],[2],[3]];payload=pack_ports(parts);calls=[]
    def oracle(v):calls.append(v);return False,0.
    def plan(pop,session):
        return {"active_unmanaged":[],"devices":{"cpu":{"resident_bytes":resident[0],"required_bytes":128}}}
    def prepare(pop,session,*,budgets):resident[0]=128;return {"status":"PREPARED"}
    monkeypatch.setattr(app,"plan_native_resources",plan);monkeypatch.setattr(app,"prepare_native_resources",prepare)
    try:
        p=SocialPopulation(db,[core],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
                           reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        p.run("s","init",[1.],payload,oracle,oracle_id="held",all_active=True,learn=False)
        a=app.NativeApplication(p,"s",oracle=oracle,oracle_id="held",weight_budgets={"cpu":128},
                                work_budget=work_budget(p,payload,["a"]),buffer_budget=buffer_budget(p,payload,["a"]),diagnostic_all_active=True)
        before=(core.calls,len(calls))
        with pytest.raises(ContractError,match="preparation required"):a.run("e",[1.],parts)
        assert before==(core.calls,len(calls))
        assert a.prepare()["status"]=="PREPARED"
        r=a.run("e",[1.],parts)
        assert r["status"]=="UNVERIFIED" and r["output"] is None and "candidate" not in r
        before=(core.calls,len(calls))
        assert a.run("e",[1.],parts)=={**r,"historical":True}
        assert before==(core.calls,len(calls))
        with pytest.raises(ContractError):a.run("e",[1.],[[2],[2],[3]])
    finally:db.close()
