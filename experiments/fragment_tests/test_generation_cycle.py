"""Two bounded generations on tiny native fragments, no forced runtime members."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore,_hash
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.fragment_multiport import pack_ports
from vibeweights.generation_cycle import advance_generation
from test_qwen3_a0 import snapshot,build

def test_two_generation_driver(snapshot,tmp_path):
    root=tmp_path/"fragments";build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    stage_blind(pool,tmp_path/"a",id="a",count=3,plan=[[0,1],[2,3]],seed=7)
    a=BlindFragmentCore(pool,tmp_path/"a")
    anchor=AffineSocialCore("anchor",[[0.]*6]*3,[1.,0.,0.])
    db=Cooperation(tmp_path/"cycle.sqlite")
    try:
        p=SocialPopulation(db,[anchor,a],width=1,credit_policy="isolated-activation-v2",
            impulse_source_sha256="1"*64,reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        oracle=lambda v:(v==(1.,0.,0.),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,0.,0.)))/2))
        p.run("s","genesis",[1.],pack_ports([[1],[2],[3]]),oracle,oracle_id="test",all_active=True)
        for i in range(8):
            p.run("s",f"initial-{i}",[1.],pack_ports([[10+i],[2],[3]]),oracle,oracle_id="test",all_active=True)
        def practice(n):
            return [{"episode":f"g-{n}-{i}","impulse":[1.],"payload":pack_ports([[n*20+i],[2],[3]]),
                     "oracle":oracle,"oracle_id":"test","seed":i} for i in range(8)]
        held=[{"family":f"f{i//4}","impulse":[1.],"payload":pack_ports([[100+i],[2],[3]]),
               "oracle":oracle,"oracle_id":"held","seed":i} for i in range(8)]
        kwargs=dict(oracle_id="test",recall=False,random_exploration=True,random_mode="adapter",max_births=2,held=held)
        bad=practice(1);bad[0]["payload"]=held[0]["payload"]
        with pytest.raises(ContractError,match="practice overlap"):
            advance_generation(p,"s",after_episode="genesis",seed=19,practice=bad,output=tmp_path/"bad",**kwargs)
        assert not (tmp_path/"bad").exists()
        p,r1=advance_generation(p,"s",after_episode="genesis",seed=19,practice=practice(1),output=tmp_path/"round1",**kwargs)
        assert r1["status"]=="COMPLETED" and r1["source_after"]["episode_count"]==17
        assert any(x["mode"]=="random_adapter_weight" for x in r1["attempts"])
        assert 1<=len(r1["new_ids"])<=2 and r1["next_after_episode"]=="initial-7"
        p,r2=advance_generation(p,"s",after_episode=r1["next_after_episode"],seed=20,practice=practice(2),
                                output=tmp_path/"round2",**kwargs)
        assert r2["source"]==r1["source_after"] and r2["source_after"]["episode_count"]==25
        assert r2["next_after_episode"]=="g-1-7" and set(r1["new_ids"]).issubset(p.cores)
        assert not r1["residency_applied"] and not r2["residency_applied"]
        assert p.identities["a"]==a.artifact_sha256
        assert all((tmp_path/f"round{i}"/"report.json").is_file() for i in (1,2))
    finally:db.close()
