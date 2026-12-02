import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import _source
from vibeweights.native_buffer_budget import exact_test_budget,require_bytes,execution_scope

class Counted(AffineSocialCore):
    def __init__(self,id,size):
        super().__init__(id,[[0.]],[0.]);self.size=size;self.calls=0;self.mismatch=False
    def named_buffer_requirements(self,payload):
        return {"device":"cpu","boundaries":[["Qwen explicit mask buffers",self.size]]}
    def contribute(self,payload):
        self.calls+=1
        require_bytes("Qwen explicit mask buffers",self.size+int(self.mismatch),None)
        return super().contribute(payload)

def test_episode_budget_refusal_then_exact_execution():
    a,b=Counted("a",24),Counted("b",54)
    db=Cooperation();oracles=[]
    def oracle(v):oracles.append(v);return True,1.
    try:
        p=SocialPopulation(db,[a,b],width=1)
        p.run("s","init",[1.],[1.],oracle,oracle_id="test",all_active=True,learn=False)
        before=_source(p,"s");calls=(a.calls,b.calls,len(oracles))
        budget=exact_test_budget(p,[1.],["a","b"])
        assert budget["devices"]["cpu"]["Qwen explicit mask buffers"]==54
        low=copy.deepcopy(budget);low["devices"]["cpu"]["Qwen explicit mask buffers"]=53
        opts=dict(oracle_id="test",all_active=True,learn=False)
        with pytest.raises(ContractError,match="budget exceeded"):
            p.run("s","after",[1.],[1.],oracle,native_buffer_budget=low,**opts)
        assert _source(p,"s")==before and (a.calls,b.calls,len(oracles))==calls
        a.mismatch=True
        with pytest.raises(ContractError,match="planned/actual"):
            p.run("s","after",[1.],[1.],oracle,native_buffer_budget=budget,**opts)
        assert _source(p,"s")==before and len(oracles)==calls[2] and b.calls==calls[1]
        a.mismatch=False
        r=p.run("s","after",[1.],[1.],oracle,native_buffer_budget=budget,**opts)
        assert r["native_buffer_budget"]["owners"]==["a","b"]
        calls=(a.calls,b.calls,len(oracles))
        assert p.run("s","after",[1.],[1.],oracle,native_buffer_budget=budget,**opts)["historical"]
        assert (a.calls,b.calls,len(oracles))==calls
    finally:db.close()

def test_scope_missing_and_extra_boundaries_and_reset():
    with pytest.raises(ContractError,match="missing allocation"):
        with execution_scope([["LoopedWSP K/V cache",32]]):pass
    with pytest.raises(ContractError,match="planned/actual"):
        with execution_scope([]):require_bytes("LoopedWSP K/V cache",32,None)
    require_bytes("LoopedWSP K/V cache",32,None)
    with execution_scope([["LoopedWSP K/V cache",32]]):require_bytes("LoopedWSP K/V cache",32,None)
