"""Real selection journal, stand-in native resources, exact shared budgets."""
import pytest
from vibeweights import native_resources as r,native_residency as trim
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import evaluate_selection,apply_selection
from vibeweights.qwen3_fragments import _hash

class Kernel:
    device="cpu"
    required_weight_bytes=128
    parameter_bytes_total=128
    def __init__(self):self.bytes=0;self.loads=0
    def parameter_bytes(self):return self.bytes
    def release_weights(self):self.bytes=0
    def load(self):
        if not self.bytes:self.bytes=128;self.loads+=1

class Loop(AffineSocialCore):
    def __init__(self,id,k):
        super().__init__(id,[[0.]],[0.]);self._kernel=k
    def assert_live(self):self._kernel.load()

class Pool:
    def __init__(self):
        class Config:num_hidden_layers=3
        class Store:
            device="cpu";config=Config()
            manifest={"embedding":{"parameters":10},"blocks":[{"parameters":20} for _ in range(3)]}
        self.store=Store();self.source_sha=_hash(self.store.manifest);self.bytes=0
    def weight_bytes(self):return self.bytes
    def ensure_plans(self,plans):
        blocks={i for plan in plans for a,b in plan for i in range(a,b)}
        self.bytes=(40+80*len(blocks)) if blocks else 0

class Q(AffineSocialCore):
    feature_width=3
    def __init__(self,id,pool,plan):
        super().__init__(id,[[0.]],[0.]);self.pool=pool;self.m={"plan":plan};self.bytes=0
    def adapter_bytes(self):return self.bytes
    def release_adapter(self):self.bytes=0
    def assert_live(self):self.bytes=16

def test_eager_budget_checks_shared_resources_and_preserves_journal(monkeypatch):
    from vibeweights import blind_residency
    for module in (r,trim):
        monkeypatch.setattr(module,"LoopedPortCore",Loop)
        monkeypatch.setattr(module,"BlindFragmentCore",Q)
    # Use actual heterogeneous trim, but stand-in Qwen pool trim report.
    monkeypatch.setattr(blind_residency,"BlindFragmentCore",Q)
    def pool_trim(self,plans):
        before=self.bytes;self.ensure_plans(plans)
        return {"before_bytes":before,"after_bytes":self.bytes}
    monkeypatch.setattr(Pool,"trim",pool_trim,raising=False)
    k=Kernel();pool=Pool()
    a=AffineSocialCore("a",[[0.]],[1.])
    b=Loop("b",k);c=Loop("c",k);d=Q("d",pool,[[0,2]]);e=Q("e",pool,[[1,3]])
    db=Cooperation()
    try:
        p=SocialPopulation(db,[a,b,c,d,e],width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1")
        oracle=lambda v:(v==(1.,),1.-abs(v[0]-1.))
        for i in range(12):p.run("s",f"train-{i}",[1.],[i],oracle,oracle_id="learn",all_active=True)
        plan=r.plan_native_resources(p,"s")
        # Qwen shared native 40 + 3*80, two adapters32, WSP shared128.
        assert plan["devices"]["cpu"]=={"required_bytes":440,"resident_bytes":0}
        with pytest.raises(ContractError,match="unmanaged"):r.prepare_native_resources(p,"s",budgets={"cpu":440})
        with pytest.raises(ContractError,match="exceeded"):r.prepare_native_resources(p,"s",budgets={"cpu":439},allow_unmanaged=True)
        assert k.loads==0 and pool.bytes==0 and d.bytes==0
        with pytest.raises(ContractError,match="exact device"):r.prepare_native_resources(p,"s",budgets={},allow_unmanaged=True)
        result=r.prepare_native_resources(p,"s",budgets={"cpu":440},allow_unmanaged=True)
        assert result["after"]["devices"]["cpu"]["resident_bytes"]==440 and k.loads==1
        assert result["before"]["source"]==result["after"]["source"]
        cases=[dict(family=f"f{i//4}",impulse=[1.],payload=[100+i],oracle=oracle,oracle_id="held",seed=i) for i in range(8)]
        report=evaluate_selection(p,"s","d",cases,dependencies_clear=True)
        assert report["proposed"]=="ARCHIVED"
        apply_selection(p,"s",report["id"],expected_revision=0)
        after=r.prepare_native_resources(p,"s",budgets={"cpu":344},allow_unmanaged=True)["after"]
        assert after["devices"]["cpu"]["resident_bytes"]==344 and d.bytes==0 and pool.bytes==200
        assert after["source"]["residency"]["archived"]==["d"]
    finally:db.close()
