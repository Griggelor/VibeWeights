"""Tiny real decoder spans; unknown competence and experiential recombination."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.qwen3_fragments import FragmentStore,_hash
from vibeweights.blind_fragment import BlindNativePool,BlindFragmentCore,stage_blind,spawn_variant
from vibeweights.fragment_multiport import pack_ports
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from test_qwen3_a0 import snapshot,build

def test_blind_unknown_candidates_and_experiential_recombination(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    stage_blind(pool,tmp_path/'a',id='a',count=3,plan=[[0,1],[2,3]],seed=7)
    stage_blind(pool,tmp_path/'b',id='b',count=3,plan=[[1,2],[3,4]],seed=19)
    a=BlindFragmentCore(pool,tmp_path/'a');b=BlindFragmentCore(pool,tmp_path/'b')
    assert not any(k in a.m for k in ('topic','port','competence'))
    db=Cooperation(tmp_path/'evolution.sqlite')
    try:
        with pytest.raises(ContractError,match='experimental population'):
            SocialPopulation(db,[a],width=1,credit_policy='isolated-activation-v2',impulse_source_sha256='1'*64,reference_abi='signed-binary-multiport-v1')
        options=dict(width=1,credit_policy='isolated-activation-v2',impulse_source_sha256='1'*64,
                     reference_abi='signed-binary-multiport-v1',experimental_policy='blind-fragment-v1')
        anchor=AffineSocialCore('anchor',[[0.]*6]*3,[1.,0.,0.])
        p=SocialPopulation(db,[anchor],**options)
        oracle=lambda v:(v==(1.,0.,0.),max(-1.,1.-sum(abs(x-y) for x,y in zip(v,(1.,0.,0.)))/2))
        p.run('s','genesis',[1.],pack_ports([[1],[2],[3]]),oracle,oracle_id='oracle',all_active=True)
        p=p.extend('s',[a,b],expected_sha=_hash(p.spec))
        assert spawn_variant(db,'s',[a,b],tmp_path/'too-soon',id='c',seed=41) is None
        for i in range(8):
            p.run('s',f'experience-{i}',[1.],pack_ports([[10+i],[2],[3]]),oracle,oracle_id='oracle',all_active=True)
        assert spawn_variant(db,'s',[a,b],tmp_path/'late',id='late',seed=41,after_episode='experience-0') is None
        from vibeweights.local_reproduction import plan_generation,stage_request
        args=dict(after_episode='genesis',oracle_id='oracle',seed=17)
        local=plan_generation(p,'s',**args)
        assert local==plan_generation(p,'s',**args)
        assert set(local['experienced'])=={'a','b'}
        selected=[r for r in local['requests'] if r['id'] in local['chosen']]
        assert {r['mode'] for r in selected}=={'mutation','recombination'}
        assert len([r for r in local['requests'] if r['mode']=='recombination'])==1
        old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        for request in selected:
            out=tmp_path/request['id']
            result=stage_request(p,local,request['id'],out)
            assert result['status']=='STAGED_EXPERIMENTAL'
            child=BlindFragmentCore(pool,out,evidence_store=db)
            assert child.id==request['id'] and child.id not in p.cores
            assert all(q['after']['episode']=='genesis' for q in child.m['parents'])
        assert db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()==old_heads
        from vibeweights.random_weight_exploration import stage_random_exploration,choose_parent
        import torch
        owner=choose_parent(p,'s',seed=71);parent=p.cores[owner]
        original={k:v.clone() for k,v in parent.t.items()}
        clone=stage_random_exploration(p,'s',tmp_path/'clone',id='clone',seed=71,rate=0.)
        mutation=stage_random_exploration(p,'s',tmp_path/'mutated',id='mutated',seed=71)
        assert clone['parents'][0]['owner']==mutation['parents'][0]['owner']==owner
        cc=BlindFragmentCore(pool,tmp_path/'clone',evidence_store=db)
        mm=BlindFragmentCore(pool,tmp_path/'mutated',evidence_store=db)
        assert cc.m['plan']==mm.m['plan']==parent.m['plan']
        assert all(torch.equal(cc.t[k],v) and torch.equal(parent.t[k],v) for k,v in original.items())
        assert not torch.equal(mm.t['w'],original['w'])
        assert mm.m['parents'][0]['metrics']['w']['relative_delta']==pytest.approx(.05,abs=1e-6)
        payload=pack_ports([[50],[2],[3]])
        assert cc.contribute(payload)==parent.contribute(payload)
        # Admission on an exact copied history leaves parents and heads intact.
        trial=Cooperation()
        try:
            db.db.backup(trial.db)
            q=SocialPopulation(trial,[anchor,a,b],**options)
            before=q.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
            q=q.extend('s',[BlindFragmentCore(pool,tmp_path/'mutated',evidence_store=trial)],expected_sha=_hash(q.spec))
            assert q.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()==before
            q.run('s','mutation-fresh',[1.],payload,oracle,oracle_id='held',learn=False)
        finally:trial.close()

        bad={**local,'chosen':[]}
        with pytest.raises(ContractError,match='stale or not chosen'):
            stage_request(p,bad,selected[0]['id'],tmp_path/'forged-request')
        assert not (tmp_path/'forged-request').exists()

        m=spawn_variant(db,'s',[a,b],tmp_path/'c',id='c',seed=41,after_episode='genesis')
        assert m['creation']=='EXPERIENTIAL_RECOMBINATION' and len(m['parents'])==2
        assert all(len(q['sources'])==8 and q['after']['episode']=='genesis' for q in m['parents'])
        c=BlindFragmentCore(pool,tmp_path/'c',evidence_store=db)
        old=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        p=p.extend('s',[c],expected_sha=_hash(p.spec))
        assert db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()==old
        r=p.run('s','fresh',[1.],pack_ports([[50],[2],[3]]),oracle,oracle_id='held',learn=False)
        assert 'c' not in r['self_activated'] and p.spec['cores']['a']==a.artifact_sha256
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='experience-0'")
        with pytest.raises(ContractError,match='experience integrity'):c.assert_live()
    finally:db.close()


def test_archive_releases_owned_native_tensors_and_preserves_artifacts(snapshot,tmp_path):
    from vibeweights.social_selection import evaluate_selection,ARCHIVED
    from vibeweights.blind_residency import apply_and_trim,trim_blind_residency
    root=tmp_path/'fragments';build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    stage_blind(pool,tmp_path/'a',id='a',count=3,plan=[[0,1],[2,3]],seed=7)
    stage_blind(pool,tmp_path/'b',id='b',count=3,plan=[[0,1],[3,4]],seed=19)
    a=BlindFragmentCore(pool,tmp_path/'a');b=BlindFragmentCore(pool,tmp_path/'b')
    assert a.adapter_bytes()==b.adapter_bytes()==0 and pool.weight_bytes()==0
    db=Cooperation(tmp_path/'residency.sqlite')
    try:
        p=SocialPopulation(db,[a,b],width=1,credit_policy='isolated-activation-v2',
            impulse_source_sha256='1'*64,reference_abi='signed-binary-multiport-v1',
            experimental_policy='blind-fragment-v1')
        # Lifecycle-only oracle fixture, deliberately NOT a semantic competence test.
        oracle=lambda v:(True,1.)
        for i in range(8):
            p.run('s',f'train-{i}',[1.],pack_ports([[10+i],[2],[3]]),oracle,oracle_id='learn',all_active=True)
        assert set(pool.spans)=={(0,1),(2,3),(3,4)} and a.adapter_bytes()>0
        cases=[{'family':f'f{i//4}','impulse':[1.],'payload':pack_ports([[50+i],[2],[3]]),
                'oracle':oracle,'oracle_id':'held','seed':i} for i in range(8)]
        before=a.contribute(pack_ports([[100],[2],[3]]))
        r=evaluate_selection(p,'s','a',cases,dependencies_clear=True,proposal_policy='additive-v1')
        assert r['proposed']==ARCHIVED
        res=apply_and_trim(p,'s',r['id'],expected_revision=0)
        assert res['state']['archived']==['a']
        assert res['residency']['before_bytes']>res['residency']['after_bytes']
        assert a.adapter_bytes()==0 and set(pool.spans)=={(0,1),(3,4)}
        assert (tmp_path/'a'/'adapter.safetensors').is_file()
        # Explicit diagnostic artifact rehydration, not regular participation.
        assert a.contribute(pack_ports([[100],[2],[3]]))==before
        assert (2,3) in pool.spans
        trim_blind_residency(p,'s')
        assert a.adapter_bytes()==0 and (2,3) not in pool.spans
        assert 'a' not in p.run('s','live',[1.],pack_ports([[90],[2],[3]]),oracle,
            oracle_id='held',all_active=True,learn=False)['members']
    finally:db.close()

def test_cold_exposure_uses_existing_slot_and_distinct_inputs(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    stage_blind(pool,tmp_path/'a',id='a',count=3,plan=[[0,1]],seed=7)
    a=BlindFragmentCore(pool,tmp_path/'a')
    anchor=AffineSocialCore('anchor',[[0.]*6]*3,[1.,0.,0.])
    db=Cooperation(tmp_path/'cold.sqlite')
    try:
        p=SocialPopulation(db,[anchor,a],width=1,credit_policy='isolated-activation-v2',
            impulse_source_sha256='1'*64,reference_abi='signed-binary-multiport-v1',
            experimental_policy='blind-fragment-v1')
        oracle=lambda v:(False,0.)
        payload=pack_ports([[1],[2],[3]])
        r=p.run('s','none',[1.],payload,oracle,oracle_id='test',cold_shots=True)
        assert not r['shot_ids'] and r['cold_shots']['slots']==0
        r=p.run('s','first',[1.],payload,oracle,oracle_id='test',shots=1,cold_shots=True,member_budget=1)
        assert r['shot_ids']==['a'] and r['cold_shots']['selected']=='a'
        assert r['core_calls']==1 and not r['verified']
        r=p.run('s','duplicate',[1.],payload,oracle,oracle_id='test',shots=1,cold_shots=True)
        assert r['cold_shots']['selected'] is None and not r['cold_shots']['requests']
        for i in range(2,33):
            r=p.run('s',f'new-{i}',[1.],pack_ports([[i],[2],[3]]),oracle,oracle_id='test',shots=1,cold_shots=True)
            assert r['cold_shots']['selected']=='a' and r['core_calls']==1
        r=p.run('s','mature',[1.],pack_ports([[33],[2],[3]]),oracle,oracle_id='test',shots=1,cold_shots=True)
        assert r['cold_shots']['selected'] is None
        with pytest.raises(ContractError,match='cold shot policy'):
            p.run('s','frozen',[1.],payload,oracle,oracle_id='test',shots=1,cold_shots=True,learn=False)
        with pytest.raises(ContractError,match='identity'):
            p.run('s','first',[1.],payload,oracle,oracle_id='test',shots=1,member_budget=1)
        assert p.run('s','first',[1.],payload,oracle,oracle_id='test',shots=1,cold_shots=True,member_budget=1)['historical']
    finally:db.close()

def test_segment_feature_isolation_and_immutable_reload(snapshot,tmp_path):
    import torch
    from vibeweights.blind_fragment import FEATURE_SEGMENTS,feature_width
    root=tmp_path/'fragments';build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    plan=[[0,2]]
    a=pack_ports([[1,2],[3,4],[5,6]])
    b=pack_ports([[1,2],[7,8],[5,6]])
    h=pool.store.config.hidden_size
    x=pool.features(plan,a,3,FEATURE_SEGMENTS)
    y=pool.features(plan,b,3,FEATURE_SEGMENTS)
    assert x.shape==y.shape==(6*h,) and feature_width(pool,3,FEATURE_SEGMENTS)==6*h
    assert torch.equal(x[:2*h],y[:2*h]) and torch.equal(x[4*h:],y[4*h:])
    assert not torch.equal(x[2*h:4*h],y[2*h:4*h])
    assert pool.features(plan,a,3).shape==(h,)
    m=stage_blind(pool,tmp_path/'s',id='s',count=3,plan=plan,seed=19,feature_mode=FEATURE_SEGMENTS)
    assert m['source']['feature_mode']==FEATURE_SEGMENTS
    core=BlindFragmentCore(pool,tmp_path/'s')
    before=core.contribute(a)
    assert core.t['w'].shape==(3,6*h)
    core.release_adapter()
    assert core.adapter_bytes()==0 and core.contribute(a)==before
    core2=BlindFragmentCore(pool,tmp_path/'s')
    assert core2.artifact_sha256==core.artifact_sha256 and core2.contribute(a)==before
    with pytest.raises(ContractError,match='feature mode'):
        pool.features(plan,a,3,'invalid')


def test_overlapping_native_ranges_share_exact_modules_and_trim_by_block(snapshot,tmp_path):
    import torch
    from vibeweights.fragment_adapters import pool_latent
    root=tmp_path/'fragments';build(snapshot,root)
    store=FragmentStore(root,max_tokens=128)
    pool=BlindNativePool(store,separator=1)
    payload=pack_ports([[1,2],[3,4],[5,6]])
    plans=[[[0,3]],[[1,4]],[[0,1],[2,4]]]
    expected=[];actual=[]
    for plan in plans:
        x=pool.features(plan,payload,3)
        actual.append(x)
        tokens=[1,2,1,3,4,1,5,6]
        h=torch.nn.functional.embedding(torch.tensor([tokens]),pool.embedding)
        for a,b in plan:h=store.load_span(a,b).forward(h)
        expected.append(pool_latent(h,'token-l2-mean-v1').cpu())
        assert torch.equal(actual[-1],expected[-1])
    assert pool.spans[(0,3)].layers[1] is pool.spans[(1,4)].layers[0]
    assert pool.spans[(0,3)].layers[2] is pool.spans[(2,4)].layers[0]
    r=pool.sharing_report()
    assert r['unique_block_count']==4 and r['span_reference_count']==9
    assert r['span_reference_parameter_bytes']>r['unique_block_parameter_bytes']
    assert pool.weight_bytes()==r['unique_block_parameter_bytes']+r['embedding_parameter_bytes']
    before=pool.weight_bytes()
    trim=pool.trim([plans[1]])
    assert trim['released_blocks']==[0] and trim['cached_blocks']==[1,2,3]
    assert pool.weight_bytes()<before and set(pool.spans)=={(1,4)}
    assert torch.equal(pool.features(plans[1],payload,3),expected[1])
    assert torch.equal(pool.features(plans[0],payload,3),expected[0])
    assert pool.spans[(0,3)].layers[1] is pool.spans[(1,4)].layers[0]
    assert pool.trim([])['after_bytes']==0 and not pool.blocks and not pool.spans

def test_trim_preserves_cached_blocks_for_not_yet_executed_active_ranges(snapshot,tmp_path):
    root=tmp_path/'fragments';build(snapshot,root)
    pool=BlindNativePool(FragmentStore(root,max_tokens=128),separator=1)
    payload=pack_ports([[1],[2],[3]])
    pool.features([[0,3]],payload,3)
    shared=pool.blocks[2]
    trim=pool.trim([[[2,4]]])
    assert not pool.spans and trim['released_blocks']==[0,1] and trim['cached_blocks']==[2]
    pool.features([[2,4]],payload,3)
    assert pool.blocks[2] is shared and sorted(pool.blocks)==[2,3]


@pytest.mark.parametrize('device',['cpu','cuda:0'])
def test_device_resident_readout_and_historical_cpu_view(snapshot,tmp_path,device):
    import torch
    from vibeweights.blind_fragment import FEATURE_SEGMENTS
    if device=='cuda:0' and not torch.cuda.is_available():
        pytest.skip('explicit target device unavailable')
    root=tmp_path/'fragments';build(snapshot,root)
    store=FragmentStore(root,max_tokens=128,device=device)
    pool=BlindNativePool(store,separator=1)
    payload=pack_ports([[1,2],[3,4],[5]])
    for i,mode in enumerate(('joined-token-l2-mean-v1',FEATURE_SEGMENTS)):
        # Use the actual versioned default rather than introduce a new mode.
        from vibeweights.blind_fragment import FEATURE_DEFAULT
        mode=FEATURE_DEFAULT if i==0 else mode
        stage_blind(pool,tmp_path/f'a{i}',id=f'a{i}',count=3,plan=[[0,1],[2,3]],seed=7,feature_mode=mode)
        core=BlindFragmentCore(pool,tmp_path/f'a{i}')
        h=pool.features_on_device(core.m['plan'],payload,3,mode)
        assert h.device==store.device
        assert torch.equal(h.cpu(),pool.features(core.m['plan'],payload,3,mode))
        assert all(v.device==store.device for v in core.resident_adapter().values())
        assert all(v.device.type=='cpu' for v in core.t.values())
        value=core.contribute(payload);identity=core.artifact_sha256
        core.release_adapter();pool.trim([])
        assert core.adapter_bytes()==pool.weight_bytes()==0
        assert core.contribute(payload)==value and core.artifact_sha256==identity
        assert all(v.device==store.device for v in core.resident_adapter().values())
