"""Full copy as random generation mechanism, two rounds and material restart."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind
from vibeweights.full_expert_mutation import FullExpertCore
from vibeweights.social_learning import SocialPopulation
from vibeweights.fragment_multiport import pack_ports
from vibeweights.generation_cycle import advance_generation
from vibeweights.material_checkpoint import seal_material_checkpoint,restore_material_checkpoint,verify_material_checkpoint
from vibeweights.social_selection import _source
from test_qwen3_a0 import snapshot,build

def test_full_generation_material_checkpoint(snapshot,tmp_path):
    root=tmp_path/"fragments";build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    stage_blind(pool,tmp_path/"a",id="a",count=3,plan=[[0,1],[2,3]],seed=7)
    a=BlindFragmentCore(pool,tmp_path/"a")
    db=Cooperation(tmp_path/"cycle.sqlite");restored=None;control=None
    try:
        options=dict(width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
            reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        p=SocialPopulation(db,[a],**options)
        oracle=lambda v:(v==(1.,0.,0.),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,0.,0.)))/2))
        p.run("s","genesis",[1.],pack_ports([[1],[2],[3]]),oracle,oracle_id="test",all_active=True)
        for i in range(8):
            p.run("s",f"initial-{i}",[1.],pack_ports([[10+i],[2],[3]]),oracle,oracle_id="test",all_active=True)
        def practice(n):
            return [{"episode":f"g-{n}-{i}","impulse":[1.],"payload":pack_ports([[n*20+i],[2],[3]]),
                     "oracle":oracle,"oracle_id":"test","seed":i} for i in range(8)]
        held=[{"family":f"f{i//4}","impulse":[1.],"payload":pack_ports([[100+i],[2],[3]]),
               "oracle":oracle,"oracle_id":"held","seed":i} for i in range(8)]
        args=dict(oracle_id="test",recall=False,random_exploration=True,held=held)
        control=Cooperation();db.db.backup(control.db)
        z=SocialPopulation(control,[a],**options)
        z,rc=advance_generation(z,"s",after_episode="genesis",seed=19,practice=practice(1),output=tmp_path/"control",
                               max_births=0,**args)
        assert not rc["new_ids"] and rc["source_after"]["episode_count"]==17
        p,r1=advance_generation(p,"s",after_episode="genesis",seed=19,practice=practice(1),output=tmp_path/"round1",
                                 max_births=1,**args)
        assert r1["practice_sha256"]==rc["practice_sha256"]
        assert r1["attempts"][0]["mode"]=="random_full_weight" and len(r1["new_ids"])==1
        child_id=r1["new_ids"][0];child=p.cores[child_id]
        assert isinstance(child,FullExpertCore)
        state=_source(p,"s");value=child.contribute(held[0]["payload"])
        seal=seal_material_checkpoint(p,"s",tmp_path/"sealed",report=r1)
        assert seal["manifest"]["material"]=={child_id:child.artifact_sha256}
        assert seal["manifest"]["external_cores"]=={"a":a.artifact_sha256}
        restored,q=restore_material_checkpoint(tmp_path/"sealed",expected_sha256=seal["sha256"],
            runtime_db=tmp_path/"restored.sqlite",base_factory=lambda _: [BlindFragmentCore(pool,tmp_path/"a")])
        assert _source(q,"s")==state and q.cores[child_id].contribute(held[0]["payload"])==value
        q,r2=advance_generation(q,"s",after_episode=r1["next_after_episode"],seed=20,practice=practice(2),
                                 output=tmp_path/"round2",max_births=1,**args)
        assert r2["source"]==r1["source_after"] and r2["source_after"]["episode_count"]==25
        assert child_id in q.cores and len(r2["new_ids"])==1
        assert isinstance(q.cores[r2["new_ids"][0]],FullExpertCore)
        assert verify_material_checkpoint(tmp_path/"sealed",expected_sha256=seal["sha256"])==seal["manifest"]
        with pytest.raises(ContractError):verify_material_checkpoint(tmp_path/"sealed",expected_sha256="0"*64)
        # Snapshot still has only first-generation DB and weights.
        assert r1["source_after"]["episode_count"]==17
    finally:
        if restored:restored.close()
        if control:control.close()
        db.close()
