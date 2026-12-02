"""Real tiny Qwen architecture, material-bound social identity and resource lifecycle."""
import pytest
import torch
from transformers import Qwen3Config,Qwen3ForCausalLM
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import FragmentStore,extract
from vibeweights.q8_material import stage_q8_block
from vibeweights.q8_population import Q8NativePool
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind,spawn_variant
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation
from vibeweights.native_resources import plan_native_resources,prepare_native_resources
from vibeweights.fragment_multiport import pack_ports
from vibeweights.full_expert_mutation import choose_full_parent
from vibeweights.random_weight_exploration import choose_parent

def test_q8_population(tmp_path,monkeypatch):
    src=tmp_path/'source';src.mkdir()
    torch.manual_seed(128)
    model=Qwen3ForCausalLM(Qwen3Config(vocab_size=128,hidden_size=64,intermediate_size=128,
        num_hidden_layers=3,num_attention_heads=4,num_key_value_heads=2,head_dim=16,
        max_position_embeddings=128,tie_word_embeddings=True,use_sliding_window=False,attention_bias=False))
    model.save_pretrained(src,safe_serialization=True)
    (src/'LICENSE').write_text('Synthetic fixture.',encoding='utf-8')
    extract(src,tmp_path/'blocks',model_id='test/qwen3-synthetic',revision='0'*40,origin='SYNTHETIC',scales=[1,2])
    store=FragmentStore(tmp_path/'blocks',max_tokens=128)
    pins={i:(tmp_path/f'q8-{i}',stage_q8_block(store,i,tmp_path/f'q8-{i}')) for i in range(3)}
    pool=Q8NativePool(store,separator=1,materials=pins)
    fp=BlindNativePool(store,separator=1)
    plans=[[[0,2]],[[1,3]]]
    cores=[]
    for i,plan in enumerate(plans):
        path=tmp_path/f'core-{i}'
        stage_blind(pool,path,id=f'q{i}',count=3,plan=plan,seed=128+i)
        with pytest.raises(ContractError,match='manifest integrity'):BlindFragmentCore(fp,path)
        cores.append(BlindFragmentCore(pool,path))
    # No original decoder material accessible, including during cold restore.
    for i in range(3):
        path=store.root/(store.manifest['blocks'][i]['sha256']+'.safetensors')
        path.rename(tmp_path/f'original-{i}')
    payload=pack_ports([[1,2],[3,4],[5,6]])
    db=Cooperation(tmp_path/'population.sqlite')
    try:
        p=SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2',impulse_source_sha256='1'*64,
                           reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
        oracle=lambda v:(v==(1.,1.,1.),max(-1.,1.-sum(abs(x-1.) for x in v)/3))
        p.run('s','init',[1.],payload,oracle,oracle_id='test',all_active=True,learn=False)
        expected=[c.contribute(payload) for c in cores]
        assert pool.spans[(0,2)].layers[1] is pool.spans[(1,3)].layers[0]
        pool.trim([]);[c.release_adapter() for c in cores]
        cold=plan_native_resources(p,'s');required=cold['devices']['cpu']['required_bytes']
        assert cold['devices']['cpu']['resident_bytes']==0
        assert required==4*store.manifest['embedding']['parameters']+sum(pool.required_block_bytes(i) for i in range(3))+2*4*3*(64+1)
        with pytest.raises(ContractError,match='budget exceeded'):prepare_native_resources(p,'s',budgets={'cpu':required-1})
        assert plan_native_resources(p,'s')==cold
        assert prepare_native_resources(p,'s',budgets={'cpu':required})['after']['devices']['cpu']['resident_bytes']==required
        assert [c.contribute(payload) for c in cores]==expected
        from vibeweights.native_buffer_budget import exact_test_budget,POLICY,POLICY_V2,NAMES,Q8_WORKSPACE
        from vibeweights.q8_linear import Q8Linear
        from vibeweights.social_selection import _source
        budget=exact_test_budget(p,payload,sorted(p.cores))
        assert budget["contract"]==POLICY_V2 and budget["devices"]["cpu"][Q8_WORKSPACE]>0
        before=_source(p,"s");calls=[];original=Q8Linear.forward
        def counted(self,*args,**kwargs):
            calls.append(1);return original(self,*args,**kwargs)
        monkeypatch.setattr(Q8Linear,"forward",counted)
        cap=budget["devices"]["cpu"][Q8_WORKSPACE]
        limited={"contract":POLICY_V2,"devices":{"cpu":{**budget["devices"]["cpu"],Q8_WORKSPACE:cap-1}}}
        legacy={"contract":POLICY,"devices":{"cpu":{k:budget["devices"]["cpu"][k] for k in NAMES}}}
        for b,msg in ((limited,"Q8 linear explicit workspace budget exceeded"),(legacy,"requires native-buffer-budget-v2")):
            with pytest.raises(ContractError,match=msg):p.run("s","budget",[1.],payload,oracle,oracle_id="test",all_active=True,learn=False,native_buffer_budget=b)
            assert not calls and _source(p,"s")==before
        result=p.run("s","budget",[1.],payload,oracle,oracle_id="test",all_active=True,learn=False,native_buffer_budget=budget)
        assert result["native_buffer_budget"]["contract"]==POLICY_V2 and len(calls)==28
        n=len(calls)
        assert p.run("s","budget",[1.],payload,oracle,oracle_id="test",all_active=True,learn=False,native_buffer_budget=budget)["historical"] is True
        assert len(calls)==n
        assert choose_full_parent(p,'s',seed=1) is None and choose_parent(p,'s',seed=1) is None
        with pytest.raises(ContractError,match='material-aware'):spawn_variant(db,'s',[cores[0]],tmp_path/'child',id='child',seed=1)
        pool.trim([plans[1]])
        assert set(pool.blocks)=={1,2}
        pool.trim([]);[c.release_adapter() for c in cores]
        restored=Q8NativePool(store,separator=1,materials=pins)
        again=[BlindFragmentCore(restored,tmp_path/f'core-{i}') for i in range(2)]
        assert [c.artifact_sha256 for c in again]==[c.artifact_sha256 for c in cores]
        assert [c.contribute(payload) for c in again]==expected
        partial=Q8NativePool(store,separator=1,materials={0:pins[0]})
        with pytest.raises(ContractError,match='missing pinned block'):partial.ensure_plans([plans[0]])
        assert partial.embedding is None and not partial.blocks
        restored.trim([])
        path=pins[0][0]/'block.safetensors'
        data=bytearray(path.read_bytes());data[-1]^=1;path.write_bytes(data)
        with pytest.raises(ContractError,match='material identity'):restored.ensure_plans([plans[0]])
    finally:db.close()
