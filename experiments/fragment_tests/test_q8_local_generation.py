"""Q8 opt-in local birth requests: actual experience, neutral child, stale refusal."""
import pytest
import torch
from transformers import Qwen3Config,Qwen3ForCausalLM
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore,extract,_hash
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.q8_reproduction import Q8FullExpertCore,stage_q8_expert,choose_q8_parent
from vibeweights.blind_fragment import BlindFragmentCore,stage_blind
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.fragment_multiport import pack_ports
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.native_buffer_budget import exact_test_budget
from vibeweights.factory import digest

def test_q8_local_generation(tmp_path):
    src=tmp_path/"source";src.mkdir();torch.manual_seed(135001)
    model=Qwen3ForCausalLM(Qwen3Config(vocab_size=128,hidden_size=64,intermediate_size=128,num_hidden_layers=3,
        num_attention_heads=4,num_key_value_heads=2,head_dim=16,max_position_embeddings=128,
        tie_word_embeddings=True,use_sliding_window=False,attention_bias=False))
    model.save_pretrained(src,safe_serialization=True);(src/"LICENSE").write_text("Synthetic fixture.",encoding="utf-8")
    extract(src,tmp_path/"blocks",model_id="test/qwen3-synthetic",revision="0"*40,origin="SYNTHETIC",scales=[1,2])
    store=FragmentStore(tmp_path/"blocks",max_tokens=128)
    pins={i:(tmp_path/f"q8-{i}",stage_q8_block(store,i,tmp_path/f"q8-{i}")) for i in range(2)}
    pool=Q8NativePool(store,separator=1,materials=pins);plan=[[0,2]]
    stage_blind(pool,tmp_path/"parent",id="parent",count=3,plan=plan,seed=7)
    a=BlindFragmentCore(pool,tmp_path/"parent")
    for i in range(2):
        path=store.root/(store.manifest["blocks"][i]["sha256"]+".safetensors");path.rename(tmp_path/f"original-{i}")
    payload=pack_ports([[1,2],[3,4],[5,6]])
    db=Cooperation(tmp_path/"population.sqlite")
    try:
        p=SocialPopulation(db,[a],width=1,credit_policy="isolated-activation-v2",impulse_source_sha256="1"*64,
                           reference_abi="signed-binary-multiport-v1",experimental_policy="blind-fragment-v1")
        oracle=lambda v:(v==(1.,1.,1.),max(-1.,1.-sum(abs(x-1.) for x in v)/3))
        p.run("s","init",[1.],payload,oracle,oracle_id="test",all_active=True)
        from vibeweights.local_reproduction import plan_generation,stage_request,CONTRACT,CONTRACT_V2,Q8_MODE
        from vibeweights.social_selection import _source
        options=dict(after_episode="init",oracle_id="test",seed=138001,max_births=1)
        empty=plan_generation(p,"s",**options,full_q8=True)
        assert empty["contract"]==CONTRACT_V2 and empty["q8_eligible"]==["parent"] and empty["q8_experienced"]==[] and not empty["chosen"]
        for i in range(7):
            q=pack_ports([[i+10],[3,4],[5,6]])
            p.run("s",f"practice-{i}",[1.],q,oracle,oracle_id="test",all_active=True,learn=True)
        assert not plan_generation(p,"s",**options,full_q8=True)["chosen"]
        q=pack_ports([[17],[3,4],[5,6]])
        p.run("s","practice-7",[1.],q,oracle,oracle_id="test",all_active=True,learn=True)
        legacy=plan_generation(p,"s",**options)
        assert legacy["contract"]==CONTRACT and "q8_eligible" not in legacy and not legacy["chosen"]
        source=_source(p,"s");plan=plan_generation(p,"s",**options,full_q8=True)
        assert plan==plan_generation(p,"s",**options,full_q8=True)
        assert plan["q8_experienced"]==["parent"] and len(plan["chosen"])==1
        request=plan["requests"][0];rid=plan["chosen"][0]
        assert request["id"]==rid and request["mode"]==Q8_MODE and request["requester"]=="parent"
        import copy
        forged=copy.deepcopy(plan);forged["requests"][0]["seed"]+=1
        with pytest.raises(ContractError,match="stale or not chosen"):stage_request(p,forged,rid,tmp_path/"forged")
        assert not (tmp_path/"forged").exists()
        heads=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        staged=stage_request(p,plan,rid,tmp_path/"local-child")
        assert staged["status"]=="STAGED_EXPERIMENTAL" and _source(p,"s")==source
        proof=staged["manifest"]["parents"][0]["local_experience"]
        assert len(proof["sources"])==8 and proof["owner"]=="parent" and proof["after"]==plan["after"]
        c=Q8FullExpertCore(tmp_path/"local-child",evidence_store=db)
        assert c.m["parents"][0]["artifact_sha256"]==a.artifact_sha256
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall()==heads and len(p.cores)==1
        grown=p.extend("s",[c],expected_sha=_hash(p.spec))
        assert grown._head("s",c.id,"")[1]==0 and grown.identities["parent"]==a.artifact_sha256
        with pytest.raises(ContractError,match="stale or not chosen"):stage_request(grown,plan,rid,tmp_path/"stale")
        assert not (tmp_path/"stale").exists()
        # A fresh descendant has no experience and cannot immediately reproduce.
        tail_options=dict(after_episode="practice-7",oracle_id="test",seed=138001,max_births=1,full_q8=True)
        fresh=plan_generation(grown,"s",**tail_options)
        assert fresh["q8_experienced"]==[] and fresh["chosen"]==[]
        for i in range(8):
            q=pack_ports([[i+25],[3,4],[5,6]])
            grown.run("s",f"child-practice-{i}",[1.],q,oracle,oracle_id="test",all_active=True,learn=True)
        later=plan_generation(grown,"s",**tail_options)
        assert set(later["q8_experienced"])=={"parent",c.id} and len(later["chosen"])==1
        # The local request names exactly its own experienced parent (including a full descendant).
        assert {r["requester"] for r in later["requests"]}=={"parent",c.id}
    finally:db.close()
