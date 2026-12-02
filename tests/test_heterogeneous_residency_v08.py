"""Shared-kernel release policy uses a real persisted selection journal.

Small affine stand-ins for native weight owners; separate actual native
smokes verify byte release, exact source restore and numerical parity.
"""
from vibeweights import native_residency as r
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import evaluate_selection,ARCHIVED


class Kernel:
    device="cpu"
    def __init__(self):self.bytes=128;self.releases=0
    def parameter_bytes(self):return self.bytes
    def resident_weight_bytes(self):return self.bytes
    def release_weights(self):self.bytes=0;self.releases+=1


class Loop(AffineSocialCore):
    def __init__(self,name,k):
        super().__init__(name,[[0.]],[0.]);self._kernel=k


class Olm(AffineSocialCore):
    def __init__(self,name,k):
        super().__init__(name,[[0.]],[0.]);self._kernel=k;self.bytes=16
    def adapter_bytes(self):return self.bytes
    def release_adapter(self):self.bytes=0


def test_shared_release_follows_independent_selection(monkeypatch):
    monkeypatch.setattr(r,"LoopedPortCore",Loop)
    monkeypatch.setattr(r,"OlmicroPortCore",Olm)
    w=Kernel();o=Kernel()
    a=AffineSocialCore("a",[[0.]],[1.])
    b=Loop("b",w);c=Loop("c",w);d=Olm("d",o);e=Olm("e",o)
    db=Cooperation()
    try:
        p=SocialPopulation(db,[a,b,c,d,e],width=1,credit_policy="isolated-activation-v2",self_credit_policy="directional-v1")
        oracle=lambda v:(v==(1.,),1.-abs(v[0]-1.))
        for i in range(12):p.run("s",f"train-{i}",[1.],[i],oracle,oracle_id="learn",all_active=True)
        def archive(owner,revision):
            cases=[dict(family=f"f{i//4}",impulse=[1.],payload=[100+revision*10+i],
                        oracle=oracle,oracle_id="held",seed=i) for i in range(8)]
            report=evaluate_selection(p,"s",owner,cases,dependencies_clear=True)
            assert report["proposed"]==ARCHIVED
            return r.apply_and_trim_heterogeneous(p,"s",report["id"],expected_revision=revision)["residency"]
        first=r.trim_heterogeneous_residency(p,"s")
        assert first["before_bytes"]==first["after_bytes"]==288 and first["unmanaged"]==["a"]
        b1=archive("b",0)
        assert b1["state"]["archived"]==["b"] and w.bytes==128
        c1=archive("c",1)
        assert c1["state"]["archived"]==["b","c"] and w.bytes==0
        d1=archive("d",2)
        assert d.bytes==0 and e.bytes==16 and o.bytes==128
        last=archive("e",3)
        assert last["after_bytes"]==0 and last["state"]["archived"]==["b","c","d","e"]
        assert r.trim_heterogeneous_residency(p,"s")["after_bytes"]==0
        assert p.spec["cores"]["b"]==b.artifact_sha256
    finally:db.close()
