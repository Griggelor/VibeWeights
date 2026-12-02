"""Verify the opt-in guard never changes coalition selection or legacy receipts."""
import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.native_work_budget import exact_test_budget,normalize
from vibeweights.social_selection import _source

class Counted(AffineSocialCore):
    def __init__(self,id,bias,source,recurrent=0):
        super().__init__(id,[[0.]],[bias]);self.calls=0;self.source=source;self.recurrent=recurrent
    def logical_workload(self,payload):
        return {"source":self.source,"segments":[3],"blocks":2,"recurrent_blocks":self.recurrent,"readout_macs":1}
    def contribute(self,payload):
        self.calls+=1
        return super().contribute(payload)

def test_budgeted_episode_all_or_nothing_and_historical_replay():
    a=Counted("a",1.,"a"*64,1);b=Counted("b",0.,"b"*64)
    db=Cooperation();oracle_calls=[]
    def oracle(v):
        oracle_calls.append(v);return v==(1.,),1.-abs(v[0]-1.)
    try:
        p=SocialPopulation(db,[a,b],width=1,credit_policy="isolated-activation-v2")
        budget=exact_test_budget(p,[1.],["a","b"])
        opts=dict(oracle_id="test",all_active=True)
        with pytest.raises(ContractError,match="bound population"):
            p.run("s","genesis",[1.],[1.],oracle,native_work_budget=budget,**opts)
        assert a.calls==b.calls==0 and not oracle_calls
        legacy=p.run("s","genesis",[1.],[1.],oracle,**opts)
        assert "native_work_budget" not in legacy
        before=_source(p,"s");calls=(a.calls,b.calls,len(oracle_calls))
        for key,source in (("readout_macs",None),("core_calls",None),("recurrent_token_visits","a"*64),("causal_pair_block_visits","b"*64)):
            cap=copy.deepcopy(budget)
            (cap if source is None else cap["native"][source])[key]-=1
            with pytest.raises(ContractError,match="budget exceeded"):
                p.run("s","guarded",[1.],[1.],oracle,native_work_budget=cap,**opts)
            assert _source(p,"s")==before and (a.calls,b.calls,len(oracle_calls))==calls
        cap=copy.deepcopy(budget);del cap["native"]["a"*64]
        with pytest.raises(ContractError,match="missing source"):
            p.run("s","guarded",[1.],[1.],oracle,native_work_budget=cap,**opts)
        assert _source(p,"s")==before and (a.calls,b.calls,len(oracle_calls))==calls
        r=p.run("s","guarded",[1.],[1.],oracle,native_work_budget=budget,**opts)
        assert r["members"]==legacy["members"] and r["candidate"]==legacy["candidate"]
        assert r["native_work_budget"]["owners"]==["a","b"] and r["verified"]
        calls=(a.calls,b.calls,len(oracle_calls))
        assert p.run("s","guarded",[1.],[1.],oracle,native_work_budget=budget,**opts)["historical"]
        assert (a.calls,b.calls,len(oracle_calls))==calls
        with pytest.raises(ContractError,match="identity/integrity"):
            p.run("s","guarded",[1.],[1.],oracle,**opts)
    finally:db.close()

def test_shadow_probe_included_before_any_forward():
    a=Counted("a",1.,"a"*64);b=Counted("b",0.,"b"*64)
    db=Cooperation()
    try:
        p=SocialPopulation(db,[a,b],width=1,credit_policy="isolated-activation-v2")
        oracle=lambda v:(v==(1.,),1.-abs(v[0]-1.))
        # Neither starts active. Bind without any shot.
        p.run("s","init",[1.],[1.],oracle,oracle_id="test",learn=False)
        zero=exact_test_budget(p,[1.],[])
        with pytest.raises(ContractError,match="core calls"):
            p.run("s","probe",[1.],[1.],oracle,oracle_id="test",local_probe=True,native_work_budget=zero)
        assert a.calls==b.calls==0
        both=exact_test_budget(p,[1.],["a","b"])
        r=p.run("s","probe",[1.],[1.],oracle,oracle_id="test",local_probe=True,native_work_budget=both)
        assert len(r["native_work_budget"]["owners"])==1
        assert r["native_work_budget"]["owners"]==[r["local_probe"]["owner"]]
        assert a.calls+b.calls==1
    finally:db.close()

def test_unknown_provider_and_malformed_limits_reject():
    class Unknown(Counted):logical_workload=None
    a=Unknown("a",1.,"a"*64)
    db=Cooperation()
    try:
        p=SocialPopulation(db,[a],width=1)
        oracle=lambda v:(True,1.)
        p.run("s","init",[1.],[1.],oracle,oracle_id="test",all_active=True)
        cap={"contract":"native-work-budget-v1","core_calls":1,"readout_macs":1,"native":{}}
        before=_source(p,"s")
        with pytest.raises(ContractError,match="unknown providers"):
            p.run("s","guarded",[1.],[1.],oracle,oracle_id="test",all_active=True,native_work_budget=cap)
        assert a.calls==1 and _source(p,"s")==before
        with pytest.raises(ContractError):normalize({**cap,"core_calls":True})
    finally:db.close()
