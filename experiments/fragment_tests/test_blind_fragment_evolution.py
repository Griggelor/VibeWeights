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
        m=spawn_variant(db,'s',[a,b],tmp_path/'c',id='c',seed=41)
        assert m['creation']=='EXPERIENTIAL_RECOMBINATION' and len(m['parents'])==2
        assert all(len(q['sources'])==8 for q in m['parents'])
        c=BlindFragmentCore(pool,tmp_path/'c',evidence_store=db)
        old=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        p=p.extend('s',[c],expected_sha=_hash(p.spec))
        assert db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()==old
        r=p.run('s','fresh',[1.],pack_ports([[50],[2],[3]]),oracle,oracle_id='held',learn=False)
        assert 'c' not in r['self_activated'] and p.spec['cores']['a']==a.artifact_sha256
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='experience-0'")
        with pytest.raises(ContractError,match='experience integrity'):c.assert_live()
    finally:db.close()
