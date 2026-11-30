"""Complete material expert: clone, all-weight mutation, admission, second generation."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore,_hash
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind,spawn_variant
from vibeweights.full_expert_mutation import FullExpertCore,stage_full_expert,mutate_tensor
from vibeweights.social_learning import SocialPopulation
from vibeweights.fragment_multiport import pack_ports
from vibeweights.blind_residency import trim_blind_residency
from test_qwen3_a0 import snapshot,build

def test_full_expert_mutation(snapshot,tmp_path):
    root=tmp_path/"fragments";build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    plan=[[0,2],[2,4]]
    stage_blind(pool,tmp_path/"a",id="a",count=3,plan=plan,seed=7)
    a=BlindFragmentCore(pool,tmp_path/"a")
    db=Cooperation(tmp_path/"full.sqlite")
    try:
        options=dict(width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        p=SocialPopulation(db,[a],**options)
        oracle=lambda v:(v==(1.,0.,0.),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,0.,0.)))/2))
        payload=pack_ports([[1],[2],[3]])
        p.run("s","genesis",[1.],payload,oracle,oracle_id="test",all_active=True)
        old=a.contribute(payload);original={k:v.clone() for k,v in a.t.items()}
        clone=stage_full_expert(p,"s",tmp_path/"clone",id="clone",seed=19,rate=0.)
        mutated=stage_full_expert(p,"s",tmp_path/"mutant",id="mutant",seed=19)
        c=FullExpertCore(tmp_path/"clone",evidence_store=db);m=FullExpertCore(tmp_path/"mutant",evidence_store=db)
        assert c.m["plan"]==m.m["plan"]==plan
        assert c.contribute(payload)==a.contribute(payload)==old
        assert torch.equal(c.pool.features(plan,payload,3),pool.features(plan,payload,3))
        assert not torch.equal(m.pool.features(plan,payload,3),pool.features(plan,payload,3))
        assert all(v["relative_delta"]==pytest.approx(.05,abs=1e-6) for v in mutated["metrics"].values())
        assert mutated["metrics"]["adapter/b"]["changed"]==3
        assert set(clone["metrics"])==set(mutated["metrics"])
        assert all(torch.equal(a.t[k],v) for k,v in original.items())
        assert c.pool.embedding.data_ptr()!=pool.embedding.data_ptr()
        assert m.pool.embedding.data_ptr()!=pool.embedding.data_ptr()
        for i in range(4):
            assert c.pool.blocks[i] is not pool.blocks[i] and m.pool.blocks[i] is not pool.blocks[i]
            assert all(x.data_ptr()!=y.data_ptr() for x,y in zip(m.pool.blocks[i].parameters(),pool.blocks[i].parameters()))
        before=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        p=p.extend("s",[m],expected_sha=_hash(p.spec))
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall()==before
        p.run("s","next",[1.],pack_ports([[4],[2],[3]]),oracle,oracle_id="test",all_active=True)
        from vibeweights.full_expert_mutation import choose_full_parent
        seed=next(s for s in range(100) if choose_full_parent(p,"s",seed=s)=="mutant")
        child=stage_full_expert(p,"s",tmp_path/"grandchild",id="grandchild",seed=seed)
        assert child["parents"][0]["artifact_sha256"]==m.artifact_sha256
        g=FullExpertCore(tmp_path/"grandchild",evidence_store=db)
        p=p.extend("s",[g],expected_sha=_hash(p.spec))
        assert p.identities["a"]==a.artifact_sha256
        with pytest.raises(ContractError,match="full material"):
            spawn_variant(db,"s",[m],tmp_path/"invalid",id="invalid",seed=1)
        # Native files are retained across release and exact reload.
        expected=m.contribute(payload);m.pool.trim([]);m.release_adapter()
        assert m.pool.weight_bytes()==m.adapter_bytes()==0
        assert m.contribute(payload)==expected
        assert FullExpertCore(tmp_path/"mutant",evidence_store=db).contribute(payload)==expected
        trim_blind_residency(p,"s")
        # Material file corruption fails at independent reconstruction.
        entry=m.pool.store.manifest["embedding"]
        file=m.root/(entry["sha256"]+".safetensors")
        with file.open("r+b") as f:f.seek(-1,2);v=f.read(1);f.seek(-1,2);f.write(bytes([v[0]^1]))
        with pytest.raises(ContractError,match="file integrity"):
            FullExpertCore(tmp_path/"mutant",evidence_store=db)
    finally:db.close()

def test_full_tensor_zero_and_clone():
    x=torch.zeros(13)
    y,r=mutate_tensor(x,seed=3,rate=.05,zero_scale=.2)
    assert r["relative_delta"]==pytest.approx(.05,abs=1e-6) and r["changed"]==13
    z,r=mutate_tensor(x,seed=3,rate=0.,zero_scale=.2)
    assert torch.equal(z,x) and z.data_ptr()!=x.data_ptr()
