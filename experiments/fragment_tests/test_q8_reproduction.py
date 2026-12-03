"""Real tiny Qwen architecture, independent complete Q8 material and lineage."""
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

def test_full_q8_descendants(tmp_path):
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
        old=a.contribute(payload);parent_features=pool.features(plan,payload,3).clone()
        original={i:digest(root/"block.safetensors") for i,(root,_) in pins.items()}
        c=stage_q8_expert(p,"s",tmp_path/"clone",id="clone",seed=19,rate=0.)
        m=stage_q8_expert(p,"s",tmp_path/"mutant",id="mutant",seed=19)
        c2=stage_q8_expert(p,"s",tmp_path/"repeat",id="repeat",seed=19)
        assert m["native_sha256"]==c2["native_sha256"] and m["metrics"]==c2["metrics"] and m["adapter_sha256"]==c2["adapter_sha256"]
        clone=Q8FullExpertCore(tmp_path/"clone",evidence_store=db);mut=Q8FullExpertCore(tmp_path/"mutant",evidence_store=db)
        assert clone.contribute(payload)==old and torch.equal(clone.pool.features(plan,payload,3),parent_features)
        assert not torch.equal(mut.pool.features(plan,payload,3),parent_features)
        assert set(c["metrics"])==set(m["metrics"]) and all(v["changed"]>0 for v in m["metrics"].values())
        assert all(v["quantization_error"]<=.025 for v in m["metrics"].values())
        assert all(v["relative_delta"]==0 for v in c["metrics"].values())
        for i in range(2):
            assert digest(tmp_path/"clone"/"q8"/str(i)/"block.safetensors")==original[i]
            assert all(x.data_ptr()!=y.data_ptr() for x,y in zip(pool.blocks[i].state_dict().values(),mut.pool.blocks[i].state_dict().values()))
        assert pool.embedding.data_ptr()!=mut.pool.embedding.data_ptr()
        assert a.contribute(payload)==old and all(digest(root/"block.safetensors")==original[i] for i,(root,_) in pins.items())
        before=db.db.execute("SELECT * FROM social_heads_v1").fetchall()
        p=p.extend("s",[mut],expected_sha=_hash(p.spec))
        assert db.db.execute("SELECT * FROM social_heads_v1").fetchall()==before
        cap=plan_native_resources(p,"s")["devices"]["cpu"]["required_bytes"]
        after=prepare_native_resources(p,"s",budgets={"cpu":cap})["after"]
        assert after["devices"]["cpu"]["resident_bytes"]==cap and len(after["groups"])==2
        p.run("s","next",[1.],payload,oracle,oracle_id="test",all_active=True,native_buffer_budget=exact_test_budget(p,payload,sorted(p.cores)))
        seed=next(s for s in range(100) if choose_q8_parent(p,"s",seed=s)=="mutant")
        g=stage_q8_expert(p,"s",tmp_path/"grandchild",id="grandchild",seed=seed)
        assert g["parents"][0]["artifact_sha256"]==mut.artifact_sha256
        child=Q8FullExpertCore(tmp_path/"grandchild",evidence_store=db)
        p=p.extend("s",[child],expected_sha=_hash(p.spec))
        assert p.identities["parent"]==a.artifact_sha256
        expected=mut.contribute(payload);mut.pool.trim([]);mut.release_adapter()
        assert mut.pool.weight_bytes()==mut.adapter_bytes()==0
        # Parent runtime files are inaccessible: child still reconstructs on own.
        for i,(root,_) in pins.items():root.rename(tmp_path/f"hidden-parent-{i}")
        restored=Q8FullExpertCore(tmp_path/"mutant",evidence_store=db)
        assert restored.contribute(payload)==expected
        with pytest.raises(ContractError,match="no FP32"):restored.pool.store.load_span(0,1)
        # Never overwrite an immutable material file still mapped by a live expert.
        # Corrupt an independent on-disk copy; also works with Windows mmap locks.
        import shutil
        corrupt=tmp_path/"corrupt";shutil.copytree(tmp_path/"mutant",corrupt)
        file=corrupt/"q8"/"0"/"block.safetensors"
        data=bytearray(file.read_bytes());data[-1]^=1;file.write_bytes(data)
        with pytest.raises(ContractError,match="file integrity"):Q8FullExpertCore(corrupt,evidence_store=db)
        assert restored.contribute(payload)==expected
    finally:db.close()
